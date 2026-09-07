#!/usr/bin/env python3
"""Run either release line through the same frozen local/Windows GUI harness."""
import argparse
import json
import os
from pathlib import Path
import re
import signal
import shutil
import subprocess
import sys
import time
import traceback

from harness_runtime import (InfrastructureError, Journal, acquire_lock, command, environment,
                             load_config, powershell, preflight, ps_quote, snapshot, ssh_args,
                             verify_snapshot, write_json)
from windows_transport import remote_command


def windows_snapshot(config, env, scripts, hashes):
    lane = config["lanes"]["windows-remote"]
    target = env["VSCODE_WINDOWS_SCRIPTS"]
    powershell(lane, f"$ErrorActionPreference='Stop'; New-Item -ItemType Directory -Path {ps_quote(target)} | Out-Null")
    args = ["scp", "-q", "-i", lane["key"], "-o", "BatchMode=yes", "-o", "IdentitiesOnly=yes",
            "-o", "StrictHostKeyChecking=yes", "-o", "ConnectTimeout=10"]
    # Transfer the same byte-identical files, including imports and task
    # trampolines, into a fresh directory. Existing tasks are never repointed.
    files = [str(scripts / name) for name in hashes]
    command([*args, *files, str(scripts / "sha256.json"), f"{lane['host']}:{target}/"], timeout=120)
    code = f"""$ErrorActionPreference='Stop'
& {ps_quote(target + '/prepare-harness-windows.ps1')} -Scripts {ps_quote(target)} -Python {ps_quote(lane['python'])} -StateRoot {ps_quote(lane['state_root'])} -LaunchTask {ps_quote(env['VSCODE_WINDOWS_LAUNCH_TASK'])} -InputTask {ps_quote(env['VSCODE_WINDOWS_INPUT_TASK'])}
"""
    powershell(lane, code)


def verify_windows(config, env):
    lane = config["lanes"]["windows-remote"]
    target = env["VSCODE_WINDOWS_SCRIPTS"]
    powershell(lane, f"& {ps_quote(target + '/prepare-harness-windows.ps1')} -Scripts {ps_quote(target)} -VerifyOnly")


def capture_failure_logs(config, env, root):
    lane = config["lanes"]["windows-remote"]
    args = [lane["python"], env["VSCODE_WINDOWS_SCRIPTS"] + "/collect-harness-client-logs.py",
            "--profile", env["VSCODE_WINDOWS_USER_DATA"]]
    output = command([*ssh_args(lane), remote_command(args)], timeout=30)
    write_json(root / "windows-client-failure-logs.json", json.loads(output))


def run_stage(stage, args, env, root, journal, *, timeout, lock_fd=None, cwd=None):
    with (root / f"{stage}.log").open("w") as log:
        child = subprocess.Popen(args, env=env, cwd=cwd or root, stdout=log, stderr=subprocess.STDOUT,
                                 start_new_session=True, pass_fds=(() if lock_fd is None else (lock_fd,)))
        deadline = time.monotonic() + timeout
        journal.record(stage, "running", child_pid=child.pid, log=str(root / f"{stage}.log"))
        try:
            while True:
                try:
                    status = child.wait(timeout=min(30, max(0.01, deadline - time.monotonic())))
                    journal.record(stage, "passed" if status == 0 else "infrastructure_failure" if status == 2 else "unresolved_failure",
                                   child_pid=child.pid, exit_code=status)
                    return status
                except subprocess.TimeoutExpired:
                    if time.monotonic() >= deadline:
                        raise InfrastructureError(f"{stage} exceeded its {timeout}s execution deadline; inspect its log before classifying")
                    progress = root / "matrix/results.log"
                    latest = progress.read_text().splitlines()[-1] if progress.exists() and progress.stat().st_size else ""
                    journal.record(stage, "running", child_pid=child.pid, detail=latest)
        except BaseException:
            # Only this runner's process group, never an image-name/global kill.
            if child.poll() is None:
                os.killpg(child.pid, signal.SIGTERM)
                try:
                    child.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    os.killpg(child.pid, signal.SIGKILL)
                    child.wait()
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--lane", choices=("local", "windows-remote"), required=True)
    parser.add_argument("--mode", choices=("preflight", "smoke", "focused", "full"), default="full")
    parser.add_argument("--case", action="append", default=[], help="Exact case name; repeat for focused mode")
    parser.add_argument("--require-release", choices=("stable", "insider"))
    parser.add_argument("--run-root", required=True, type=Path)
    args = parser.parse_args()
    if bool(args.case) != (args.mode == "focused"):
        parser.error("focused mode requires --case; other modes run their complete scope")
    if any(not re.fullmatch(r"[a-z0-9-]+", name) for name in args.case):
        parser.error("case names must use lowercase letters, digits and hyphens")
    root = args.run_root.expanduser().resolve()
    # Names cross Windows Task Scheduler and SSH/SCP boundaries.
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", root.name):
        parser.error("run-root basename must use only letters, digits, underscores and hyphens")
    root.mkdir(parents=True, exist_ok=False)
    journal = Journal(root)
    lock = None
    env = None
    provisioned = False
    result = 2
    try:
        journal.record("preflight", "running")
        config = load_config(args.manifest)
        if args.require_release and config["release"] != args.require_release:
            raise InfrastructureError("Manifest release differs from the selected compatibility entry point")
        if args.lane not in config["lanes"]:
            raise InfrastructureError(f"No configuration for {args.lane}")
        # Shared with existing shell dispatchers; acquire before any tasks,
        # ports, profiles or remote helpers can be changed.
        lock = acquire_lock() if args.mode != "preflight" else None
        source = Path(__file__).resolve().parent
        write_json(root / "candidate.json", config)
        facts = preflight(config, args.lane, source)
        write_json(root / "preflight.json", facts)
        journal.record("preflight", "passed")
        if args.mode == "preflight":
            journal.record("run", "preflight_passed", acceptance_passed=False)
            return 0
        scripts = root / "harness"
        hashes = snapshot(source, scripts)
        shutil.copy2(config["extension_vsix"], root / "extension.vsix")
        (root / "extension.vsix").chmod(0o444)
        config["extension_vsix"] = str(root / "extension.vsix")
        env = environment(config, args.lane, scripts, root)
        if args.case:
            env["VSCODE_MATRIX_CASE_FILTER"] = ",".join(dict.fromkeys(args.case))
        env["VSCODE_MATRIX_LOCK_FD"] = str(lock.fileno())
        # Values contain paths, never private-key contents or ambient env.
        write_json(root / "adapter.json", {k: v for k, v in env.items() if k.startswith("VSCODE_")})
        if args.lane == "windows-remote":
            journal.record("windows_snapshot", "running")
            provisioned = True
            windows_snapshot(config, env, scripts, hashes)
            journal.record("windows_snapshot", "passed")
        verify_snapshot(scripts, hashes)
        smoke_env = {**env, "VSCODE_TEST_MODE": "harness-smoke",
                     "VSCODE_NATIVE_HANDOFF_BASE": str(root / "smoke-state")}
        result = run_stage("smoke", ["bash", str(scripts / "native-tmux-bidirectional-restart.sh"), "19525"],
                           smoke_env, root, journal, timeout=900)
        if result:
            journal.record("run", "infrastructure_failure" if result == 2 else "unresolved_failure", acceptance_passed=False, failed_stage="smoke")
            return result
        verify_snapshot(scripts, hashes)
        if args.lane == "windows-remote":
            verify_windows(config, env)
        if args.mode in ("focused", "full"):
            result = run_stage("matrix", ["bash", str(scripts / "comprehensive-restoration-stress.sh")],
                               env, root, journal, timeout=21600, lock_fd=lock.fileno())
        verify_snapshot(scripts, hashes)
        if args.lane == "windows-remote":
            verify_windows(config, env)
        journal.record("run", "passed" if result == 0 else "infrastructure_failure" if result == 2 else "unresolved_failure",
                       acceptance_passed=(args.mode == "full" and result == 0), mode=args.mode)
        return result
    except (InfrastructureError, ValueError, OSError) as error:
        result = 2
        journal.record("run", "infrastructure_failure", detail=str(error), acceptance_passed=False)
        return 2
    except KeyboardInterrupt:
        result = 130
        journal.record("run", "interrupted", acceptance_passed=False)
        return 130
    except Exception as error:
        result = 1
        (root / "controller-error.log").write_text(traceback.format_exc())
        journal.record("run", "unresolved_failure", detail=f"Unexpected controller error: {error}", acceptance_passed=False)
        return 1
    finally:
        if provisioned:
            if result:
                try:
                    capture_failure_logs(config, env, root)
                except (InfrastructureError, ValueError, OSError) as error:
                    # Preserve the original failed stage even if evidence
                    # transport is unavailable; never replace it with a pass.
                    (root / "failure-log-capture-error.txt").write_text(str(error))
            # Finish only the run-specific helper tasks. Frozen evidence stays.
            lane = config["lanes"]["windows-remote"]
            try:
                powershell(lane, f"$ErrorActionPreference='Stop'; " + "; ".join(
                    f"if (Get-ScheduledTask -TaskName {ps_quote(env[key])} -ErrorAction SilentlyContinue) {{ Stop-ScheduledTask -TaskName {ps_quote(env[key])}; Unregister-ScheduledTask -TaskName {ps_quote(env[key])} -Confirm:$false }}"
                    for key in ("VSCODE_WINDOWS_LAUNCH_TASK", "VSCODE_WINDOWS_INPUT_TASK")))
            except InfrastructureError as error:
                # A cleanup problem cannot be hidden by a preceding pass.
                journal.record("cleanup", "infrastructure_failure", detail=str(error), acceptance_passed=False)
                if lock:
                    lock.close()
                raise SystemExit(2)
        if lock:
            lock.close()


if __name__ == "__main__":
    sys.exit(main())
