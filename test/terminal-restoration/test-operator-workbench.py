#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root for license information.
"""Manual GUI transport tests with fake OS-input helpers; no product acceptance."""
import importlib.util
import ast
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from harness_runtime import InfrastructureError, Journal, process_identity, read_json, write_json
import operator_workbench as operator


class OperatorTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.base = self.root / 'case'
        self.workspace = self.base / 'workspace'
        self.workspace.mkdir(parents=True)
        self.artifacts = self.base / 'artifacts'
        self.artifacts.mkdir()
        self.meta = {'base': str(self.base), 'window_state': 'open'}

    def tearDown(self):
        self.temporary.cleanup()

    def request(self, action, value=''):
        return {'id': 'a' * 32, 'action': action, 'value': value}

    def test_rejects_unknown_commands_and_malformed_input(self):
        for request in (None, {}, {'id': 7, 'action': 'type', 'value': 'x'}, self.request('eval', 'anything'),
                        self.request('type', '\0'), self.request('close', 'extra'), self.request('command'),
                        self.request('click', 'nan,0'), self.request('drag', '1,2,3')):
            with self.subTest(request=request), self.assertRaises(InfrastructureError):
                operator.validate(request, self.meta)

    def test_reopen_requires_closed_window_and_confined_existing_target(self):
        with self.assertRaises(InfrastructureError): operator.validate(self.request('reopen'), self.meta)
        self.meta['window_state'] = 'closed'
        for target in (str(self.root), str(self.base / 'missing')):
            with self.assertRaises(InfrastructureError): operator.validate(self.request('reopen', target), self.meta)
        operator.validate(self.request('reopen', str(self.workspace)), self.meta)
        with self.assertRaises(InfrastructureError): operator.validate(self.request('click', '1,2'), self.meta)
        operator.validate(self.request('finish'), self.meta)

    def test_workspace_boolean_setting_is_data_not_code(self):
        operator.validate(self.request('workspace-setting', 'terminal.integrated.enablePersistentSessions=false'), self.meta)
        for value in ('', 'terminal.integrated.enablePersistentSessions', 'a=null', 'a=true; exit', 'a="false"'):
            with self.subTest(value=value), self.assertRaises(InfrastructureError):
                operator.validate(self.request('workspace-setting', value), self.meta)
        self.meta['window_state'] = 'closed'
        with self.assertRaises(InfrastructureError):
            operator.validate(self.request('workspace-setting', 'a=true'), self.meta)

    def prepare_live_metadata(self):
        directory = self.root / 'operator'
        directory.mkdir()
        (directory / 'receipts').mkdir()
        write_json(directory / 'state.json', {**self.meta, 'pid': os.getpid(), 'start_ticks': process_identity(os.getpid())})
        Journal(self.root).record('operator', 'running')
        return directory

    def test_refuses_stale_process_identity(self):
        directory = self.prepare_live_metadata()
        meta = read_json(directory / 'state.json')
        meta['start_ticks'] = 'reused-pid'
        write_json(directory / 'state.json', meta)
        with self.assertRaises(InfrastructureError): operator.send(self.root, 'finish', timeout=.01)
        self.assertFalse((directory / 'pending.json').exists())

    def test_shortcut_input_is_validated_before_queueing(self):
        directory = self.prepare_live_metadata()
        for value in ('ctrl+not-a-key', 'ctrl++a', 'escape;exit', 'ctrl+shift'):
            with self.subTest(value=value), self.assertRaisesRegex(InfrastructureError, 'shortcut'):
                operator.send(self.root, 'shortcut', value, timeout=.01)
            self.assertFalse((directory / 'pending.json').exists())

    def test_escape_alias_is_canonical_before_native_dispatch(self):
        child = self.start_fake()
        receipt = operator.send(self.root, 'shortcut', 'esc', timeout=5)
        operator.send(self.root, 'finish', timeout=5)
        child.communicate(timeout=5)
        self.assertEqual(receipt['request']['value'], 'escape')
        self.assertEqual((self.artifacts / 'input.txt').read_text(), 'shortcut:escape\n')

    def test_canonical_named_keys_have_both_backend_mappings(self):
        scripts = Path(__file__).resolve().parent
        def dictionaries(filename, variable):
            tree = ast.parse((scripts / filename).read_text())
            return [ast.literal_eval(n.value) for n in ast.walk(tree) if isinstance(n, ast.Assign)
                    and isinstance(n.value, ast.Dict)
                    and any(isinstance(t, ast.Name) and t.id == variable for t in n.targets)]
        x11 = next(d for d in dictionaries('x11_keys.py', 'aliases') if 'ctrl' in d)
        windows = dictionaries('windows-vm-gui-input.py', 'VK')[0]
        for key in windows:
            if key in ('ctrl', 'shift', 'alt', 'meta'):
                continue
            self.assertEqual(operator.normalize_shortcut(key), key)
            self.assertIn(key, x11)
        self.assertEqual({key: x11[key] for key in ('escape', 'backspace', 'left', 'end')},
                         {'escape': 'Escape', 'backspace': 'BackSpace', 'left': 'Left', 'end': 'End'})

    def test_timeout_preserves_request_and_prevents_duplicate_dispatch(self):
        directory = self.prepare_live_metadata()
        with self.assertRaisesRegex(InfrastructureError, 'may still execute'):
            operator.send(self.root, 'type', 'once', timeout=.01)
        first = read_json(directory / 'pending.json')
        with self.assertRaisesRegex(InfrastructureError, 'prior request'):
            operator.send(self.root, 'type', 'twice', timeout=.01)
        self.assertEqual(read_json(directory / 'pending.json'), first)

    def start_fake(self, fail=False):
        scripts = Path(__file__).resolve().parent
        source = '''set -euo pipefail
root=$1; workspace=$2; base=$3; artifacts=$4; port=19527
export VSCODE_OPERATOR_ROOT=$root
record() { printf '%s\n' "$1" >>"$artifacts/input.txt"; }
command() { record "command:$1"; }
gui_type() { record "type:$1"; }
gui_shortcut() { record "shortcut:$1"; }
gui_click() { record "click:$1"; }
gui_drag() { record "drag:$1"; }
wait_for_workbench() { record ready; }
close_test_window_gracefully() { record gui-close; }
kill_build() { record diagnostic-crash; }
launch() { record "launch:$workspace"; }
source "$5/operator-workbench.sh"
if [[ $6 == fail ]]; then gui_type() { return 7; }; fi
operator_workbench
'''
        child = subprocess.Popen(['bash', '-c', source, 'fake', str(self.root), str(self.workspace),
                                  str(self.base), str(self.artifacts), str(scripts), 'fail' if fail else 'ok'],
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.addCleanup(lambda: child.kill() if child.poll() is None else None)
        Journal(self.root).record('operator', 'running', child_pid=child.pid)
        deadline = time.monotonic() + 5
        while not (self.root / 'operator/state.json').exists():
            if child.poll() is not None or time.monotonic() > deadline:
                self.fail('Fake operator did not start: ' + str(child.communicate(timeout=1)))
            time.sleep(.02)
        return child

    def test_native_input_is_literal_and_close_reopen_remains_explicit(self):
        child = self.start_fake()
        literal = '$(touch /SHOULD_NOT_EXIST)\n`nothing`\n'
        receipts = [operator.send(self.root, 'type', literal, timeout=5),
                    operator.send(self.root, 'command', 'Developer: Reload Window', timeout=5),
                    operator.send(self.root, 'wait-ready', timeout=5),
                    operator.send(self.root, 'close', timeout=5),
                    operator.send(self.root, 'reopen', str(self.workspace), timeout=5),
                    operator.send(self.root, 'finish', timeout=5)]
        out, err = child.communicate(timeout=5)
        self.assertEqual(child.returncode, 0, out + err)
        self.assertEqual((self.artifacts / 'input.txt').read_text(),
                         f'type:{literal}\ncommand:Developer: Reload Window\nready\ngui-close\nlaunch:{self.workspace}\n')
        self.assertTrue(all(r['exit_code'] == 0 and not r['acceptance_passed'] for r in receipts))
        self.assertEqual(len(list((self.root / 'operator/receipts').glob('*.json'))), 6)

    def test_failed_input_preserves_receipt_and_stops_attempt(self):
        child = self.start_fake(fail=True)
        result = operator.send(self.root, 'type', 'x', timeout=5)
        child.communicate(timeout=5)
        self.assertEqual((result['exit_code'], child.returncode, result['acceptance_passed']), (7, 2, False))

    def test_runner_manual_mode_never_grants_full_acceptance(self):
        scripts = Path(__file__).resolve().parent
        spec = importlib.util.spec_from_file_location('runner', scripts / 'run-restoration-matrix.py')
        runner = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(runner)
        vsix = self.root / 'fixture.vsix'; vsix.write_bytes(b'fixture')
        config = {'release': 'insider', 'lanes': {'local': {}}, 'extension_vsix': str(vsix)}
        run_root = self.root / 'manual'
        with patch.object(sys, 'argv', ['runner', 'manifest', '--lane', 'local', '--mode', 'operator',
                                       '--operator-kind', 'terminal-sessions', '--run-root', str(run_root)]), \
                patch.object(runner, 'load_config', return_value=config), \
                patch.object(runner, 'acquire_lock', return_value=(self.root / 'lock').open('w')), \
                patch.object(runner, 'preflight', return_value={}), \
                patch.object(runner, 'snapshot', return_value={}), \
                patch.object(runner, 'verify_snapshot'), \
                patch.object(runner, 'environment', return_value={}), \
                patch.object(runner, 'run_stage', return_value=0) as stage:
            self.assertEqual(runner.main(), 0)
        self.assertEqual([c.args[0] for c in stage.call_args_list], ['smoke', 'operator'])
        self.assertIn('terminal-sessions-bidirectional-restart.sh', stage.call_args.args[1][1])
        self.assertEqual(stage.call_args.args[2]['VSCODE_TS_TEST_MODE'], 'operator')
        self.assertNotIn('VSCODE_NATIVE_HANDOFF_BASE', stage.call_args.args[2])
        self.assertFalse(read_json(run_root / 'status.json')['acceptance_passed'])


if __name__ == '__main__':
    unittest.main()
