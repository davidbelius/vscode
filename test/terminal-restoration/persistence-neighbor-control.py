#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root for license information.
"""GUI control: a non-persistent neighbor must not suppress new persistent terminals.

Runs inside a fresh native operator supplied by the common matrix runner.
All input uses its recorded native GUI requests; observations are read-only.
Leaves the final window open for visual inspection (including after failure).
"""
import argparse
import json
from pathlib import Path
import time

from harness_runtime import InfrastructureError, write_json
from missing_pty_editor_evidence import snapshot
from operator_terminal_observation import observe
from operator_workbench import alive, send


class Control:
    def __init__(self, root):
        self.root = root
        self.meta = alive(root)
        adapter = json.loads((root / 'adapter.json').read_text())
        self.remote = bool(adapter.get('VSCODE_REMOTE_AUTHORITY'))
        self.enter = 'enter' if adapter.get('VSCODE_EXTERNAL_GUI_INPUT') else 'Return'
        self.records = root / 'operator/persistence-neighbor-control'
        self.records.mkdir()  # Refuse replay against an existing control.
        self.namespace = (Path(self.meta['artifacts']) / 'tmux-session-namespace.txt').read_text().strip()

    def action(self, action, value=''):
        print(f'GUI {action}: {value}', flush=True)
        receipt = send(self.root, action, value)
        if receipt['exit_code']:
            raise InfrastructureError(f'Operator action failed: {receipt["request"]["id"]}')
        return receipt

    def check(self, phase, expected, *, product=False):
        deadline = time.monotonic() + 30
        observations = []
        while True:
            labels = observe(self.root)
            observations.append({'time': time.time(), 'labels': labels})
            if labels == expected or time.monotonic() >= deadline:
                break
            time.sleep(.25)
        capture = self.action('capture')
        write_json(self.records / f'{phase}.json', {'observations': observations,
                   'expected': expected, 'capture': capture, 'matched': labels == expected})
        print(f'{phase}: {labels}', flush=True)
        if labels != expected:
            error = AssertionError if product else InfrastructureError
            raise error(f'{phase}: expected {expected}, observed {labels}')

    def settings(self, enabled):
        self.action('workspace-setting', 'terminal.integrated.enablePersistentSessions=' + str(enabled).lower())
        self.action('capture')
        actual = json.loads((Path(self.meta['workspace']) / '.vscode/settings.json').read_text())
        if actual['terminal.integrated.enablePersistentSessions'] is not enabled:
            raise InfrastructureError('GUI setting did not reach the authoritative workspace file')
        self.action('shortcut', 'escape')

    def session_snapshots(self, phase, before=None):
        deadline, settled, observations = time.monotonic() + 30, 0, []
        while True:
            values = [snapshot(self.namespace + '-' + str(i)) for i in (1, 2)]
            observations.append(values)
            settled = settled + 1 if all(len(item['clients']) == 1 for item in values) else 0
            if settled >= 3 or time.monotonic() >= deadline:
                break
            time.sleep(.25)
        write_json(self.records / f'{phase}-sessions.json', {'observations': observations, 'final': values})
        if settled < 3:
            raise AssertionError(f'{phase}: expected exactly one client for each original session')
        if before and any(now['panes'] != old['panes'] for now, old in zip(values, before)):
            raise AssertionError(f'{phase}: original pane/shell/cwd identity changed')
        return values

    def run(self):
        self.check('empty', [])
        self.settings(False)
        self.action('command', 'Terminal: Create New Terminal')
        self.check('ordinary-shell', [{'kind': 'single', 'label': 'bash - workspace' if self.remote else 'bash'}])
        self.settings(True)
        names = ['bash']
        for number, name in enumerate(('a', 'b'), 1):
            self.action('command', 'Create New Terminal (With Profile)')
            self.action('type', f'Matrix native tmux {number}')
            self.action('shortcut', self.enter)
            self.check(f'created-{name}', [{'kind': 'panel', 'label': label} for label in names + ['tmux']])
            self.action('command', 'Terminal: Focus Terminal')
            self.action('command', 'Terminal: Rename...')
            self.action('type', name)
            self.action('shortcut', self.enter)
            names.append(name)
            self.check(f'renamed-{name}', [{'kind': 'panel', 'label': label} for label in names])
        before = self.session_snapshots('before-reload')
        expected = [{'kind': 'panel', 'label': name} for name in ('a', 'b')]
        self.action('command', 'Developer: Reload Window')
        self.action('wait-ready')
        self.check('after-reload', expected, product=True)
        self.session_snapshots('after-reload', before)
        self.action('close')
        self.action('reopen')
        self.check('after-close-reopen', expected, product=True)
        self.session_snapshots('after-close-reopen', before)
        write_json(self.records / 'result.json', {'status': 'passed', 'scope': 'native persistence-neighbor control',
                                                'acceptance_passed': False})
        print('PASS: native persistent terminal names and sessions survive Reload and normal close with an older non-persistent neighbor', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    args = parser.parse_args()
    control = Control(args.root)
    try:
        control.run()
    except Exception as error:
        write_json(control.records / 'result.json', {'status': 'unresolved_failure',
                   'error': str(error), 'error_type': type(error).__name__, 'acceptance_passed': False})
        raise


if __name__ == '__main__':
    main()
