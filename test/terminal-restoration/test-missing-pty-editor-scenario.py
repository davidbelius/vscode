#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
"""The GUI fallback test must gate restart and success on causal evidence."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


class ScenarioTests(unittest.TestCase):
    def test_sequence_and_failure_propagation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copy2(Path(__file__).with_name('missing-pty-editor-fallback-regression.sh'), root)
            (root / 'missing-pty-editor-observation.sh').write_text(r'''
missing_pty_capture() { printf 'capture:%s\n' "$1" >>"$TRACE"; [[ $FAIL != "$1" ]]; }
missing_pty_assert_visible() { printf 'visible\n' >>"$TRACE"; [[ $FAIL != visible ]]; }
create_terminal() { printf 'create\n' >>"$TRACE"; }
command() { printf 'command:%s\n' "$1" >>"$TRACE"; }
wait_for() { printf 'topology:%s\n' "$1" >>"$TRACE"; }
rename_active_terminal() { printf 'rename:%s\n' "$1" >>"$TRACE"; }
close_test_window_gracefully() { printf 'close\n' >>"$TRACE"; }
launch() { printf 'reopen\n' >>"$TRACE"; }
gui_shortcut() { printf 'key:%s\n' "$1" >>"$TRACE"; }
assert_exact_native_clients() { printf 'clients:%s\n' "$1" >>"$TRACE"; [[ $FAIL != clients ]]; }
''')
            (root / 'gui-settings.sh').write_text(r'''
set_workspace_boolean_setting() { printf 'setting:%s:%s\n' "$1" "$2" >>"$TRACE"; [[ $FAIL != setting ]]; }
''')
            for failure in ('none', 'setting', 'before', 'closed', 'visible', 'reopened', 'clients'):
                with self.subTest(failure=failure):
                    trace = root / (failure + '.trace')
                    result = subprocess.run(['bash', '-euo', 'pipefail', str(root / 'missing-pty-editor-fallback-regression.sh')],
                        env={**os.environ, 'TRACE': str(trace), 'FAIL': failure, 'artifacts': str(root)},
                        capture_output=True, text=True, timeout=5)
                    self.assertEqual(result.returncode, 0 if failure == 'none' else 1, result.stdout + result.stderr)
                    steps = trace.read_text().splitlines()
                    if failure in ('setting', 'before'):
                        self.assertNotIn('close', steps)
                    if failure in ('setting', 'before', 'closed'):
                        self.assertNotIn('reopen', steps)
                    if failure == 'none':
                        self.assertEqual(steps, ['create', 'topology:panel=[0-9]* editor=none',
                            'rename:missing-pty-title-marker', 'command:Terminal: Move Terminal into Editor Area',
                            'topology:panel=none editor=[0-9]*',
                            'setting:terminal.integrated.enablePersistentSessions:false', 'key:escape',
                            'capture:before', 'close', 'capture:closed', 'reopen', 'visible',
                            'capture:reopened', 'clients:1'])
                        self.assertIn('PASS:', result.stdout)
                    else:
                        self.assertNotIn('PASS:', result.stdout)


if __name__ == '__main__':
    unittest.main()
