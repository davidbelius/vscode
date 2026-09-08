#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
"""Exercise real process start, signal, detach and ownership boundaries."""
import importlib.util
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest

import harness_runtime as harness

SCRIPTS = Path(__file__).resolve().parent


def wait_for(predicate, timeout=10):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        result = predicate()
        if result:
            return result
        time.sleep(.05)
    raise AssertionError('Timed out observing fixture')


class LifecycleTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def module(self, name):
        spec = importlib.util.spec_from_file_location(name, SCRIPTS / name)
        result = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(result)
        return result

    def test_sigterm_records_interruption_and_reaps_detached_child(self):
        # A real scenario child creates a new session, like the Electron GUI.
        # Its TERM-ignoring child must be collected even after the parent exits.
        fixture = self.root / 'fixture.py'
        detached = self.root / 'detached.json'
        fixture.write_text("""import json, os, pathlib, signal, subprocess, sys, time
child = subprocess.Popen([sys.executable, '-c',
    'import signal,time; signal.signal(signal.SIGTERM, signal.SIG_IGN); time.sleep(120)'], start_new_session=True)
time.sleep(.2)
pathlib.Path(sys.argv[1]).write_text(json.dumps({'pid': child.pid}))
time.sleep(120)
""")
        root = self.root / 'run'
        root.mkdir()
        code = """import importlib.util, os, pathlib, sys
sys.path.insert(0, sys.argv[1])
try:
    from harness_lifecycle import controller_signals, RunInterrupted
except ImportError:
    from contextlib import nullcontext as controller_signals
    RunInterrupted = KeyboardInterrupt
from harness_runtime import Journal
spec = importlib.util.spec_from_file_location('runner', pathlib.Path(sys.argv[1]) / 'run-restoration-matrix.py')
runner = importlib.util.module_from_spec(spec); spec.loader.exec_module(runner)
root = pathlib.Path(sys.argv[2]); journal = Journal(root)
with controller_signals():
    try:
        runner.run_stage('fixture', [sys.executable, sys.argv[3], sys.argv[4]], os.environ.copy(), root, journal, timeout=120)
    except RunInterrupted as error:
        journal.record('run', 'interrupted', acceptance_passed=False)
        sys.exit(128 + error.signum)
"""
        other = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(120)'])
        with (self.root / 'fixture.log').open('w') as log:
            proc = subprocess.Popen([sys.executable, '-c', code, str(SCRIPTS), str(root), str(fixture), str(detached)],
                                    stdout=log, stderr=log)
        orphan = None
        try:
            wait_for(lambda: detached.exists() or proc.poll() is not None)
            self.assertTrue(detached.exists(), (self.root / 'fixture.log').read_text())
            orphan = json.loads(detached.read_text())['pid']
            proc.send_signal(signal.SIGTERM)
            proc.send_signal(signal.SIGTERM)
            self.assertEqual(proc.wait(timeout=20), 143, (self.root / 'fixture.log').read_text())
            self.assertIsNone(harness.process_identity(orphan))
            self.assertIsNone(other.poll(), 'Unrelated process was stopped')
            self.assertEqual(harness.read_json(root / 'status.json')['status'], 'interrupted')
        finally:
            if proc.poll() is None: proc.kill()
            proc.wait()
            if (root / 'status.json').exists():
                scenario = harness.read_json(root / 'status.json').get('child_pid')
                if scenario and harness.process_identity(scenario): os.kill(scenario, signal.SIGKILL)
            if orphan and harness.process_identity(orphan): os.kill(orphan, signal.SIGKILL)
            other.terminate(); other.wait()

    def test_detach_owns_directory_and_reports_immediate_setup_error(self):
        runner = SCRIPTS / 'run-restoration-matrix.py'
        root = self.root / 'new-run'
        result = subprocess.run([sys.executable, str(runner), str(self.root / 'missing.json'), '--lane', 'local',
                                 '--mode', 'preflight', '--run-root', str(root), '--detach'],
                                capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 2)
        self.assertTrue((root / 'status.json').is_file(), result.stdout + result.stderr)
        state = harness.read_json(root / 'status.json')
        self.assertEqual(state['status'], 'infrastructure_failure')
        self.assertIsNone(harness.process_identity(state['controller_pid']))

    def test_stop_refuses_a_reused_pid(self):
        lifecycle = self.module('harness_lifecycle.py')
        harness.write_json(self.root / 'status.json', {'controller_pid': os.getpid(), 'controller_start_ticks': 'wrong'})
        with self.assertRaisesRegex(harness.InfrastructureError, 'identity'):
            lifecycle.stop_controller(self.root, timeout=1)

    def test_stage_timeout_reaps_direct_child_after_environment_replacement(self):
        runner = self.module('run-restoration-matrix.py')
        # A directly owned executable may re-exec with a sanitized environment.
        # The marker scan can no longer find it, but Popen still owns that child.
        code = 'import os,sys; os.execve(sys.executable, [sys.executable, "-c", "import time; time.sleep(120)"], {})'
        try:
            with self.assertRaisesRegex(harness.InfrastructureError, 'execution deadline'):
                runner.run_stage('sanitized-child', [sys.executable, '-c', code],
                                 os.environ.copy(), self.root, harness.Journal(self.root), timeout=.5)
            child = harness.read_json(self.root / 'status.json')['child_pid']
            self.assertIsNone(harness.process_identity(child))
        finally:
            record = harness.read_json(self.root / 'status.json')
            child = record.get('child_pid')
            if child and harness.process_identity(child) == record.get('child_start_ticks'):
                os.kill(child, signal.SIGKILL)
                try:
                    os.waitpid(child, 0)
                except ChildProcessError:
                    pass

    def test_shared_tmux_daemon_and_its_children_are_not_generic_cleanup_targets(self):
        lifecycle = self.module('harness_lifecycle.py')
        owner = 'fixture-' + str(os.getpid())
        ready = self.root / 'shared.json'
        code = """import ctypes,json,os,pathlib,subprocess,sys,time
assert ctypes.CDLL(None).prctl(15, b'tmux: server', 0, 0, 0) == 0
child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(120)'])
pathlib.Path(sys.argv[1]).write_text(json.dumps({'pid': os.getpid(), 'child': child.pid}))
time.sleep(120)
"""
        daemon = subprocess.Popen([sys.executable, '-c', code, str(ready)],
                                  env={**os.environ, lifecycle.OWNER_ENV: owner})
        child = None
        try:
            wait_for(ready.exists)
            child = json.loads(ready.read_text())['child']
            self.assertEqual(lifecycle.owned_processes(owner), {})
            lifecycle.terminate_owned(owner, timeout=.5)
            self.assertIsNone(daemon.poll())
            self.assertIsNotNone(harness.process_identity(child))
        finally:
            daemon.terminate(); daemon.wait()
            if child and harness.process_identity(child): os.kill(child, signal.SIGKILL)

    def test_detached_start_stop_and_duplicate_root_preserve_ownership(self):
        lifecycle = self.module('harness_lifecycle.py')
        root = self.root / 'managed'
        fixture = self.root / 'controller.py'
        fixture.write_text("""import pathlib, sys, time
sys.path.insert(0, sys.argv[1])
from harness_lifecycle import controller_signals, mark_started, RunInterrupted
from harness_runtime import Journal
root = pathlib.Path(sys.argv[2]); root.mkdir()
with controller_signals():
    journal = Journal(root)
    try:
        journal.record('preflight', 'passed')
        mark_started(root)
        time.sleep(120)
    except RunInterrupted as error:
        journal.record('run', 'interrupted', acceptance_passed=False)
        sys.exit(128 + error.signum)
""")
        argv = [sys.executable, str(fixture), str(SCRIPTS), str(root)]
        self.assertEqual(lifecycle.detached(argv, root, timeout=5), 0)
        try:
            before = (root / 'launch-ready.json').read_text()
            with self.assertRaisesRegex(harness.InfrastructureError, 'reuse'):
                lifecycle.detached(argv, root, timeout=5)
            self.assertEqual((root / 'launch-ready.json').read_text(), before)
        finally:
            final = lifecycle.stop_controller(root, timeout=5)
        self.assertEqual(final['status'], 'interrupted')

    def test_startup_deadline_stops_child_without_launch_receipt(self):
        lifecycle = self.module('harness_lifecycle.py')
        root = self.root / 'stalled'
        pid_file = self.root / 'pid.json'
        code = ('import os,pathlib,sys,time; pathlib.Path(sys.argv[1]).write_text(str(os.getpid())); time.sleep(120)')
        with self.assertRaisesRegex(harness.InfrastructureError, 'startup exceeded'):
            lifecycle.detached([sys.executable, '-c', code, str(pid_file)], root, timeout=.5)
        self.assertIsNone(harness.process_identity(int(pid_file.read_text())))


if __name__ == '__main__':
    unittest.main()
