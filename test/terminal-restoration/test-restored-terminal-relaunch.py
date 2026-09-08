#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root for license information.
"""Qualify the explicit relaunch scenario without assuming a live closed-window PTY."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


class RelaunchScenarioTests(unittest.TestCase):
    def test_relaunch_assertions_and_failure_propagation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copy2(Path(__file__).with_name('restored-terminal-relaunch-regression.sh'), root)
            (root / 'restored-panel-to-editor-regression.sh').write_text('''
[[ $FAIL != roundtrip ]] || return 1
command() { printf 'command:%s\\n' "$1" >>"$TRACE"; }
wait_for() { printf 'topology:%s\\n' "$1" >>"$TRACE"; [[ $FAIL != topology ]]; }
roundtrip_snapshot() { printf 'snapshot\\n' >>"$TRACE"; }
roundtrip_assert_title() { printf 'title\\n' >>"$TRACE"; [[ $FAIL != title ]]; }
assert_exact_native_clients() { printf 'clients:%s\\n' "$1" >>"$TRACE"; [[ $FAIL != clients ]]; }
''')
            for failure in ('none', 'roundtrip', 'topology', 'title', 'clients'):
                with self.subTest(failure=failure):
                    trace = root / (failure + '.trace')
                    result = subprocess.run(
                        ['bash', '-euo', 'pipefail', str(root / 'restored-terminal-relaunch-regression.sh')],
                        env={**os.environ, 'FAIL': failure, 'TRACE': str(trace), 'artifacts': str(root)},
                        capture_output=True, text=True, timeout=5)
                    self.assertEqual(result.returncode, 0 if failure == 'none' else 1,
                                     result.stdout + result.stderr)
                    steps = trace.read_text().splitlines() if trace.exists() else []
                    if failure == 'roundtrip':
                        self.assertEqual(steps, [])
                    else:
                        self.assertEqual(steps.count('command:Terminal: Relaunch Active Terminal'), 1)
                    if failure == 'none':
                        self.assertEqual(steps, ['command:Terminal: Relaunch Active Terminal',
                            'topology:panel=none editor=[0-9]*', 'snapshot', 'title', 'clients:1'])
                        self.assertIn('PASS:', result.stdout)
                    else:
                        self.assertNotIn('PASS:', result.stdout)


if __name__ == '__main__':
    unittest.main()
