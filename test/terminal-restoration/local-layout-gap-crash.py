#!/usr/bin/env python3
"""Diagnostic-only interruption at an observed SQLite layout-consumption gap.

The surrounding harness creates and reloads the terminal through the GUI.
This helper neither changes storage nor invokes VS Code internals. It holds
a pidfd for the exact test desktop before waiting, so PID reuse cannot redirect
the deliberately injected crash to another process. Not a GUI acceptance test.
"""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import signal
import sqlite3
import time


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--executable', required=True)
    parser.add_argument('--profile', required=True)
    parser.add_argument('--database', required=True)
    parser.add_argument('--ready-file', required=True)
    parser.add_argument('--timeout', type=float, default=30)
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location(
        'desktop_observer', Path(__file__).with_name('desktop-process-observer.py'))
    observer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(observer)
    token = observer.capture(args.executable, args.profile)
    process_fd = os.pidfd_open(token['pid'])
    try:
        captured = observer.capture(args.executable, args.profile)
        if (captured['pid'], captured['created']) != (token['pid'], token['created']):
            raise RuntimeError('Scoped desktop changed before pidfd validation')
        uri = Path(args.database).resolve().as_uri() + '?mode=ro'
        with sqlite3.connect(uri, uri=True, timeout=.1) as database:
            def has_layout():
                return database.execute(
                    "select count(*) from ItemTable where key='terminal.integrated.layoutInfo'"
                ).fetchone()[0] == 1

            if not has_layout():
                raise RuntimeError('Probe requires a durable initial layout')
            print(json.dumps({'event': 'armed', 'time': time.time(), 'desktop': token}), flush=True)
            Path(args.ready_file).touch(exist_ok=False)
            deadline = time.monotonic() + args.timeout
            while time.monotonic() < deadline:
                current = observer.identity(token['pid'])
                if not current or current['created'] != token['created'] or current['state'] == 'Z':
                    raise RuntimeError('Desktop exited before a storage gap was observed')
                if not has_layout():
                    signal.pidfd_send_signal(process_fd, signal.SIGKILL)
                    print(json.dumps({'event': 'crashed-at-observed-gap', 'time': time.time(),
                                      'desktop': token}), flush=True)
                    return
                time.sleep(.02)
            raise RuntimeError('No layout gap observed; this run is inconclusive')
    finally:
        os.close(process_fd)


if __name__ == '__main__':
    main()
