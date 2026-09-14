"""Configuration, immutable inputs and evidence for the GUI test runner.

No VS Code commands or test assertions live here. Existing GUI scenarios remain
the acceptance tests; this module only prepares and observes their execution.
"""
from __future__ import annotations

import ast
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import time
import zipfile


class InfrastructureError(RuntimeError):
    pass


HOOKS = {
    "LAUNCH": "windows-vm-launch.sh", "KILL": "windows-vm-stop.sh",
    "PULL_STATE": "windows-vm-pull-state.sh", "PUSH_STATE": "windows-vm-push-state.sh",
    "PUSH_SETTINGS": "windows-vm-push-settings.sh", "GUI_INPUT": "windows-vm-gui-input.sh",
    "PROCESS_OBSERVER": "windows-vm-process-observer.sh",
}


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def write_json(path, value):
    path = Path(path)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def command(args, *, cwd=None, env=None, timeout=30, input=None):
    try:
        result = subprocess.run(args, cwd=cwd, env=env, input=input, text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise InfrastructureError(f"Cannot run {args[0]}: {error}") from error
    if result.returncode:
        display = list(args)
        if "-EncodedCommand" in display:
            display[display.index("-EncodedCommand") + 1] = "<PowerShell script>"
        raise InfrastructureError(f"Command failed ({result.returncode}): {display!r}\n{result.stderr[-3000:]}")
    return result.stdout.strip()


def require_file(path, *, executable=False):
    if not Path(path).is_file() or (executable and not os.access(path, os.X_OK)):
        raise InfrastructureError(f"Missing {'executable' if executable else 'file'}: {path}")


def load_config(path):
    config = read_json(path)
    required = {"schema", "release", "commit", "source_repository", "required_commits",
                "node", "extension_vsix", "extension_sha256", "lanes"}
    optional = {'server_probe', 'inactive_build_cache_sources', 'contributed_profile_fixture', 'disposal_fixture'}
    if not isinstance(config, dict) or not required <= set(config) or set(config) - required - optional or config["schema"] != 1:
        raise InfrastructureError(f"Manifest requires these schema-1 keys {sorted(required)}; optional: {sorted(optional)}")
    if 'inactive_build_cache_sources' in config:
        caches = config['inactive_build_cache_sources']
        if (not isinstance(caches, list) or any(not isinstance(p, str) or not Path(p).is_absolute()
                or Path(p).name != 'src' or '..' in Path(p).parts for p in caches)):
            raise InfrastructureError('inactive_build_cache_sources must explicitly list absolute src paths')
    for key in ("release", "commit", "source_repository", "node", "extension_vsix", "extension_sha256"):
        if not isinstance(config[key], str) or not config[key]:
            raise InfrastructureError(f"{key} must be a nonempty string")
    if config["release"] not in ("stable", "insider"):
        raise InfrastructureError("release must be stable or insider")
    if not re.fullmatch(r"[a-f0-9]{40}", config["commit"]):
        raise InfrastructureError("commit must be a full 40-character Git commit")
    if not isinstance(config["required_commits"], list) or not config["required_commits"] or any(not isinstance(c, str) or not re.fullmatch(r"[a-f0-9]{40}", c)
                                             for c in config["required_commits"]):
        raise InfrastructureError("required_commits must explicitly list the expected fix/integration commits")
    if not re.fullmatch(r"[a-f0-9]{64}", config["extension_sha256"]):
        raise InfrastructureError("extension_sha256 must pin the packaged extension")
    for key in ("source_repository", "node", "extension_vsix"):
        config[key] = str(Path(config[key]).expanduser().absolute())
    for fixture_key in ('contributed_profile_fixture', 'disposal_fixture'):
        if fixture_key not in config:
            continue
        fixture = config[fixture_key]
        if (not isinstance(fixture, dict) or set(fixture) != {'vsix', 'sha256'}
                or not isinstance(fixture['vsix'], str) or not fixture['vsix']
                or not isinstance(fixture['sha256'], str)
                or not re.fullmatch(r'[a-f0-9]{64}', fixture['sha256'])):
            raise InfrastructureError(f'{fixture_key} requires a VSIX path and SHA256')
        fixture['vsix'] = str(Path(fixture['vsix']).expanduser().absolute())
    if 'server_probe' in config:
        probe = config['server_probe']
        if not isinstance(probe, dict) or set(probe) != {'root', 'transport_source_repository'} or any(not isinstance(v, str) or not v for v in probe.values()):
            raise InfrastructureError('server_probe requires root and transport_source_repository')
        for key in probe:
            probe[key] = str(Path(probe[key]).expanduser().absolute())
    if not isinstance(config["lanes"], dict) or not config["lanes"] or set(config["lanes"]) - {"local", "windows-remote"}:
        raise InfrastructureError("Only the currently enabled local and windows-remote lanes are allowed")
    local_keys = {"client", "launcher", "x11_python", "display", "xauthority", "window_title"}
    remote_keys = {"host", "key", "python", "state_root", "app", "staging_root",
                   "server_install_root", "server_data_dir", "remote_extensions"}
    for lane, options in config["lanes"].items():
        expected = local_keys if lane == "local" else remote_keys
        if not isinstance(options, dict) or set(options) != expected or any(not isinstance(v, str) or not v for v in options.values()):
            raise InfrastructureError(f"{lane} must define exactly: {sorted(expected)}")
        keys = ("client", "launcher", "x11_python", "xauthority") if lane == "local" else (
            "key", "server_install_root", "server_data_dir", "remote_extensions")
        for key in keys:
            # Preserve the configured entry point: resolving a virtualenv's
            # Python symlink selects system Python and drops its dependencies.
            options[key] = str(Path(options[key]).expanduser().absolute())
        if lane == "windows-remote":
            # SSH crosses a cmd.exe command-string boundary. Reject unsupported
            # metacharacters explicitly rather than trying shell escaping.
            for key in ("python", "app", "staging_root", "state_root"):
                if not re.fullmatch(r"[A-Za-z]:[/\\][^\r\n\"%&|<>^]*", options[key]):
                    raise InfrastructureError(f"Unsafe or non-absolute Windows path: {key}")
            if not re.fullmatch(r"[\w.-]+@[\w.-]+", options["host"]):
                raise InfrastructureError("Windows host must be an explicit user@host")
    return config


def ssh_args(lane):
    return ["ssh", "-i", lane["key"], "-o", "BatchMode=yes", "-o", "IdentitiesOnly=yes",
            "-o", "StrictHostKeyChecking=yes", "-o", "ConnectTimeout=10", lane["host"]]


def powershell_arguments(lane, code):
    import base64
    import gzip
    wrapped = "$ErrorActionPreference='Stop'; $ProgressPreference='SilentlyContinue'; try {\n" + code + "\n} catch { [Console]::Error.WriteLine($_.Exception.Message); exit 1 }; exit 0"
    encoded = base64.b64encode(wrapped.encode("utf-16le")).decode()
    # Permit the checksum-verified run scripts in this child process without
    # changing the user's or machine's persistent execution policy.
    args = [*ssh_args(lane), "powershell.exe", "-NoProfile", "-NonInteractive",
            "-ExecutionPolicy", "Bypass", "-OutputFormat", "Text", "-EncodedCommand"]
    if len(encoded) <= 6000:
        return [*args, encoded]
    # Windows OpenSSH's cmd.exe boundary has a smaller command-line limit than
    # CreateProcess. Compress larger payloads while retaining EncodedCommand's
    # established quoting/encoding boundary. Do not depend on redirected stdin:
    # Windows PowerShell's host can consume it or wait indefinitely for EOF.
    compressed = base64.b64encode(gzip.compress(wrapped.encode('utf-16le'), mtime=0)).decode()
    loader = ("$m=[IO.MemoryStream]::new([Convert]::FromBase64String('" + compressed + "'));"
              "$z=[IO.Compression.GZipStream]::new($m,[IO.Compression.CompressionMode]::Decompress);"
              "$r=[IO.StreamReader]::new($z,[Text.Encoding]::Unicode);"
              "try { & ([ScriptBlock]::Create($r.ReadToEnd())) } "
              "finally { $r.Dispose(); $z.Dispose(); $m.Dispose() }")
    bootstrap = base64.b64encode(loader.encode('utf-16le')).decode()
    if len(bootstrap) > 7200:
        raise InfrastructureError('PowerShell script exceeds the safe Windows command-line limit even '
                                  'when compressed; stage it as a scoped .ps1 file and invoke that path')
    return [*args, bootstrap]


def powershell(lane, code, timeout=60):
    return command(powershell_arguments(lane, code), timeout=timeout)


def ps_quote(value):
    return "'" + str(value).replace("'", "''") + "'"


def inspect_product(product_file, commit, release, *, source_version=None):
    product = read_json(product_file)
    # OSS packageTask copies quality from product.json, not VSCODE_QUALITY.
    # An unbranded current-source build can omit it on either release line.
    # For Insiders require the pinned source package version as additional
    # provenance; never interpret an absent field alone as an Insiders build.
    quality = product.get("quality")
    if quality is None and (release == "stable" or source_version is not None):
        quality = release
    if product.get("commit") != commit or quality != release:
        raise InfrastructureError(f"Wrong client/server identity at {product_file}: "
                                  f"{product.get('commit')} {product.get('quality')}; expected {commit} {release}")
    if source_version is not None and product.get('version') not in {source_version, source_version + '-' + release}:
        raise InfrastructureError(f'Wrong packaged source version at {product_file}: {product.get("version")}; expected {source_version}')
    return {"commit": product["commit"], "quality": quality,
            "version": product.get('version'), "raw_quality": product.get("quality"), "sha256": digest(product_file)}


def server_cli(root):
    root = Path(root)
    name = read_json(root / 'product.json').get('serverApplicationName')
    if not isinstance(name, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*', name):
        raise InfrastructureError('Invalid or missing product serverApplicationName')
    cli = root / 'bin' / name
    require_file(cli, executable=True)
    if not cli.resolve().is_relative_to(root.resolve()):
        raise InfrastructureError('Declared server CLI resolves outside the package')
    return cli


def verify_remote_server_contract(root, client, install_root, data_dir):
    # Remote-SSH's bootstrap uses the desktop product names, not the server's
    # own product.json. A valid OSS payload alone does not satisfy that lookup.
    for key in ('serverApplicationName', 'serverDataFolderName'):
        value = client.get(key)
        if not isinstance(value, str) or not re.fullmatch(r'[A-Za-z0-9.][A-Za-z0-9._-]*', value) or value in {'.', '..'}:
            raise InfrastructureError('Invalid or missing client ' + key)
    expected_data_dir = Path(install_root) / client['serverDataFolderName']
    if expected_data_dir != Path(data_dir):
        raise InfrastructureError(f'Client bootstrap server data directory {expected_data_dir} differs from manifest {data_dir}')
    declared = server_cli(root)
    bootstrap = Path(root) / 'bin' / client['serverApplicationName']
    require_file(bootstrap, executable=True)
    if bootstrap.resolve() != declared.resolve():
        raise InfrastructureError('Client bootstrap and declared CLI must resolve to the same packaged server')
    return {'bootstrap_cli': str(bootstrap), 'bootstrap_cli_sha256': digest(bootstrap),
            'bootstrap_data_dir': str(expected_data_dir)}


def verify_server_signing(root):
    root = Path(root)
    module = root / 'node_modules/vsda'
    require_file(module / 'package.json')
    # Presence alone misses a wrong-platform/ABI module. Exercise the packaged
    # Node binary and validate a fresh challenge without disclosing its bytes.
    code = "const v=require('vsda');const c=new v.validator();if(c.validate(new v.signer().sign(c.createNewMessage('harness-preflight'))) !== 'ok')process.exit(2);console.log('signing-ok')"
    if command([str(root / 'node'), '-e', code], cwd=str(root), timeout=15) != 'signing-ok':
        raise InfrastructureError('Packaged remote server signing self-test failed')
    return {'package_sha256': digest(module / 'package.json'), 'self_test': 'passed'}


def extension_identity(vsix):
    with zipfile.ZipFile(vsix) as archive:
        package = json.loads(archive.read("extension/package.json"))
        main = package["main"].removeprefix("./")
        if ".." in Path(main).parts or Path(main).is_absolute():
            raise InfrastructureError("Extension entry point must stay within its package")
        return {"id": package["publisher"] + "." + package["name"], "version": package["version"],
                "main": main, "sha256": hashlib.sha256(archive.read("extension/" + main)).hexdigest()}


def verify_installed_extension(root, expected):
    matches = []
    for package_path in Path(root).glob("*/package.json"):
        package = read_json(package_path)
        if package.get("publisher", "") + "." + package.get("name", "") == expected["id"]:
            matches.append((package_path, package))
    # Multiple versions are an ambiguous fixture even if one matches.
    if len(matches) != 1:
        raise InfrastructureError(f"Expected one installed {expected['id']}, found {len(matches)} under {root}")
    package_path, package = matches[0]
    if (package.get("version") != expected["version"] or
        digest(package_path.parent / expected["main"]) != expected["sha256"]):
        raise InfrastructureError("Installed Terminal Sessions code differs from the pinned VSIX; install that VSIX first")


def provision_terminal_sessions(config, lane_name, vsix, expected):
    """Install the frozen VSIX into the matching Remote-SSH server, then verify it.

    Full-mode preflight remains read-only. The extension test itself cannot be
    the first component to provision a prerequisite that preflight requires.
    """
    if lane_name != 'windows-remote':
        return None
    lane = config['lanes'][lane_name]
    data = Path(lane['server_data_dir'])
    target = data / 'bin' / config['commit']
    cli = server_cli(target)
    extensions = data / 'extensions'
    command([str(cli), '--server-data-dir', str(data), '--extensions-dir', str(extensions),
             '--install-extension', str(vsix), '--force'], timeout=120)
    verify_installed_extension(extensions, expected)
    return {'cli': str(cli), 'extensions': str(extensions), 'vsix_sha256': digest(vsix),
            'id': expected['id'], 'version': expected['version']}


def validate_scripts(scripts):
    scripts = Path(scripts)
    for name in (*HOOKS.values(), "comprehensive-restoration-stress.sh", "native-tmux-bidirectional-restart.sh",
                 "terminal-sessions-bidirectional-restart.sh", "run-windows-vm-code.py",
                 "workbench-readiness.sh", "workbench_readiness.py", "harness_lifecycle.py", "collect-harness-client-logs.py",
                 "find-windows-workspace-state.py", "prepare-harness-windows.ps1"):
        require_file(scripts / name, executable=name.endswith(".sh"))
    # Compile Python syntax without generating files in the immutable snapshot.
    for path in scripts.glob("*.py"):
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for path in scripts.glob("*.sh"):
        command(["bash", "-n", str(path)])


def preflight(config, lane_name, scripts, *, require_terminal_sessions=True):
    validate_scripts(scripts)
    for tool in ("bash", "git", "tmux", "jq", "sqlite3", "curl", "timeout", "flock", "fuser", "python3"):
        if not shutil.which(tool):
            raise InfrastructureError(f"Required tool is not in PATH: {tool}")
    require_file(config["node"], executable=True)
    repo = config["source_repository"]
    commit = config["commit"]
    command(["git", "-C", repo, "cat-file", "-e", commit + "^{commit}"])
    for required in config["required_commits"]:
        command(["git", "-C", repo, "merge-base", "--is-ancestor", required, commit])
    expected_node = command(["git", "-C", repo, "show", commit + ":.nvmrc"]).lstrip("v")
    source_version = json.loads(command(['git', '-C', repo, 'show', commit + ':package.json']))['version']
    actual_node = command([config["node"], "--version"]).lstrip("v")
    if expected_node != actual_node:
        raise InfrastructureError(f"Node mismatch: source requires {expected_node}, configured {actual_node}")
    extension = None
    if require_terminal_sessions:
        require_file(config["extension_vsix"])
        if digest(config["extension_vsix"]) != config["extension_sha256"]:
            raise InfrastructureError("VSIX checksum differs from the candidate manifest")
        extension = extension_identity(config["extension_vsix"])
    lane = config["lanes"][lane_name]
    facts = {"node": actual_node, "commit": commit, "source_version": source_version, "required_commits": config["required_commits"],
             "terminal_sessions_required": require_terminal_sessions,
             "extension_sha256": config["extension_sha256"] if require_terminal_sessions else None, "extension": extension,
             "disk_free": shutil.disk_usage(repo).free}
    for fixture_key, fixture_id in (('contributed_profile_fixture', 'contributed-profile-focus'),
                                    ('disposal_fixture', 'pseudoterminal-disposal')):
        if fixture_key not in config:
            continue
        fixture = config[fixture_key]
        require_file(fixture['vsix'])
        identity = extension_identity(fixture['vsix'])
        if (digest(fixture['vsix']) != fixture['sha256']
                or identity['id'] != f'vscode-regression-test.{fixture_id}'):
            raise InfrastructureError(f'{fixture_key} identity/checksum differs from manifest')
        facts[fixture_key] = {**fixture, 'identity': identity}
    if 'server_probe' in config:
        probe = config['server_probe']
        facts['server_probe'] = inspect_product(Path(probe['root']) / 'product.json', commit, config['release'], source_version=source_version)
        for name in ('node', 'out/bootstrap-fork.js', 'out/vs/platform/terminal/node/ptyHostMain.js'):
            require_file(Path(probe['root']) / name, executable=name == 'node')
        facts['server_probe']['transport_sha256'] = {}
        for name in ('node/ipc.cp.js', 'common/ipc.js'):
            path = Path(probe['transport_source_repository']) / 'out/vs/base/parts/ipc' / name
            require_file(path)
            facts['server_probe']['transport_sha256'][name] = digest(path)
    if facts["disk_free"] < 1024**3:
        raise InfrastructureError("Less than 1 GiB disk space available for test evidence")
    cgroup = Path(f"/sys/fs/cgroup/user.slice/user-{os.getuid()}.slice")
    if (cgroup / "memory.current").exists():
        facts["memory_current"] = int((cgroup / "memory.current").read_text())
        facts["memory_max"] = (cgroup / "memory.max").read_text().strip()
        if facts["memory_max"] != "max" and int(facts["memory_max"]) - facts["memory_current"] < 512 * 1024**2:
            raise InfrastructureError("Less than 512 MiB cgroup headroom remains for GUI testing")
    if lane_name == "local":
        app = Path(lane['client']).parent
        missing = [str(path) for path in (Path(lane['client']), Path(lane['launcher']), app / 'resources/app/product.json')
                   if not path.is_file()]
        if missing:
            raise InfrastructureError('Local desktop package is incomplete: ' + ', '.join(missing) +
                '. Build the pinned candidate with run-vscode-build.py --task vscode-linux-x64; '
                'verify build-output.json before starting the matrix.')
        for key in ("client", "launcher", "x11_python"):
            require_file(lane[key], executable=True)
        facts["client"] = inspect_product(Path(lane["client"]).parent / "resources/app/product.json", commit, config["release"], source_version=source_version)
        env = {**os.environ, "DISPLAY": lane["display"], "XAUTHORITY": lane["xauthority"]}
        command([lane["x11_python"], "-c", "from Xlib import display; d=display.Display(); d.sync(); d.close()"], env=env)
    else:
        for tool in ("ssh", "scp"):
            if not shutil.which(tool):
                raise InfrastructureError(f"Missing tool: {tool}")
        require_file(lane["key"])
        target = Path(lane["server_data_dir"]) / "bin" / commit
        facts["server"] = inspect_product(target / "product.json", commit, config["release"], source_version=source_version)
        for file in ("node", "out/server-main.js", "out/vs/platform/terminal/node/ptyHostMain.js"):
            require_file(target / file)
        cli = server_cli(target)
        facts['server']['cli'] = str(cli)
        facts['server']['cli_sha256'] = digest(cli)
        facts['server']['signing'] = verify_server_signing(target)
        if not Path(lane["remote_extensions"]).is_dir():
            raise InfrastructureError("Remote-SSH extension fixture directory is missing")
        code = f"""$ErrorActionPreference='Stop'
$app={ps_quote(lane['app'])}
$python={ps_quote(lane['python'])}
$root={ps_quote(lane['state_root'])}
if (!(Test-Path -LiteralPath $app -PathType Leaf)) {{ throw 'Client executable missing' }}
if (!(Test-Path -LiteralPath $python -PathType Leaf)) {{ throw 'Python missing' }}
if (!(Test-Path -LiteralPath (Join-Path (Split-Path $python) 'pythonw.exe'))) {{ throw 'Interactive Python missing' }}
$actualRoot=Join-Path $env:LOCALAPPDATA 'vscode-terminal-restoration-insiders-test'
if ([IO.Path]::GetFullPath($actualRoot) -ne [IO.Path]::GetFullPath($root)) {{ throw 'Manifest must use the dedicated Windows test state root' }}
Get-Command Register-ScheduledTask -ErrorAction Stop | Out-Null
$product=Join-Path (Split-Path $app) 'resources/app/product.json'
$p=Get-Content -LiteralPath $product -Raw | ConvertFrom-Json
if ($p.win32VersionedUpdate -and [IO.Path]::GetFileName($app) -eq 'Code - OSS.exe') {{
    throw 'OSS test product enables the unsupported versioned updater; run configure-packaged-windows-test.ps1 for this exact candidate first'
}}
$quality=$p.quality
if($null -eq $quality) {{ $quality={ps_quote(config['release'])} }}
if($p.commit -ne {ps_quote(commit)} -or $quality -ne {ps_quote(config['release'])}) {{ throw 'Client identity mismatch' }}
if($p.version -ne {ps_quote(source_version)} -and $p.version -ne {ps_quote(source_version + '-' + config['release'])}) {{ throw 'Client source version mismatch' }}
$settings=Join-Path $root 'profile/user-data/User/settings.json'
if (!(Test-Path -LiteralPath $settings)) {{ throw 'Isolated profile settings missing' }}
$session=@(Get-Process -Name explorer -ErrorAction SilentlyContinue | Select-Object Id,SessionId)
if (!$session.Count) {{ throw 'No Windows interactive shell is running' }}
@{{commit=$p.commit; quality=$quality; version=$p.version; raw_quality=$p.quality; serverApplicationName=$p.serverApplicationName; serverDataFolderName=$p.serverDataFolderName; productSha256=(Get-FileHash -Algorithm SHA256 $product).Hash.ToLower(); sessions=$session}} | ConvertTo-Json -Compress
"""
        facts["client"] = json.loads(powershell(lane, code))
        facts['server'].update(verify_remote_server_contract(target, facts['client'],
                              lane['server_install_root'], lane['server_data_dir']))
    return facts


def snapshot(scripts, target):
    scripts, target = Path(scripts), Path(target)
    target.mkdir()  # Never reuse or merge a previous run's files.
    hashes = {}
    for path in sorted(scripts.iterdir()):
        if path.is_file() and path.suffix in {".py", ".sh", ".ps1", ".cmd", ".mjs", ".patch", ".config"}:
            destination = target / path.name
            shutil.copy2(path, destination)
            hashes[path.name] = digest(destination)
            destination.chmod(0o555 if os.access(path, os.X_OK) else 0o444)
    write_json(target / "sha256.json", hashes)
    (target / "sha256.json").chmod(0o444)
    target.chmod(0o555)
    return hashes


def verify_snapshot(scripts, expected):
    for name, expected_hash in expected.items():
        if digest(Path(scripts) / name) != expected_hash:
            raise InfrastructureError(f"Harness changed during this run: {name}")


def environment(config, lane_name, scripts, run_root, *, require_terminal_sessions=True):
    # Don't inherit scenario switches, remote hooks or Code IPC variables from
    # whichever terminal happened to start the controller.
    env = {k: v for k, v in os.environ.items() if not k.startswith(("VSCODE_", "ELECTRON_", "TERMINAL_SESSIONS_"))}
    env.update(PYTHONDONTWRITEBYTECODE="1", PYTHONUNBUFFERED="1")
    scripts, run_root = Path(scripts), Path(run_root)
    env.update({"PATH": str(Path(config["node"]).parent) + os.pathsep + env.get("PATH", ""),
                "VSCODE_HARNESS_DIR": str(scripts), "VSCODE_SOURCE_REPO": config["source_repository"],
                "VSCODE_CDP_DRIVER": str(scripts / "cdp_driver.py"),
                "VSCODE_X11_DRIVER": str(scripts / "x11_keys.py"),
                "VSCODE_COMPREHENSIVE_STRESS_BASE": str(run_root / "matrix"),
                "VSCODE_STRICT_WORKSPACE_STATE": "1", "VSCODE_LAUNCH_ATTEMPTS": "1"})
    if require_terminal_sessions:
        env['VSCODE_TEST_EXTENSION_VSIX'] = config['extension_vsix']
    lane = config["lanes"][lane_name]
    if lane_name == "local":
        env.update({"VSCODE_BINARY": lane["client"], "VSCODE_LAUNCHER": lane["launcher"],
                    "VSCODE_EXTENSION_INSTALLER": lane["launcher"], "VSCODE_X11_PYTHON": lane["x11_python"],
                    "VSCODE_GUI_WINDOW_TITLE": lane["window_title"],
                    "DISPLAY": lane["display"], "XAUTHORITY": lane["xauthority"]})
    else:
        for operation, filename in HOOKS.items():
            env["VSCODE_EXTERNAL_" + operation] = str(scripts / filename)
        env.update({"VSCODE_BINARY": "/bin/false", "VSCODE_LAUNCHER": "/bin/false",
                    "VSCODE_WINDOWS_VM": lane["host"], "VSCODE_WINDOWS_KEY": lane["key"],
                    "VSCODE_WINDOWS_PYTHON": lane["python"], "VSCODE_WINDOWS_APP": lane["app"],
                    "VSCODE_WINDOWS_SCRIPTS": lane["staging_root"].rstrip("/\\") + "/" + run_root.name,
                    "VSCODE_WINDOWS_STATE_ROOT": lane["state_root"],
                    "VSCODE_WINDOWS_USER_DATA": lane["state_root"] + "/runs/" + run_root.name + "/user-data",
                    "VSCODE_WINDOWS_USE_SCHEDULED_TASK": "1",
                    "VSCODE_WINDOWS_LAUNCH_TASK": "VSCodeHarnessLaunch-" + run_root.name,
                    "VSCODE_WINDOWS_INPUT_TASK": "VSCodeHarnessInput-" + run_root.name,
                    "VSCODE_REMOTE_AUTHORITY": "ssh-remote+archsurface-test",
                    "VSCODE_REMOTE_SERVER_COMMIT": config["commit"],
                    "VSCODE_REMOTE_SERVER_INSTALL_PATH": lane["server_install_root"],
                    "VSCODE_REMOTE_SERVER_DATA_DIR": lane["server_data_dir"],
                    "VSCODE_REMOTE_SSH_EXTENSIONS_SOURCE": lane["remote_extensions"],
                    "VSCODE_SKIP_CLIENT_SETUP": "true"})
    if 'server_probe' in config:
        env['VSCODE_PACKAGED_SERVER_ROOT'] = config['server_probe']['root']
        env['VSCODE_PACKAGED_SERVER_SOURCE_REPO'] = config['server_probe']['transport_source_repository']
    if 'contributed_profile_fixture' in config:
        env['VSCODE_CONTRIBUTED_PROFILE_FIXTURE'] = config['contributed_profile_fixture']['vsix']
    if 'disposal_fixture' in config:
        env['VSCODE_DISPOSAL_FIXTURE'] = config['disposal_fixture']['vsix']
    return env


class Journal:
    def __init__(self, root):
        self.root = Path(root)
        self.started = time.monotonic()

    def record(self, stage, status, **fields):
        record = {"time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                  "elapsed_seconds": round(time.monotonic() - self.started, 1),
                  "controller_pid": os.getpid(), "controller_start_ticks": process_identity(os.getpid()),
                  "stage": stage, "status": status, **fields}
        if "child_pid" in record:
            record["child_start_ticks"] = process_identity(record["child_pid"])
        with (self.root / "events.jsonl").open("a") as stream:
            stream.write(json.dumps(record) + "\n")
        write_json(self.root / "status.json", record)
        print(f"[{record['time']}] {stage}: {status}" + (f" — {fields['detail']}" if 'detail' in fields else ""), flush=True)


def process_identity(pid):
    try:
        fields = Path(f"/proc/{int(pid)}/stat").read_text().rsplit(")", 1)[1].split()
        return fields[19] if fields[0] != "Z" else None
    except (OSError, IndexError, ValueError):
        return None


def acquire_lock(kind="matrix"):
    path = Path(os.environ.get("XDG_RUNTIME_DIR", "/tmp")) / f"vscode-restoration-{kind}-{os.getuid()}.lock"
    handle = path.open("a+")
    try:
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError as error:
        handle.close()
        raise InfrastructureError(f"Another {kind} owns the test environment; it has not been interrupted") from error
    return handle
