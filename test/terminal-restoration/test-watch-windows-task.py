#!/usr/bin/env python3
"""Pure observer failure injection; no Windows job actions."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import Mock, patch

spec = importlib.util.spec_from_file_location('watcher', Path(__file__).with_name('watch-windows-task.py'))
watcher = importlib.util.module_from_spec(spec)
spec.loader.exec_module(watcher)
TASK = 'VSCodeRestoration-Fixture'
TIME = '2026-09-14T00:00:00.0000000Z'


class Tests(unittest.TestCase):
    def value(self, **kwargs):
        return dict(task=TASK, lastRunTime=TIME, state='Ready', lastTaskResult=0,
                    freeBytes=20 * 1024 ** 3, **kwargs)

    def test_exact_invocation_identity(self):
        self.assertEqual(watcher.classify(self.value(), TASK, TIME), 'terminal')
        for field in ('task', 'lastRunTime'):
            value = self.value()
            value[field] = 'different'
            self.assertEqual(watcher.classify(value, TASK, TIME), 'identity_changed')

    def test_incomplete_identity_is_unknown_not_replacement(self):
        for field in ('task', 'lastRunTime', 'state', 'lastTaskResult'):
            value = self.value()
            del value[field]
            self.assertEqual(watcher.classify(value, TASK, TIME), 'unknown')
        for value in ({}, [], None, {'task': TASK}, {**self.value(), 'lastTaskResult': False}):
            self.assertEqual(watcher.classify(value, TASK, TIME), 'unknown')

    def test_scheduler_status_is_not_completion(self):
        for state in ('Running', 'Queued', 'Ready', 'Disabled', 'Unknown'):
            for result in range(267008, 267015):
                value = self.value()
                value.update(state=state, lastTaskResult=result)
                self.assertNotEqual(watcher.classify(value, TASK, TIME), 'terminal')

    def test_timeout_retains_partial_bytes_and_unknown_state(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(watcher, 'powershell_arguments', return_value=['ssh']):
            run = Mock(side_effect=subprocess.TimeoutExpired('ssh', 20, b'partial\xff', b'error\xfe'))
            dest = Path(directory) / 'sample'
            report = watcher.sample({}, TASK, TIME, dest, run=run)
            self.assertEqual(report['task_state'], 'unknown')
            self.assertIsNone(report['transport_exit'])
            self.assertFalse(report['automatic_job_action'])
            self.assertEqual((dest / 'stdout').read_bytes(), b'partial\xff')
            self.assertEqual((dest / 'stderr').read_bytes(), b'error\xfe')
            run.assert_called_once()

    def test_nonzero_and_malformed_observation_cannot_complete_task(self):
        for code, stdout in ((1, json.dumps(self.value()).encode()), (0, b'bad-json'), (0, b'[]')):
            with tempfile.TemporaryDirectory() as directory, patch.object(watcher, 'powershell_arguments', return_value=['ssh']):
                run = Mock(return_value=subprocess.CompletedProcess('ssh', code, stdout, b'diagnostic'))
                result = watcher.sample({}, TASK, TIME, Path(directory) / 'sample', run=run)
                self.assertEqual(result['task_state'], 'unknown')

    def test_owner_continues_same_task_after_failed_observation(self):
        observe = Mock(side_effect=[{'task_state': 'live'}, {'task_state': 'unknown'},
                                   {'task_state': 'live'}, {'task_state': 'terminal', 'observation': {'lastTaskResult': 0}}])
        sleep = Mock()
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(watcher.watch({}, TASK, TIME, Path('/unused'), observe=observe, sleep=sleep), 0)
        self.assertEqual(observe.call_count, 4)
        self.assertEqual(sleep.call_count, 3)
        for call in observe.call_args_list:
            self.assertEqual(call.args[1:3], (TASK, TIME))

    def test_owner_refuses_replacement_and_preserves_failure_exit(self):
        for state, expected in (({'task_state': 'identity_changed'}, 2),
                                ({'task_state': 'terminal', 'observation': {'lastTaskResult': 7}}, 1)):
            observe = Mock(return_value=state)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(watcher.watch({}, TASK, TIME, Path('/unused'), observe=observe), expected)
            observe.assert_called_once()

    def test_query_has_no_job_control_actions(self):
        source = watcher.query(TASK)
        self.assertIn('Get-ScheduledTaskInfo', source)
        for command in ('Start-ScheduledTask', 'Stop-ScheduledTask', 'Register-ScheduledTask', 'Remove-Item'):
            self.assertNotIn(command, source)


if __name__ == '__main__':
    unittest.main()
