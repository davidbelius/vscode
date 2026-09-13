#!/usr/bin/env python3
"""Run a Linux package task with explicit cwd, Node, identity and resource checks."""
import argparse
import hashlib
import json
import os
import re
import stat
from pathlib import Path
import sys
import tempfile
import time

from harness_runtime import (InfrastructureError, Journal, acquire_lock, command, load_config,
                             require_file, inspect_product, digest, read_json, write_json, server_cli)
from harness_lifecycle import RunInterrupted, controller_signals, detached, mark_started
from importlib.util import module_from_spec, spec_from_file_location

spec = spec_from_file_location("matrix_runner", Path(__file__).with_name("run-restoration-matrix.py"))
runner = module_from_spec(spec)
spec.loader.exec_module(runner)


def validate_source_inputs(config, source):
    # Archive-based build trees may use a synthetic Git HEAD. Compare actual
    # core code and lockfiles against the authoritative repository's commit.
    git = ['git', '-C', config['source_repository'], '--work-tree=' + str(source)]
    paths = ['src', '.nvmrc', 'package.json', 'package-lock.json', 'product.json',
             'build/package.json', 'build/package-lock.json', 'build/checksums/electron.txt']
    # Never borrow or modify the mirror's checked-out index: it may belong to
    # Stable while this pinned archive is Insiders (or vice versa).
    with tempfile.TemporaryDirectory(prefix='vscode-source-index-') as index_root:
        env = {**os.environ, 'GIT_INDEX_FILE': str(Path(index_root) / 'index')}
        command([*git, 'read-tree', config['commit']], env=env, timeout=60)
        changed = command([*git, 'diff', '--name-only', config['commit'], '--', *paths], env=env, timeout=60)
        added = command([*git, 'ls-files', '--others', '--exclude-standard', '--', *paths], env=env, timeout=60)
    if changed or added:
        raise InfrastructureError('Build core source/lockfiles differ from pinned commit: ' +
                                  ', '.join((changed + '\n' + added).splitlines()[:20]))
    return {'commit': config['commit'], 'checked_paths': paths}


def validate_build_dependencies(config, source):
    # Root node_modules alone is insufficient: build/next imports from the
    # separately installed build package. Check resolution and esbuild's native
    # executable before starting a long compile, without installing anything.
    require_file(source / 'build/package-lock.json')
    probe = """import { transform } from 'esbuild';
import glob from 'glob';
await transform('const n: number = 1;', { loader: 'ts' });
if (typeof glob !== 'function') throw new Error('glob default export unavailable');
console.log('build-dependencies-ready');"""
    try:
        result = command([config['node'], '--input-type=module', '--eval', probe],
                         cwd=source / 'build', timeout=30)
    except InfrastructureError as error:
        raise InfrastructureError('Build dependency preflight failed (check build/node_modules against '
                                  'build/package-lock.json): ' + str(error)) from error
    if result.strip() != 'build-dependencies-ready':
        raise InfrastructureError('Build dependency probe did not acknowledge readiness')
    return {'build_lock_sha256': digest(source / 'build/package-lock.json'),
            'checked': ['esbuild TypeScript transform', 'glob default export']}


def validate_test_diagnostics(config, source):
    # Only new direct console calls in changed Electron test modules are
    # rejected. Existing upstream calls and standalone child fixtures remain
    # untouched; comments/string literals are parsed correctly by TypeScript.
    facts = json.loads(command([config['node'], str(Path(__file__).with_name('check-source-test-console.mjs')),
                                config['source_repository'], str(source), config['required_commits'][0],
                                config['commit']], timeout=60))
    if facts['violations']:
        locations = ', '.join(f"{v['file']}:{v['line']} console.{v['method']}" for v in facts['violations'])
        raise InfrastructureError('New console output in Electron tests would abort the suite; '
                                  'put diagnosis details in assertion messages instead: ' + locations)
    return facts


def expected_build_output(config, source, task):
    desktop = task == 'vscode-linux-x64'
    output = source.parent / ('VSCode-linux-x64' if desktop else 'vscode-reh-linux-x64')
    if desktop and 'local' in config['lanes']:
        expected = Path(config['lanes']['local']['client']).parent
        if output.resolve() != expected.resolve():
            raise InfrastructureError(f'Build output {output} is not the configured local client directory {expected}')
    return output


def validate_build_output(config, source, task):
    desktop = task == 'vscode-linux-x64'
    output = expected_build_output(config, source, task)
    product = output / ('resources/app/product.json' if desktop else 'product.json')
    require_file(product)
    facts = inspect_product(product, config['commit'], config['release'],
                            source_version=read_json(source / 'package.json')['version'])
    files = (['code-oss', 'bin/code-oss', 'resources/app/out/vs/workbench/workbench.desktop.main.js'] if desktop
             else ['node', str(server_cli(output).relative_to(output)), 'out/server-main.js', 'out/vs/platform/terminal/node/ptyHostMain.js'])
    for index, name in enumerate(files):
        require_file(output / name, executable=index < 2)
    return {'output': str(output), 'task': task, 'product': facts,
            'sha256': {name: digest(output / name) for name in files}}


def validate_package_dependencies(config, source, task):
    if task == 'source-checks':
        return None
    package = source if task == 'vscode-linux-x64' else source / 'remote'
    for directory in {source / 'node_modules', package / 'node_modules'}:
        if directory.is_symlink() or not directory.is_dir():
            raise InfrastructureError('Packaging requires materialized dependency directories, not '
                                      f'source-check cache symlinks: {directory}')
    # npm resolves nested packages through real paths. A symlinked dependency
    # tree can therefore feed ../ paths to ASAR even when imports compile.
    # Use the actual package build's dependency enumerator before bundling.
    probe = ("import { getProductionDependencies } from './build/lib/dependencies.ts'; "
             "console.log(JSON.stringify(getProductionDependencies(process.argv[1])));")
    raw = command([config['node'], '--input-type=module', '--eval', probe, str(package)],
                  cwd=source, env=build_environment(config, 1024), timeout=60)
    dependencies = json.loads(raw)
    if not isinstance(dependencies, list) or not dependencies:
        raise InfrastructureError('Packaging dependency probe returned no package paths')
    for dependency in dependencies:
        if (not isinstance(dependency, str) or not Path(dependency).is_absolute()
                or not Path(dependency).resolve().is_relative_to(source.resolve())):
            raise InfrastructureError(f'Packaging dependency resolves outside the source tree: {dependency}')
    return {'package': str(package), 'dependency_count': len(dependencies),
            'checked': 'materialized roots and production dependency containment'}


def prepare_electron_typings(source, donor):
    """Restore only a missing generated declaration from an explicit pinned cache."""
    source, donor = source.resolve(), donor.expanduser().absolute()
    checksums = source / 'build/checksums/electron.txt'
    require_file(checksums)
    expected = re.search(r'^([a-f0-9]{64}) \*electron\.d\.ts$', checksums.read_text(), re.MULTILINE)
    require_file(donor)
    if not expected or donor.stat().st_size > 8 * 1024**2:
        raise InfrastructureError('Invalid cached Electron typings or pinned checksum')
    data = donor.read_bytes()
    actual = hashlib.sha256(data).hexdigest()
    if actual != expected.group(1):
        raise InfrastructureError('Explicit cached Electron typings differ from the pinned release')
    target = source / '.build/typings/electron.d.ts'
    if target.resolve() != target:
        raise InfrastructureError('Electron typings destination must be inside the physical source tree')
    facts = {'path': str(target), 'donor': str(donor), 'sha256': actual, 'copied': False}
    if target.exists():
        if not target.is_file() or digest(target) != actual:
            raise InfrastructureError('Refusing to overwrite existing Electron typings with unexpected content')
        return facts
    target.parent.mkdir(parents=True, exist_ok=True)
    # Publish complete contents without replacing an existing file. The build
    # lock protects this staging operation from another runner on this source.
    with tempfile.NamedTemporaryFile(dir=target.parent, prefix='.electron-typings-') as staged:
        staged.write(data)
        staged.flush()
        os.link(staged.name, target)
    facts['copied'] = True
    return facts


def source_check_commands(config, source, electron):
    node = config['node']
    npm = Path(node).parent / 'npm'
    require_file(npm)
    require_file(electron, executable=True)
    expected = re.search(r'^target="?([^"\s]+)', (source / '.npmrc').read_text(), re.MULTILINE)
    if not expected or (electron.parent / 'version').read_text().strip() != expected.group(1):
        raise InfrastructureError('Source checks require bare Electron matching the source .npmrc target')
    typings = source / '.build/typings/electron.d.ts'
    checksums = source / 'build/checksums/electron.txt'
    if not typings.is_file() or not checksums.is_file():
        raise InfrastructureError('Electron typings are missing; prepare .build/typings/electron.d.ts for this source before checking it. '
                                  'Use the pinned Electron release asset at ' + electron_typings_url(expected.group(1)) +
                                  ' and verify its SHA-256 against build/checksums/electron.txt; do not use the Node headers endpoint.')
    checksum = re.search(r'^([a-f0-9]{64}) \*electron\.d\.ts$', checksums.read_text(), re.MULTILINE)
    if not checksum or digest(typings) != checksum.group(1):
        raise InfrastructureError('Electron typings do not match the pinned build/checksums/electron.txt')
    return [
        ('typecheck', [node, str(npm), 'run', 'typecheck-client']),
        ('layers', [node, str(npm), 'run', 'valid-layers-check']),
        ('transpile', [node, str(npm), 'run', 'transpile-client']),
        # Native shutdown deliberately bypasses revival on the web. These
        # suites must execute in desktop Electron, not the Chromium web runner.
        ('electron-regressions', [str(electron), str(source / 'test/unit/electron/index.js'),
                                  '--runGlob', '**/{terminal,storage,extensions}/**/*.test.js']),
        ('electron-storage-regression', [str(electron), str(source / 'test/unit/electron/index.js'),
                                         '--run', 'src/vs/platform/storage/test/electron-main/storageMainService.test.ts']),
        ('electron-profile-regressions', [str(electron), str(source / 'test/unit/electron/index.js'),
                                         '--run', 'src/vs/workbench/api/test/common/extHostTerminalService.test.ts']),
        ('electron-profile-service-regressions', [str(electron), str(source / 'test/unit/electron/index.js'),
                                                 '--run', 'src/vs/workbench/contrib/terminal/test/browser/terminalProfileService.integrationTest.ts'])
    ]


def electron_typings_url(version):
    if not re.fullmatch(r'\d+\.\d+\.\d+(?:-[A-Za-z0-9.]+)?', version):
        raise InfrastructureError('Invalid pinned Electron version')
    return f'https://github.com/electron/electron/releases/download/v{version}/electron.d.ts'


def build_environment(config, heap_mb):
    # Do not inherit Electron CLI mode or somebody else's release variables.
    env = {k: v for k, v in os.environ.items() if not k.startswith(('VSCODE_', 'ELECTRON_', 'npm_config_'))}
    env.update(PATH=str(Path(config['node']).parent) + os.pathsep + env.get('PATH', ''),
               NODE_OPTIONS=f'--max-old-space-size={heap_mb}', VSCODE_QUALITY=config['release'],
               BUILD_SOURCEVERSION=config['commit'])
    if config['release'] == 'insider':
        # Copilot requires a decimal counter in [0, 99] for dated prerelease
        # metadata. These private test packages are not Marketplace releases;
        # reserve zero instead of borrowing a publishing pipeline's counter.
        env['VSCODE_PUBLISH_COUNTER'] = '0'
    return env


def dependency_cache_roots(source, cache_sources):
    """Validate explicitly declared inactive donors before advising any pages."""
    inputs = ('.nvmrc', '.npmrc', 'package.json', 'package-lock.json',
              'build/package.json', 'build/package-lock.json',
              'remote/package.json', 'remote/package-lock.json')
    roots, donors = [], []
    for raw in cache_sources:
        donor = Path(raw)
        if (not donor.is_absolute() or donor.name != 'src' or donor.is_symlink()
                or not donor.is_dir() or donor.resolve() != donor
                or donor in {Path('/src'), Path.home(), source}):
            raise InfrastructureError('Inactive cache donor must be an explicit physical src directory: ' + str(donor))
        for name in inputs:
            if (not (donor / name).is_file() or not (source / name).is_file()
                    or digest(donor / name) != digest(source / name)):
                raise InfrastructureError('Inactive cache dependency inputs differ: ' + str(donor / name))
        donors.append(str(donor))
        # Do not evict another candidate's source files or packaged control.
        # Staging reads the dependency donor as well as writing its destination.
        roots.extend(donor / name for name in ('node_modules', 'build/node_modules',
                                              'remote/node_modules', 'extensions', '.build'))
    return roots, donors


def release_candidate_file_cache(source, timeout=30, cache_sources=()):
    """Advise owned inactive candidate/cache files; never drop global caches."""
    source = source.resolve()
    if source in {Path('/'), Path.home(), Path('/workspace')}:
        raise InfrastructureError('Refusing a broad candidate file-cache target')
    roots = [source, source.parent / 'VSCode-linux-x64', source.parent / 'vscode-reh-linux-x64']
    cache_roots, donors = dependency_cache_roots(source, cache_sources)
    # Release donor pages first: reading them during a copy can retain gigabytes
    # even after every page of the destination has already been advised away.
    roots = list(dict.fromkeys([*cache_roots, *roots]))
    facts = {'roots': [str(p) for p in roots], 'cache_sources': donors,
             'files_advised': 0, 'errors': 0, 'deadline_reached': False}
    deadline = time.monotonic() + timeout
    for root in roots:
        if root.is_symlink() or not root.is_dir():
            continue
        for directory, directories, files in os.walk(root, followlinks=False):
            directories[:] = [name for name in directories if not Path(directory, name).is_symlink()]
            for name in files:
                if time.monotonic() >= deadline:
                    facts['deadline_reached'] = True
                    return facts
                path = Path(directory, name)
                try:
                    if not stat.S_ISREG(path.lstat().st_mode):
                        continue
                    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
                    try:
                        info = os.fstat(fd)
                        if stat.S_ISREG(info.st_mode) and info.st_uid == os.getuid():
                            os.fdatasync(fd)
                            os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED)
                            facts['files_advised'] += 1
                    finally:
                        os.close(fd)
                except OSError:
                    facts['errors'] += 1
    return facts


def validate_linked_dependency_caches(source, cache_sources):
    # Source-only links still warm their donor pages. Require explicit scoped
    # donors before importing/building anything from the external cache.
    dependency_cache_roots(source, cache_sources)
    links = {}
    for name in ('node_modules', 'build/node_modules', 'remote/node_modules'):
        link = source / name
        if not link.is_symlink():
            continue
        target = link.resolve()
        if not any(target == Path(donor) / name for donor in cache_sources):
            raise InfrastructureError('Linked dependency cache must be declared in inactive_build_cache_sources: ' + str(link))
        links[name] = str(target)
    return links


def package_build_commands(config, source, task):
    node = config['node']
    gulp = str(source / 'node_modules/gulp/bin/gulp.js')
    if task == 'vscode-linux-x64':
        return [('build', [node, gulp, task])]
    # The REH convenience task still selects the legacy TypeScript mangler.
    # Match upstream core-ci's esbuild server path, followed by its packaging
    # task. Keep extension/resource stages sequential and do not reuse an
    # unchecked previous candidate's compiled extensions.
    return [
        ('server-resources', [node, gulp, 'copy-codicons', 'compile-api-proposal-names', 'compile-extension-point-names']),
        ('server-extensions', [node, gulp, 'compile-extensions-build']),
        ('server-copilot', [node, gulp, 'compile-copilot-extension-build']),
        ('server-media', [node, gulp, 'compile-extension-media-build']),
        ('server-bundle', [node, str(source / 'build/next/index.ts'), 'bundle', '--minify', '--mangle-privates',
                           '--nls', '--target', 'server', '--out', 'out-vscode-reh-min']),
        ('server-package', [node, gulp, 'vscode-reh-linux-x64-min-ci'])
    ]


def heap_for_task(task, requested):
    # Source checks previously qualified with 1 GiB JS heap. Their native
    # compiler still retains the separate 1 GiB headroom allowance below.
    # Do not accidentally request a packaging-sized heap after GUI runs warm
    # the cgroup's page cache; explicit caller limits are never rewritten.
    return requested if requested is not None else (1024 if task == 'source-checks' else 6144)


def memory_budget(current, maximum, heap_mb):
    """Report the unchanged build guard and a separate advisory planning margin."""
    if not 1024 <= heap_mb <= 8192:
        raise InfrastructureError('Build heap must be between 1024 and 8192 MiB')
    if current < 0 or not 0 < maximum <= 10 * 1024**3:
        raise InfrastructureError('Expected nonnegative usage and a <=10 GiB memory limit')
    required = (heap_mb + 1024) * 1024**2
    return {'memory_current': current, 'memory_max': maximum, 'heap_mb': heap_mb,
            'native_reserve_mb': 1024, 'required_bytes': required,
            'planning_margin_mb': 512, 'fits_now': maximum - current >= required,
            'fits_with_planning_margin': maximum - current >= required + 512 * 1024**2}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--run-root", type=Path)
    parser.add_argument("--task", choices=("vscode-linux-x64", "vscode-reh-linux-x64", "source-checks"), required=True)
    parser.add_argument('--electron', type=Path, help='Bare Electron for source-checks (must match source .npmrc target)')
    parser.add_argument('--electron-typings-from', type=Path,
                        help='Explicit cached declaration to restore if missing; must match the pinned checksum')
    parser.add_argument("--heap-mb", type=int,
                        help="JavaScript heap MiB (default: 1024 for source checks, 6144 for packaging)")
    parser.add_argument("--detach", action="store_true", help="Start with verified preflight and persistent controller logs")
    parser.add_argument('--plan', action='store_true', help='Read-only memory-budget observation; does not start or qualify a build')
    args = parser.parse_args()
    args.heap_mb = heap_for_task(args.task, args.heap_mb)
    if args.plan:
        if args.detach or args.run_root:
            parser.error('--plan does not use --detach or --run-root')
        config = load_config(args.manifest)
        group = Path(f'/sys/fs/cgroup/user.slice/user-{os.getuid()}.slice')
        facts = memory_budget(int((group / 'memory.current').read_text()),
                              int((group / 'memory.max').read_text()), args.heap_mb)
        print(json.dumps({'candidate': config['commit'], 'task': args.task,
                          'source': str(args.source), 'source_validated': False,
                          'build_started': False, 'acceptance_passed': False, **facts}, indent=2))
        return 0
    if not args.run_root:
        parser.error('--run-root is required when starting a build')
    root, source = args.run_root.expanduser().resolve(), args.source.expanduser().resolve()
    if args.detach:
        try:
            return detached([sys.executable, str(Path(__file__).resolve()),
                             *(arg for arg in sys.argv[1:] if arg != '--detach')], root)
        except (InfrastructureError, OSError) as error:
            print(str(error), file=sys.stderr)
            return 2
    root.mkdir(parents=True, exist_ok=False)
    journal = Journal(root)
    lock = None
    try:
        journal.record("build_preflight", "running")
        lock = acquire_lock("build")
        config = load_config(args.manifest)
        if args.task != 'source-checks':
            expected_build_output(config, source, args.task)
        source_facts = validate_source_inputs(config, source)
        write_json(root / 'source-inputs.json', source_facts)
        if not 1024 <= args.heap_mb <= 8192:
            raise InfrastructureError("Build heap must be between 1024 and 8192 MiB")
        require_file(config["node"], executable=True)
        gulp = source / "node_modules/gulp/bin/gulp.js"
        require_file(gulp)
        require_file(source / ".nvmrc")
        expected = (source / ".nvmrc").read_text().strip().lstrip("v")
        if command([config["node"], "--version"]).lstrip("v") != expected:
            raise InfrastructureError("Configured Node does not match the build source .nvmrc")
        cache_sources = config.get('inactive_build_cache_sources', [])
        if not isinstance(cache_sources, list) or any(not isinstance(p, str) for p in cache_sources):
            raise InfrastructureError('inactive_build_cache_sources must be an explicit list of paths')
        write_json(root / 'linked-dependency-caches.json', validate_linked_dependency_caches(source, cache_sources))
        write_json(root / 'build-dependencies.json', validate_build_dependencies(config, source))
        group = Path(f"/sys/fs/cgroup/user.slice/user-{os.getuid()}.slice")
        require_file(group / "memory.current")
        require_file(group / "memory.max")
        current, maximum = int((group / "memory.current").read_text()), (group / "memory.max").read_text().strip()
        if maximum == "max" or int(maximum) > 10 * 1024**3:
            raise InfrastructureError("Expected the ArchSurface account's <=10 GiB memory limit")
        if int(maximum) - current < (args.heap_mb + 1024) * 1024**2:
            journal.record('build_preflight', 'running', detail='Releasing only inactive candidate source/package file-cache pages',
                           memory_before=current)
            cache = release_candidate_file_cache(source, cache_sources=cache_sources)
            cache.update(memory_before=current, memory_after=int((group / 'memory.current').read_text()))
            write_json(root / 'file-cache-release.json', cache)
            current = cache['memory_after']
        budget = memory_budget(current, int(maximum), args.heap_mb)
        write_json(root / 'memory-budget.json', budget)
        if not budget['fits_now']:
            raise InfrastructureError(f"Insufficient cgroup headroom for heap {args.heap_mb} MiB plus native allocations; current={current}")
        package_dependencies = validate_package_dependencies(config, source, args.task)
        if package_dependencies:
            write_json(root / 'package-dependencies.json', package_dependencies)
        env = build_environment(config, args.heap_mb)
        write_json(root / 'build-environment.json', {key: env[key] for key in
                   ('VSCODE_QUALITY', 'VSCODE_PUBLISH_COUNTER', 'BUILD_SOURCEVERSION', 'NODE_OPTIONS') if key in env})
        checks = None
        if args.task == 'source-checks':
            if not args.electron:
                raise InfrastructureError('source-checks requires --electron pointing to matching bare Electron')
            if args.electron_typings_from:
                write_json(root / 'electron-typings-staging.json', prepare_electron_typings(source, args.electron_typings_from))
            write_json(root / 'test-diagnostics.json', validate_test_diagnostics(config, source))
            checks = source_check_commands(config, source, args.electron.expanduser().absolute())
            write_json(root / 'electron-typings.json', {'path': str(source / '.build/typings/electron.d.ts'),
                       'sha256': digest(source / '.build/typings/electron.d.ts')})
            local = config['lanes']['local']
            env.update(DISPLAY=local['display'], XAUTHORITY=local['xauthority'])
            env['PATH'] = str(Path(config['node']).parent) + ':/bin:' + env.get('PATH', '')
        journal.record("build_preflight", "passed", source=str(source), node=config["node"], memory_current=current)
        mark_started(root)
        if checks:
            for name, check_args in checks:
                result = runner.run_stage(name, check_args, env, root, journal, timeout=1800, cwd=source)
                if result:
                    return result
            write_json(root / 'source-checks.json', {'commit': config['commit'], 'checks': [name for name, _ in checks],
                                                   'source': validate_source_inputs(config, source)})
            journal.record('source-checks', 'passed', commit=config['commit'])
            return 0
        for name, build_args in package_build_commands(config, source, args.task):
            result = runner.run_stage(name, build_args, env, root, journal, timeout=7200, cwd=source)
            if result:
                return result
        facts = validate_build_output(config, source, args.task)
        write_json(root / 'build-output.json', facts)
        journal.record('build', 'passed', output=facts['output'], output_verified=True)
        return 0
    except RunInterrupted as error:
        journal.record('build', 'interrupted', exit_code=128 + error.signum)
        return 128 + error.signum
    except (InfrastructureError, ValueError, OSError) as error:
        journal.record("build", "infrastructure_failure", detail=str(error))
        return 2
    finally:
        if lock:
            lock.close()


if __name__ == "__main__":
    with controller_signals():
        sys.exit(main())
