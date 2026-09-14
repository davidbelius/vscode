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
import uuid

from harness_runtime import (InfrastructureError, Journal, acquire_lock, command, environment,
                             load_config, powershell, preflight, provision_terminal_sessions, ps_quote, snapshot, ssh_args,
                             verify_snapshot, write_json)
from windows_transport import remote_command
from harness_lifecycle import (OWNER_ENV, RunInterrupted, controller_signals, detached,
                               mark_started, terminate_owned)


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


def run_stage(stage, args, env, root, journal, *, timeout, lock_fd=None, cwd=None, on_started=None):
    owner = uuid.uuid4().hex
    env = {**env, OWNER_ENV: owner}
    with (root / f"{stage}.log").open("w") as log:
        child = None
        try:
            child = subprocess.Popen(args, env=env, cwd=cwd or root, stdout=log, stderr=subprocess.STDOUT,
                                     start_new_session=True, pass_fds=(() if lock_fd is None else (lock_fd,)))
            deadline = time.monotonic() + timeout
            journal.record(stage, "running", child_pid=child.pid, log=str(root / f"{stage}.log"))
            scenario_status = on_started(child, env) if on_started else None
            while True:
                try:
                    status = child.wait(timeout=min(30, max(0.01, deadline - time.monotonic())))
                    if status == 0 and scenario_status is not None:
                        # A clean operator exit/cleanup must never erase the
                        # regression's RED or infrastructure failure.
                        status = scenario_status
                    journal.record(stage, "passed" if status == 0 else "infrastructure_failure" if status == 2 else "unresolved_failure",
                                   child_pid=child.pid, exit_code=status)
                    return status
                except subprocess.TimeoutExpired:
                    if time.monotonic() >= deadline:
                        raise InfrastructureError(f"{stage} exceeded its {timeout}s execution deadline; inspect its log before classifying")
                    progress = root / "matrix/results.log"
                    latest = progress.read_text().splitlines()[-1] if progress.exists() and progress.stat().st_size else ""
                    journal.record(stage, "running", child_pid=child.pid, detail=latest)
        finally:
            # Also covers GUI descendants which deliberately create a new
            # session and are no longer in the scenario process group.
            # Popen ownership remains authoritative for the direct child even
            # if it re-execs with a sanitized environment and loses our marker.
            if child and child.poll() is None:
                child.terminate()
            try:
                terminate_owned(owner)
            finally:
                if child:
                    try:
                        child.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        child.kill()
                        try:
                            child.wait(timeout=5)
                        except subprocess.TimeoutExpired as error:
                            raise InfrastructureError(f'Could not reap the directly owned {stage} child {child.pid}') from error


def cursor_case_requested(mode, cases):
    return mode == 'full' or (mode == 'focused' and 'native-cursor-tab-list' in cases)


def cursor_result_status(exit_code, result):
    if exit_code == 0 and result.get('status') == 'passed':
        return 0
    if exit_code != 0 and result.get('status') == 'unresolved_failure':
        return 2 if result.get('type') == 'InfrastructureError' else 1
    raise InfrastructureError('Cursor regression exit status and result receipt disagree')


def run_native_cursor_case(config, lane, scripts, root, journal):
    # Reuse the exact operator protocol and unchanged GUI reproducer. This
    # nested evidence directory has its own truthful native-only preflight,
    # while the parent retains the full matrix's extension-dependent facts.
    case_root = root / 'native-cursor-tab-list'
    case_root.mkdir()
    (case_root / 'harness').symlink_to(scripts, target_is_directory=True)
    write_json(case_root / 'candidate.json', config)
    facts = preflight(config, lane, scripts, require_terminal_sessions=False)
    write_json(case_root / 'preflight.json', facts)
    env = environment(config, lane, scripts, root, require_terminal_sessions=False)
    env.update(VSCODE_OPERATOR_ROOT=str(case_root), VSCODE_TEST_MODE='operator',
               VSCODE_NATIVE_HANDOFF_BASE=str(case_root / 'operator-state'))
    write_json(case_root / 'adapter.json', {key: value for key, value in env.items() if key.startswith('VSCODE_')})

    def drive(child, stage_env):
        journal.record('native-cursor-tab-list', 'running', child_pid=child.pid)
        deadline = time.monotonic() + 120
        while not (case_root / 'operator/state.json').exists():
            if child.poll() is not None:
                raise InfrastructureError('Native cursor operator exited before readiness')
            if time.monotonic() >= deadline:
                raise InfrastructureError('Native cursor operator did not become ready')
            time.sleep(.2)
        with (case_root / 'regression.log').open('w') as log:
            try:
                result = subprocess.run([sys.executable, str(scripts / 'cursor-tab-list-regression.py'), str(case_root)],
                                        env=stage_env, stdout=log, stderr=subprocess.STDOUT, timeout=300)
            except subprocess.TimeoutExpired as error:
                # A queued action might still execute: do not replay it or
                # enqueue another action. The scoped stage cleanup owns it.
                raise InfrastructureError('Native cursor regression timed out; preserve its pending action') from error
        record_path = case_root / 'operator/cursor-tab-list-regression/result.json'
        if not record_path.is_file():
            raise InfrastructureError('Native cursor regression did not record its outcome')
        outcome = cursor_result_status(result.returncode, json.loads(record_path.read_text()))
        # Finish only after acknowledged actions; the existing protocol rejects
        # an outstanding request or dead actor. Cleanup failure remains failure.
        command([sys.executable, str(scripts / 'operator_workbench.py'), 'send', str(case_root), 'finish'],
                env=stage_env, timeout=190)
        return outcome

    result = run_stage('operator', ['bash', str(scripts / 'native-tmux-bidirectional-restart.sh'), '19527'],
                       env, case_root, Journal(case_root), timeout=900, on_started=drive)
    journal.record('native-cursor-tab-list', 'passed' if result == 0 else
                   'infrastructure_failure' if result == 2 else 'unresolved_failure', exit_code=result)
    return result


def cleanup_windows(config, env, scenario_started):
    # Even a failed GUI stop must not prevent teardown of run-specific tasks.
    errors = []
    if scenario_started:
        try:
            command([env['VSCODE_EXTERNAL_KILL']], env=env, timeout=60)
        except (InfrastructureError, OSError) as error:
            errors.append(str(error))
    lane = config['lanes']['windows-remote']
    for key in ('VSCODE_WINDOWS_LAUNCH_TASK', 'VSCODE_WINDOWS_INPUT_TASK'):
        try:
            task = ps_quote(env[key])
            powershell(lane, f"$ErrorActionPreference='Stop'; if (Get-ScheduledTask -TaskName {task} -ErrorAction SilentlyContinue) {{ Stop-ScheduledTask -TaskName {task}; Unregister-ScheduledTask -TaskName {task} -Confirm:$false }}")
        except (InfrastructureError, OSError) as error:
            errors.append(str(error))
    if errors:
        raise InfrastructureError('Windows cleanup failed: ' + '; '.join(errors))


def requires_terminal_sessions(mode, cases=(), operator_kind=None):
    if mode == 'smoke':
        return False
    if mode == 'operator':
        return operator_kind == 'terminal-sessions'
    if mode == 'focused':
        # Unknown/non-native names conservatively keep the extension gate;
        # the dispatcher separately rejects unrecognized case selections.
        return any(not name.startswith('native-') and name != 'packaged-server-create-process'
                   for name in cases)
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--lane", choices=("local", "windows-remote"), required=True)
    parser.add_argument("--mode", choices=("preflight", "smoke", "focused", "full", "operator"), default="full")
    parser.add_argument("--operator-kind", choices=("native", "terminal-sessions"),
                        help="Hold an isolated GUI for explicit manual actions; never grants acceptance")
    parser.add_argument("--case", action="append", default=[], help="Exact case name; repeat for focused mode")
    parser.add_argument("--require-release", choices=("stable", "insider"))
    parser.add_argument("--run-root", required=True, type=Path)
    parser.add_argument("--detach", action="store_true", help="Start with a verified preflight handshake and persistent logs")
    args = parser.parse_args()
    if args.operator_kind and args.mode != "operator":
        parser.error("--operator-kind requires --mode operator")
    if bool(args.case) != (args.mode == "focused"):
        parser.error("focused mode requires --case; other modes run their complete scope")
    if any(not re.fullmatch(r"[a-z0-9-]+", name) for name in args.case):
        parser.error("case names must use lowercase letters, digits and hyphens")
    root = args.run_root.expanduser().resolve()
    # Names cross Windows Task Scheduler and SSH/SCP boundaries.
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", root.name):
        parser.error("run-root basename must use only letters, digits, underscores and hyphens")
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
    env = None
    provisioned = False
    scenario_started = False
    result = 2
    try:
        journal.record("preflight", "running")
        config = load_config(args.manifest)
        if args.mode == 'full' and 'server_probe' not in config:
            raise InfrastructureError('Full mode requires server_probe so the packaged server gate cannot be silently skipped')
        if (args.mode == 'full' or any(case in args.case for case in ('native-contributed-profile-focus', 'native-contributed-default-restoration'))) and 'contributed_profile_fixture' not in config:
            raise InfrastructureError('Contributed-profile focus coverage requires its pinned minimal fixture')
        if (args.mode == 'full' or 'native-pseudoterminal-disposal' in args.case) and 'disposal_fixture' not in config:
            raise InfrastructureError('Disposal coverage requires its pinned minimal fixture')
        if args.require_release and config["release"] != args.require_release:
            raise InfrastructureError("Manifest release differs from the selected compatibility entry point")
        if args.lane not in config["lanes"]:
            raise InfrastructureError(f"No configuration for {args.lane}")
        # Shared with existing shell dispatchers; acquire before any tasks,
        # ports, profiles or remote helpers can be changed.
        lock = acquire_lock() if args.mode != "preflight" else None
        source = Path(__file__).resolve().parent
        write_json(root / "candidate.json", config)
        needs_sessions = requires_terminal_sessions(args.mode, args.case, args.operator_kind)
        facts = preflight(config, args.lane, source, require_terminal_sessions=needs_sessions)
        write_json(root / "preflight.json", facts)
        journal.record("preflight", "passed")
        if args.mode == "preflight":
            journal.record("run", "preflight_passed", acceptance_passed=False)
            return 0
        mark_started(root)
        scripts = root / "harness"
        hashes = snapshot(source, scripts)
        if needs_sessions:
            shutil.copy2(config["extension_vsix"], root / "extension.vsix")
            (root / "extension.vsix").chmod(0o444)
            config["extension_vsix"] = str(root / "extension.vsix")
            if args.lane == 'windows-remote':
                journal.record('terminal_sessions_provision', 'running')
                provision = provision_terminal_sessions(config, args.lane, config['extension_vsix'], facts['extension'])
                write_json(root / 'terminal-sessions-provision.json', provision)
                journal.record('terminal_sessions_provision', 'passed')
        for fixture_key in ('contributed_profile_fixture', 'disposal_fixture'):
            if fixture_key not in config:
                continue
            fixture = root / (fixture_key + '.vsix')
            shutil.copy2(config[fixture_key]['vsix'], fixture)
            fixture.chmod(0o444)
            config[fixture_key]['vsix'] = str(fixture)
        env = environment(config, args.lane, scripts, root, require_terminal_sessions=needs_sessions)
        matrix_cases = [name for name in args.case if name != 'native-cursor-tab-list']
        if matrix_cases:
            env["VSCODE_MATRIX_CASE_FILTER"] = ",".join(dict.fromkeys(matrix_cases))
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
        scenario_started = True
        result = run_stage("smoke", ["bash", str(scripts / "native-tmux-bidirectional-restart.sh"), "19525"],
                           smoke_env, root, journal, timeout=900)
        if result:
            journal.record("run", "infrastructure_failure" if result == 2 else "unresolved_failure", acceptance_passed=False, failed_stage="smoke")
            return result
        verify_snapshot(scripts, hashes)
        if args.lane == "windows-remote":
            verify_windows(config, env)
        if cursor_case_requested(args.mode, args.case):
            result = run_native_cursor_case(config, args.lane, scripts, root, journal)
            if result:
                journal.record('run', 'infrastructure_failure' if result == 2 else 'unresolved_failure',
                               acceptance_passed=False, failed_stage='native-cursor-tab-list')
                return result
        if args.mode == 'full' or (args.mode == 'focused' and matrix_cases):
            result = run_stage("matrix", ["bash", str(scripts / "comprehensive-restoration-stress.sh")],
                               env, root, journal, timeout=21600, lock_fd=lock.fileno())
        elif args.mode == "operator":
            kind = args.operator_kind or "native"
            operator_env = {**env, "VSCODE_OPERATOR_ROOT": str(root),
                            "VSCODE_TEST_MODE": "operator", "VSCODE_TS_TEST_MODE": "operator"}
            # The Windows adapter uses the native base as the explicit signal
            # to disable Terminal Sessions. Never set both fixture selectors.
            base_key = "VSCODE_NATIVE_HANDOFF_BASE" if kind == "native" else "VSCODE_TS_HANDOFF_BASE"
            operator_env[base_key] = str(root / "operator-state")
            script = ("native-tmux-bidirectional-restart.sh" if kind == "native"
                      else "terminal-sessions-bidirectional-restart.sh")
            result = run_stage("operator", ["bash", str(scripts / script), "19527"],
                               operator_env, root, journal, timeout=21600)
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
    except (RunInterrupted, KeyboardInterrupt) as error:
        result = 128 + getattr(error, 'signum', signal.SIGINT)
        journal.record("run", "interrupted", acceptance_passed=False, exit_code=result)
        return result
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
            try:
                cleanup_windows(config, env, scenario_started)
            except InfrastructureError as error:
                # A cleanup problem cannot be hidden by a preceding pass.
                journal.record("cleanup", "infrastructure_failure", detail=str(error), acceptance_passed=False)
                if lock:
                    lock.close()
                raise SystemExit(2)
        if lock:
            lock.close()


if __name__ == "__main__":
    with controller_signals():
        sys.exit(main())
