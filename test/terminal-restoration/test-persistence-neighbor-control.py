#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root for license information.
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from harness_runtime import InfrastructureError

spec = importlib.util.spec_from_file_location('neighbor_control', Path(__file__).with_name('persistence-neighbor-control.py'))
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class NeighborControlTests(unittest.TestCase):
    def test_gui_sequence_and_failure_propagation(self):
        for remote in (False, True):
            for failure in (None, 'renamed-a', 'after-reload', 'after-close-reopen'):
                with self.subTest(remote=remote, failure=failure), tempfile.TemporaryDirectory() as directory:
                    control = module.Control.__new__(module.Control)
                    control.remote = remote
                    control.enter = 'enter' if remote else 'Return'
                    control.records = Path(directory)
                    steps = []
                    control.action = lambda action, value='': steps.append(('action', action, value))
                    control.settings = lambda enabled: steps.append(('setting', enabled))
                    control.session_snapshots = lambda phase, before=None: steps.append(('sessions', phase)) or [{'panes': []}]

                    def check(phase, expected, *, product=False):
                        steps.append(('check', phase, expected))
                        if phase == failure:
                            raise AssertionError(phase)

                    control.check = check
                    if failure:
                        with self.assertRaises(AssertionError):
                            control.run()
                        self.assertFalse((control.records / 'result.json').exists())
                    else:
                        control.run()
                        self.assertEqual([step for step in steps if step[0] == 'setting'], [('setting', False), ('setting', True)])
                        self.assertEqual([step[1] for step in steps if step[0] == 'check'],
                                         ['empty', 'ordinary-shell', 'created-a', 'renamed-a', 'created-b', 'renamed-b', 'after-reload', 'after-close-reopen'])
                        self.assertEqual(steps.count(('action', 'command', 'Developer: Reload Window')), 1)
                        self.assertEqual(steps.count(('action', 'close', '')), 1)
                        self.assertEqual(steps.count(('action', 'reopen', '')), 1)
                        self.assertEqual(steps[-1], ('sessions', 'after-close-reopen'))
                    if failure == 'renamed-a':
                        self.assertNotIn(('action', 'command', 'Developer: Reload Window'), steps)
                    if failure == 'after-reload':
                        self.assertNotIn(('action', 'close', ''), steps)

    def test_bad_label_cannot_pass_after_wait(self):
        with tempfile.TemporaryDirectory() as directory:
            control = module.Control.__new__(module.Control)
            control.root = Path(directory)
            control.records = Path(directory)
            control.action = lambda action: {'request': {'id': 'captured'}}
            with patch.object(module, 'observe', return_value=[{'kind': 'panel', 'label': ''}]), \
                    patch.object(module.time, 'monotonic', side_effect=[0, 31]):
                with self.assertRaises(AssertionError):
                    control.check('after-reload', [{'kind': 'panel', 'label': 'a'}], product=True)

    def test_failed_gui_receipt_never_replayed(self):
        control = module.Control.__new__(module.Control)
        control.root = Path('/not-used')
        with patch.object(module, 'send', return_value={'exit_code': 2, 'request': {'id': 'failed'}}) as invoke:
            with self.assertRaises(InfrastructureError):
                control.action('command', 'Developer: Reload Window')
            self.assertEqual(invoke.call_count, 1)


if __name__ == '__main__':
    unittest.main()
