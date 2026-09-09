#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root for license information.
"""Native GUI regression: revealing a terminal list must not move an idle cursor.

Run in a fresh native operator created by run-restoration-matrix.py. Uses its
frozen input/observation helpers; no extension, tmux, shell text or storage edits.
Leaves the window open after PASS or RED for original-image inspection.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys
import time


OBSERVATION = r"""(() => {
    const rect = e => e.getBoundingClientRect().toJSON();
    const visible = e => !!e.offsetParent && rect(e).width > 0 && rect(e).height > 0;
    return {
        time: new Date().toISOString(), dpr: devicePixelRatio,
        tabs: [...document.querySelectorAll('.terminal-tabs-entry')].filter(visible).map(e => ({
            label: e.querySelector('.label-name')?.textContent.trim(),
            active: e.classList.contains('is-active'), rect: rect(e)
        })),
        plus: [...document.querySelectorAll('.part.panel .action-label.codicon-plus')]
            .filter(visible).map(e => ({ label: e.getAttribute('aria-label'), rect: rect(e) })),
        terminals: [...document.querySelectorAll('.xterm')].map(e => {
            const input = e.querySelector('.xterm-helper-textarea');
            const screen = e.querySelector('.xterm-screen');
            return { visible: visible(e), label: input?.getAttribute('aria-label'),
                left: Number.parseFloat(input?.style.left), top: Number.parseFloat(input?.style.top),
                cell: Number.parseFloat(input?.style.width), input: input?.value,
                screen: screen ? rect(screen) : null };
        })
    };
})()"""


def cursor_column(terminal):
    left, cell = terminal['left'], terminal['cell']
    if (not isinstance(left, (int, float)) or not isinstance(cell, (int, float))
            or not math.isfinite(left) or not math.isfinite(cell) or cell <= 0):
        raise ValueError('Terminal cursor geometry is not measurable')
    return left / cell


def same_idle_cursor(before, after):
    # A wrapped/changed prompt is not this invariant. Record it for diagnosis,
    # never turn a different scenario into a pass by normalizing its geometry.
    return (before['label'] == after['label'] and before['input'] == after['input'] == ''
            and before['top'] == after['top']
            and abs(cursor_column(before) - cursor_column(after)) < 0.01)


class Regression:
    def __init__(self, root):
        from harness_runtime import InfrastructureError, command, write_json
        from operator_workbench import alive, send
        self.root, self.command, self.write_json, self.send = root, command, write_json, send
        self.InfrastructureError = InfrastructureError
        self.meta = alive(root)
        preflight = json.loads((root / 'preflight.json').read_text())
        if preflight.get('terminal_sessions_required') or preflight.get('extension') is not None:
            raise InfrastructureError('Require a native operator without Terminal Sessions setup')
        self.windows = bool(json.loads((root / 'adapter.json').read_text()).get('VSCODE_EXTERNAL_GUI_INPUT'))
        self.records = root / 'operator/cursor-tab-list-regression'
        self.records.mkdir()  # Refuse accidental replay or overwritten evidence.
        write_json(self.records / 'test-input.json', {
            'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'candidate': json.loads((root / 'candidate.json').read_text()),
            'native_gui_only': True, 'acceptance_passed': False})

    def observe(self):
        response = self.command(['python3', str(self.root / 'harness/cdp_driver.py'),
                                 '--port', str(self.meta['port']), 'eval', OBSERVATION], timeout=30)
        result = json.loads(response)['result']['result']
        if result.get('type') != 'object' or not isinstance(result.get('value'), dict):
            raise self.InfrastructureError('Malformed terminal geometry observation')
        return result['value']

    def action(self, action, value=''):
        print(f'GUI {action}: {value}', flush=True)
        receipt = self.send(self.root, action, value)
        if receipt['exit_code']:
            raise self.InfrastructureError(f'GUI action failed: {receipt["request"]["id"]}')
        return receipt

    def wait(self, phase, predicate):
        deadline, samples = time.monotonic() + 30, []
        while True:
            sample = self.observe()
            samples.append(sample)
            if predicate(sample):
                self.write_json(self.records / f'{phase}.json', samples)
                return sample
            if time.monotonic() >= deadline:
                self.write_json(self.records / f'{phase}.json', samples)
                self.action('capture')
                raise AssertionError(f'{phase}: expected GUI state did not appear')
            time.sleep(.25)

    def click(self, rectangle):
        self.action('click', f"{rectangle['x'] + rectangle['width'] / 2},{rectangle['y'] + rectangle['height'] / 2}")

    def run(self):
        if self.observe()['terminals']:
            raise self.InfrastructureError('Require a fresh operator with no existing terminals')
        self.action('command', 'View: Toggle Terminal')
        initial = self.wait('initial', lambda s: len(s['terminals']) == 1
                            and s['terminals'][0]['visible'] and s['terminals'][0]['left'] is not None
                            and s['terminals'][0]['left'] > 0)
        before = initial['terminals'][0]
        self.action('capture')
        if len(initial['plus']) != 1:
            raise self.InfrastructureError('Expected one visible native New Terminal button')
        self.click(initial['plus'][0]['rect'])
        created = self.wait('created', lambda s: len(s['tabs']) == 2 and len(s['terminals']) == 2
                            and s['terminals'][1]['visible'] and s['terminals'][1]['left'] is not None
                            and s['terminals'][1]['left'] > 0)
        self.action('capture')
        self.click(created['tabs'][0]['rect'])
        self.wait('selected-original', lambda s: len(s['tabs']) == 2 and s['tabs'][0]['active']
                  and s['terminals'][0]['visible'])
        # No corrective terminal click, key, redraw or resize. Observe whether
        # ordinary re-selection itself restores the original prompt position.
        samples, deadline = [], time.monotonic() + 5
        while True:
            samples.append(self.observe())
            if time.monotonic() >= deadline:
                break
            time.sleep(.25)
        capture = self.action('capture-os' if self.windows else 'capture')
        after = samples[-1]['terminals'][0]
        fits = after['screen']['width'] > (cursor_column(before) + 2) * after['cell']
        same_scale = initial['dpr'] == samples[-1]['dpr'] and before['cell'] == after['cell']
        matched = fits and same_scale and same_idle_cursor(before, after)
        self.write_json(self.records / 'final.json', {
            'before': before, 'observations': samples, 'capture': capture,
            'before_column': cursor_column(before), 'after_column': cursor_column(after),
            'prompt_fits': fits, 'same_display_scale': same_scale, 'matched': matched})
        if not matched:
            raise AssertionError(f'Idle original terminal cursor moved from column {cursor_column(before)} '
                                 f'to {cursor_column(after)} after native + and re-selection '
                                 f'(prompt_fits={fits}, same_scale={same_scale})')
        print('PASS: native terminal-list creation preserved the original idle cursor column', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    args = parser.parse_args()
    # Imports come from the exact already-qualified/frozen operator snapshot.
    sys.path.insert(0, str(args.root / 'harness'))
    regression = Regression(args.root)
    try:
        regression.run()
    except Exception as error:
        regression.write_json(regression.records / 'result.json', {
            'status': 'unresolved_failure', 'error': str(error), 'type': type(error).__name__,
            'acceptance_passed': False})
        raise
    regression.write_json(regression.records / 'result.json', {
        'status': 'passed', 'scope': 'native cursor/list GUI regression', 'acceptance_passed': False})


if __name__ == '__main__':
    main()
