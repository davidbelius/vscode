#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root for license information.
"""Read-only, allowlisted evidence from PtyService createProcess RPC traces."""
import argparse
import json
from pathlib import Path

from harness_runtime import write_json


def creation(line):
    marker = '[RPC Request] PtyService#createProcess('
    if marker not in line:
        return None
    payload = line.split(marker, 1)[1].rstrip()
    if not payload.endswith(')'):
        raise ValueError('Incomplete createProcess trace (arguments withheld)')
    try:
        args = json.loads('[' + payload[:-1] + ']')
    except ValueError:
        raise ValueError('Invalid createProcess trace JSON (arguments withheld)') from None
    # isReviving and rawReviveBuffer are optional in both release lines.
    if (not 11 <= len(args) <= 13 or not isinstance(args[0], dict)
            or type(args[8]) is not bool or not isinstance(args[9], str)
            or not isinstance(args[10], str)
            or (len(args) > 11 and args[11] is not None and type(args[11]) is not bool)):
        raise ValueError('Unsupported createProcess trace shape (arguments withheld)')
    launch = args[0]
    return {'time': line.split(' [trace]', 1)[0], 'executable': launch.get('executable'),
            'name': launch.get('name'), 'cwd': launch.get('cwd', args[1]),
            'workspace_id': args[9], 'workspace_name': args[10],
            'shouldPersist': args[8], 'isReviving': args[11] if len(args) > 11 else None,
            'isFeatureTerminal': bool(launch.get('isFeatureTerminal'))}


def collect(log_root, workspace):
    records = []
    for path in sorted(log_root.glob('*/ptyhost.log')):
        for number, line in enumerate(path.read_text(errors='replace').splitlines(), 1):
            # Do not inspect or export other users'/workspaces' trace payloads.
            if str(workspace) not in line:
                continue
            record = creation(line)
            if record is not None and record['cwd'] == str(workspace):
                records.append({'log': str(path), 'line': number, **record})
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('log_root', type=Path)
    parser.add_argument('--workspace', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    records = collect(args.log_root, args.workspace)
    write_json(args.output, records)
    if not records:
        raise ValueError('No matching creation traces; absence is not evidence of correct persistence')
    print(json.dumps(records, indent=2))


if __name__ == '__main__':
    main()
