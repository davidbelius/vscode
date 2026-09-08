#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
"""Read-only causal evidence for GUI missing-PTY editor recovery."""
import argparse
from contextlib import closing
import datetime
import json
from pathlib import Path
import re
import sqlite3
import subprocess

from harness_runtime import process_identity, read_json, write_json


def saved_terminal(editor):
    found = []
    def walk(value):
        if isinstance(value, dict):
            if value.get('id') == 'workbench.editors.terminal':
                found.append(json.loads(value['value']))
            else:
                for child in value.values():
                    walk(child)
        elif isinstance(value, list):
            for child in value:
                walk(child)
    walk(editor)
    if len(found) != 1:
        raise ValueError(f'Expected one saved terminal editor, found {len(found)}')
    return found[0]


def check_before(before, title):
    terminal = before['terminal']
    launch = terminal.get('shellLaunchConfig', {})
    clients = before['clients']
    if (terminal.get('title') != title or terminal.get('titleSource') != 0
            or type(terminal.get('id')) is not int or terminal['id'] <= 0
            or launch.get('name') != title or launch.get('executable') != '/usr/bin/tmux'
            or launch.get('args') != ['new-session', '-A', '-s', before['session']]
            or len(clients) != 1 or clients[0]['pid'] != terminal.get('pid')
            or not clients[0]['start_ticks'] or len(before['panes']) != 1
            or not before['panes'][0]['start_ticks']):
        raise ValueError('Saved editor does not identify the renamed original tmux command and one live shell')


def check_closed(before, closed):
    if (closed['clients'] or closed['old_client_identity'] is not None
            or closed['panes'] != before['panes'] or closed['terminal'] != before['terminal']):
        raise ValueError('Normal close must remove the old client while retaining the original shell and saved editor')


def check_reopened(before, after, logs):
    clients = after['clients']
    if (len(clients) != 1 or clients[0]['pid'] == before['clients'][0]['pid']
            or not clients[0]['start_ticks'] or after['old_client_identity'] is not None
            or after['panes'] != before['panes']):
        raise ValueError('Recovery did not create exactly one replacement client on the original pane/shell/cwd')
    matches = []
    prefix = r'^(?:\d{4}-\d{2}-\d{2} \S+ )?\[(?:warning|warn)\] (?:\[[^\]]+\] )?Attach to process failed for terminal (.+)$'
    for path, lines in logs.items():
        if not path.endswith('terminal.log'):
            continue
        for line in lines:
            match = re.match(prefix, line)
            if not match:
                continue
            try:
                details = json.loads(match[1])
            except ValueError:
                continue
            if isinstance(details, list) and any(isinstance(detail, dict)
                    and detail.get('id') == before['terminal']['id']
                    and detail.get('pid') == before['terminal']['pid'] for detail in details):
                matches.append({'path': path, 'line': line})
    if not matches:
        raise ValueError('No actual failed-attachment warning for the saved editor; ordinary revival is not fallback coverage')
    return matches


def snapshot(session, database=None, before=None):
    def tmux(*args):
        return subprocess.check_output(['tmux', *args], text=True, timeout=10)
    clients = [int(pid) for pid in tmux('list-clients', '-t', session, '-F', '#{client_pid}').split()]
    panes = []
    for line in tmux('list-panes', '-t', session, '-F', '#{pane_id}\t#{pane_pid}\t#{pane_current_path}').splitlines():
        pane, pid, cwd = line.split('\t', 2)
        panes.append({'id': pane, 'pid': int(pid), 'start_ticks': process_identity(int(pid)), 'cwd': cwd})
    result = {'time': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'session': session,
              'clients': [{'pid': pid, 'start_ticks': process_identity(pid)} for pid in clients],
              'panes': panes, 'pane_text': tmux('capture-pane', '-p', '-t', session)}
    if database:
        with closing(sqlite3.connect(Path(database).resolve().as_uri() + '?mode=ro', uri=True, timeout=5)) as db:
            row = db.execute("SELECT value FROM ItemTable WHERE key='memento/workbench.parts.editor'").fetchone()
            result['terminal'] = saved_terminal(json.loads(row[0]) if row else None)
    if before:
        result['old_client_identity'] = process_identity(before['clients'][0]['pid'])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase', choices=('before', 'closed', 'reopened'))
    parser.add_argument('--session', required=True)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--database', type=Path)
    parser.add_argument('--before', type=Path)
    parser.add_argument('--logs', type=Path)
    parser.add_argument('--title', default='missing-pty-title-marker')
    args = parser.parse_args()
    if (args.phase in ('before', 'closed') and not args.database
            or args.phase != 'before' and not args.before
            or args.phase == 'reopened' and not args.logs):
        parser.error('Phase requires database, before snapshot, or logs')
    before = read_json(args.before) if args.before else None
    result = snapshot(args.session, args.database, before)
    write_json(args.output, result)  # Retain observations even when the invariant fails.
    if args.phase == 'before':
        check_before(result, args.title)
    elif args.phase == 'closed':
        check_closed(before, result)
    else:
        result['failed_attachment'] = check_reopened(before, result, read_json(args.logs))
        write_json(args.output, result)
    print(f'PASS: missing-PTY {args.phase} causal evidence')


if __name__ == '__main__':
    main()
