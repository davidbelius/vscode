#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root for license information.
"""Bounded, recorded manual requests to an isolated harness GUI (no shell eval)."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import re
import sys
import time
import uuid

from harness_runtime import InfrastructureError, process_identity, read_json, write_json

ACTIONS = ('command', 'shortcut', 'type', 'click', 'drag', 'workspace-setting', 'wait-ready',
           'close', 'crash', 'reopen', 'capture', 'capture-os', 'finish')


def normalize_shortcut(value):
    """Reject malformed chords before any GUI request is queued or focused."""
    if not isinstance(value, str):
        raise InfrastructureError('Unsupported shortcut; expected a string')
    modifiers = {'ctrl', 'shift', 'alt', 'meta'}
    keys = {'enter', 'escape', 'tab', 'backspace', 'space', 'pageup', 'pagedown',
            'end', 'home', 'left', 'up', 'right', 'down', 'insert', 'delete'}
    keys.update('abcdefghijklmnopqrstuvwxyz0123456789')
    keys.update(f'f{i}' for i in range(1, 25))
    parts = [{'esc': 'escape'}.get(part.lower(), part.lower()) for part in value.split('+')]
    if (not parts or parts[-1] not in keys or any(part not in modifiers for part in parts[:-1])
            or len(set(parts[:-1])) != len(parts[:-1])):
        raise InfrastructureError('Unsupported shortcut; use modifiers plus a named key (for example escape or ctrl+s)')
    return '+'.join(parts)


def validate(request, metadata):
    if (not isinstance(request, dict) or set(request) != {'id', 'action', 'value'}
            or not isinstance(request['id'], str) or not re.fullmatch(r'[a-f0-9]{32}', request['id'])):
        raise InfrastructureError('Malformed operator request')
    action, value = request['action'], request['value']
    if action not in ACTIONS or not isinstance(value, str) or '\0' in value or len(value) > 65536:
        raise InfrastructureError('Invalid operator action or value')
    if action in ('command', 'shortcut', 'type', 'click', 'drag') and not value:
        raise InfrastructureError('This input action requires a value')
    if action == 'shortcut' and normalize_shortcut(value) != value:
        raise InfrastructureError('Queued shortcut must use canonical key names')
    if action in ('close', 'crash', 'wait-ready', 'capture', 'capture-os', 'finish') and value:
        raise InfrastructureError('This action takes no value')
    if action in ('click', 'drag'):
        count = 2 if action == 'click' else 4
        if not re.fullmatch(r'\d+(?:\.\d+)?(?:,\d+(?:\.\d+)?){' + str(count - 1) + '}', value):
            raise InfrastructureError('Mouse input requires finite non-negative comma-separated coordinates')
    if action == 'workspace-setting' and not re.fullmatch(r'[A-Za-z][A-Za-z0-9_.]*=(?:true|false)', value):
        raise InfrastructureError('Workspace setting requires a boolean setting.id=true|false')
    if action == 'reopen' and value:
        target = Path(value).resolve()
        if not target.is_relative_to(Path(metadata['base']).resolve()) or not target.exists():
            raise InfrastructureError('Reopen target must exist inside this isolated case directory')
    state = metadata.get('window_state', 'open')
    if action == 'reopen' and state != 'closed':
        raise InfrastructureError('Close the current test window before reopening')
    if state == 'closed' and action not in ('reopen', 'finish'):
        raise InfrastructureError('No operator window is open')


def alive(root):
    journal = read_json(root / 'status.json')
    meta = read_json(root / 'operator' / 'state.json')
    if (journal.get('stage') != 'operator' or journal.get('status') != 'running'
            or process_identity(journal['controller_pid']) != journal.get('controller_start_ticks')
            or not meta.get('start_ticks') or process_identity(meta['pid']) != meta['start_ticks']):
        raise InfrastructureError('The recorded operator/controller process is no longer live')
    return meta


def send(root, action, value='', timeout=180):
    directory = root / 'operator'
    meta = alive(root)
    if action == 'shortcut':
        value = normalize_shortcut(value)
    request = {'id': uuid.uuid4().hex, 'action': action, 'value': value}
    validate(request, meta)
    with (directory / 'input.lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise InfrastructureError('Another operator request is awaiting completion') from error
        if any((directory / name).exists() for name in ('pending.json', 'processing.json')):
            raise InfrastructureError('A prior request is still pending; inspect it instead of repeating input')
        # The lock serializes clients; atomic publication prevents partial reads.
        alive(root)
        write_json(directory / 'pending.json', request)
        receipt = directory / 'receipts' / f"{request['id']}.json"
        deadline = time.monotonic() + timeout
        while True:
            if receipt.exists() and not (directory / 'processing.json').exists():
                result = read_json(receipt)
                if result.get('request') != request:
                    raise InfrastructureError('Operator receipt does not match the submitted request')
                return result
            if time.monotonic() >= deadline:
                raise InfrastructureError(f"Request {request['id']} timed out; it may still execute. Do not repeat it.")
            alive(root)
            time.sleep(.2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', choices=('ready', 'take', 'fields', 'complete', 'send'))
    parser.add_argument('root', type=Path)
    parser.add_argument('values', nargs='*')
    args = parser.parse_args()
    directory = args.root / 'operator'
    if args.operation == 'ready':
        pid, port, workspace, base, artifacts = args.values
        directory.mkdir()
        (directory / 'receipts').mkdir()
        write_json(directory / 'state.json', {'pid': int(pid), 'start_ticks': process_identity(int(pid)),
            'port': int(port), 'workspace': workspace, 'base': base, 'artifacts': artifacts,
            'window_state': 'open', 'acceptance_passed': False})
    elif args.operation == 'take':
        validate(read_json(directory / 'pending.json'), read_json(directory / 'state.json'))
        os.rename(directory / 'pending.json', directory / 'processing.json')
    elif args.operation == 'fields':
        request = read_json(directory / 'processing.json')
        validate(request, read_json(directory / 'state.json'))
        for name in ('id', 'action', 'value'):
            sys.stdout.buffer.write(request[name].encode() + b'\0')
    elif args.operation == 'complete':
        status, window_state, workspace = args.values
        request = read_json(directory / 'processing.json')
        meta = read_json(directory / 'state.json')
        meta.update(window_state=window_state, workspace=workspace)
        write_json(directory / 'state.json', meta)
        receipt = {'request': request, 'exit_code': int(status), 'window_state': window_state,
                   'workspace': workspace, 'time': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                   'acceptance_passed': False}
        write_json(directory / 'receipts' / f"{request['id']}.json", receipt)
        (directory / 'processing.json').unlink()
    else:
        action, *values = args.values
        result = send(args.root, action, values[0] if values else '')
        print(json.dumps(result, indent=2))
        return 0 if result['exit_code'] == 0 else 2
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (InfrastructureError, OSError, ValueError) as error:
        print(str(error), file=sys.stderr)
        sys.exit(2)
