#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root for license information.
"""Read-only operator observations using the shared, qualified GUI label contract."""
import argparse
import json
from pathlib import Path
import re

from harness_runtime import InfrastructureError, command
from operator_workbench import alive


def labels_from_response(response):
    try:
        result = json.loads(response)['result']['result']
        labels = result['value']
    except (ValueError, TypeError, KeyError) as error:
        raise InfrastructureError('Malformed terminal-label observation') from error
    if (result.get('type') != 'object' or not isinstance(labels, list)
            or any(not isinstance(label, dict) or set(label) != {'kind', 'label'}
                   or label['kind'] not in ('panel', 'single', 'editor')
                   or not isinstance(label['label'], str) for label in labels)):
        raise InfrastructureError('Invalid terminal-label observation')
    # Keep visible blank/wrong/duplicate names: exact product assertions must
    # reject them rather than silently filtering or normalizing real labels.
    return labels


def observe(root):
    metadata = alive(root)
    if metadata['window_state'] != 'open':
        raise InfrastructureError('Cannot observe a closed operator window')
    shared = (root / 'harness/gui_menu_observation.mjs').read_text()
    expression = '(()=>{' + re.sub(r'^export ', '', shared, flags=re.M) + '; return visibleTerminalLabels(document);})()'
    response = command(['python3', str(root / 'harness/cdp_driver.py'), '--port',
                        str(metadata['port']), 'eval', expression], timeout=30)
    return labels_from_response(response)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--expected', help='Exact JSON array of kind/label entries')
    args = parser.parse_args()
    labels = observe(args.root)
    print(json.dumps(labels, indent=2))
    if args.expected is not None and labels != json.loads(args.expected):
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
