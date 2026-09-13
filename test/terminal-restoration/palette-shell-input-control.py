#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root.
"""Native GUI control: palette opening must not leave Readline in Meta state.

Run once in a fresh native operator. OS input only; DOM geometry is read-only.
Leaves the window open for original-image review and prescribed cleanup.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import time

OBSERVATION = r"""(() => {
    const shown = e => e && e.getBoundingClientRect().width > 0 && e.getBoundingClientRect().height > 0;
    const input = document.activeElement;
    return {
        activeTag: input?.tagName, activeClass: input?.className,
        activeValue: input?.value,
        quickMessage: document.querySelector('#quickInput_message')?.textContent,
        terminals: [...document.querySelectorAll('.xterm')].filter(shown).map(e => {
            const t = e.querySelector('.xterm-helper-textarea');
            return { label: t?.getAttribute('aria-label'), focused: t === input,
                left: parseFloat(t?.style.left), top: parseFloat(t?.style.top),
                cell: parseFloat(t?.style.width), screen: e.getBoundingClientRect().toJSON() };
        })
    };
})()"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    sys.path.insert(0, str(root / 'harness'))
    from harness_runtime import command, write_json, InfrastructureError
    from operator_workbench import alive, send
    meta = alive(root)
    preflight = json.loads((root / 'preflight.json').read_text())
    if preflight.get('terminal_sessions_required') or preflight.get('extension') is not None:
        raise InfrastructureError('Require a native operator without Terminal Sessions')
    records = root / 'operator/palette-shell-input-control'
    records.mkdir()  # Never replay or overwrite an earlier attempt.
    write_json(records / 'input.json', {
        'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'candidate': json.loads((root / 'candidate.json').read_text()),
        'scope': 'harness GUI control, not product acceptance'})

    def action(kind, value=''):
        print(f'GUI {kind}: {value}', flush=True)
        receipt = send(root, kind, value)
        if receipt['exit_code']:
            raise InfrastructureError(f'GUI request failed: {receipt}')
        return receipt

    def observe():
        raw = command(['python3', str(root / 'harness/cdp_driver.py'),
                       '--port', str(meta['port']), 'eval', OBSERVATION], timeout=15)
        value = json.loads(raw)['result']['result'].get('value')
        if not isinstance(value, dict):
            raise InfrastructureError('Malformed read-only GUI observation')
        return value

    def wait(label, predicate, seconds=15):
        deadline, samples = time.monotonic() + seconds, []
        while True:
            sample = observe()
            samples.append(sample)
            if predicate(sample):
                write_json(records / f'{label}.json', samples)
                return sample
            if time.monotonic() >= deadline:
                write_json(records / f'{label}.json', samples)
                action('capture')
                raise InfrastructureError(f'GUI prerequisite failed: {label}')
            time.sleep(.2)

    try:
        if observe()['terminals']:
            raise InfrastructureError('Require an empty fresh operator')
        action('command', 'View: Toggle Terminal')
        wait('created', lambda s: len(s['terminals']) == 1
             and s['terminals'][0]['focused'] and (s['terminals'][0]['left'] or 0) > 0)
        action('capture')
        action('command', 'Terminal: Rename...')
        wait('rename-input', lambda s: s['activeTag'] == 'INPUT'
             and 'Enter terminal name' in (s['quickMessage'] or ''))
        action('type', 'palette-input')
        wait('rename-value', lambda s: s['activeTag'] == 'INPUT' and s['activeValue'] == 'palette-input')
        action('shortcut', 'enter')
        before = wait('renamed-focused', lambda s: len(s['terminals']) == 1
                      and s['terminals'][0]['focused']
                      and 'palette-input' in (s['terminals'][0]['label'] or ''))['terminals'][0]
        action('capture')
        if not isinstance(before['cell'], (float, int)) or before['cell'] <= 0:
            raise InfrastructureError('Invalid cursor geometry')
        action('type', 't')
        samples, deadline = [], time.monotonic() + 3
        while True:
            samples.append(observe())
            if time.monotonic() >= deadline:
                break
            time.sleep(.2)
        capture = action('capture')
        terms = samples[-1]['terminals']
        after = terms[0] if len(terms) == 1 else None
        matched = bool(after and after['focused'] and after['label'] == before['label']
                       and after['cell'] == before['cell'] and after['top'] == before['top']
                       and abs(after['left'] - before['left'] - before['cell']) < .01)
        write_json(records / 'final.json', {
            'before': before, 'observations': samples, 'capture': capture, 'matched': matched,
            'expected': 'one literal t at the original prompt, one-cell cursor advance'})
        if not matched:
            raise AssertionError('First literal t after palette rename did not advance the shell cursor by one cell')
        write_json(records / 'result.json', {'status': 'passed', 'acceptance_passed': False})
        print('PASS: palette rename preserved the next literal shell character', flush=True)
    except Exception as error:
        write_json(records / 'result.json', {'status': 'failed', 'error': str(error),
                   'type': type(error).__name__, 'acceptance_passed': False})
        raise


if __name__ == '__main__':
    main()
