#!/usr/bin/env python3
"""Run a Linux package task with explicit cwd, Node, identity and resource checks."""
import argparse
import os
from pathlib import Path
import sys

from harness_runtime import InfrastructureError, Journal, acquire_lock, command, load_config, require_file
from importlib.util import module_from_spec, spec_from_file_location

spec = spec_from_file_location("matrix_runner", Path(__file__).with_name("run-restoration-matrix.py"))
runner = module_from_spec(spec)
spec.loader.exec_module(runner)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--run-root", type=Path, required=True)
    parser.add_argument("--task", choices=("vscode-linux-x64", "vscode-reh-linux-x64"), required=True)
    parser.add_argument("--heap-mb", type=int, default=6144)
    args = parser.parse_args()
    root, source = args.run_root.expanduser().resolve(), args.source.expanduser().resolve()
    root.mkdir(parents=True, exist_ok=False)
    journal = Journal(root)
    lock = None
    try:
        journal.record("build_preflight", "running")
        lock = acquire_lock("build")
        config = load_config(args.manifest)
        if not 1024 <= args.heap_mb <= 8192:
            raise InfrastructureError("Build heap must be between 1024 and 8192 MiB")
        require_file(config["node"], executable=True)
        gulp = source / "node_modules/gulp/bin/gulp.js"
        require_file(gulp)
        require_file(source / ".nvmrc")
        expected = (source / ".nvmrc").read_text().strip().lstrip("v")
        if command([config["node"], "--version"]).lstrip("v") != expected:
            raise InfrastructureError("Configured Node does not match the build source .nvmrc")
        group = Path(f"/sys/fs/cgroup/user.slice/user-{os.getuid()}.slice")
        require_file(group / "memory.current")
        require_file(group / "memory.max")
        current, maximum = int((group / "memory.current").read_text()), (group / "memory.max").read_text().strip()
        if maximum == "max" or int(maximum) > 10 * 1024**3:
            raise InfrastructureError("Expected the ArchSurface account's <=10 GiB memory limit")
        if int(maximum) - current < (args.heap_mb + 1024) * 1024**2:
            raise InfrastructureError(f"Insufficient cgroup headroom for heap {args.heap_mb} MiB plus native allocations; current={current}")
        # Do not inherit Electron CLI mode or somebody else's build variables.
        env = {k: v for k, v in os.environ.items() if not k.startswith(("VSCODE_", "ELECTRON_", "npm_config_"))}
        env.update(PATH=str(Path(config["node"]).parent) + os.pathsep + env.get("PATH", ""),
                   NODE_OPTIONS=f"--max-old-space-size={args.heap_mb}", VSCODE_QUALITY=config["release"],
                   BUILD_SOURCEVERSION=config["commit"])
        journal.record("build_preflight", "passed", source=str(source), node=config["node"], memory_current=current)
        return runner.run_stage("build", [config["node"], str(gulp), args.task],
                                env, root, journal, timeout=7200, cwd=source)
    except (InfrastructureError, ValueError, OSError) as error:
        journal.record("build", "infrastructure_failure", detail=str(error))
        return 2
    finally:
        if lock:
            lock.close()


if __name__ == "__main__":
    sys.exit(main())
