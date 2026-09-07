#!/usr/bin/env python3
"""Check a read-only tmux list-clients capture against GUI-verified counts.

Input lines: session_name|client_pid|client_tty. Expected JSON maps exact
session names to visible terminal counts. Unrelated sessions are ignored.
Never use session counts alone to derive the expected GUI counts.
"""
import argparse
from collections import Counter
import json
from pathlib import Path


def mismatches(expected, capture):
    clients = {}
    for line in capture.splitlines():
        session, pid, tty = line.split("|")
        if session not in expected:
            continue
        if not pid.isdigit() or not tty:
            raise ValueError("Invalid client identity")
        if pid in clients:
            raise ValueError("Duplicate PID in capture")
        clients[pid] = session
    counts = Counter(clients.values())
    return {name: {"visible": count, "attached": counts[name]}
            for name, count in expected.items() if counts[name] != count}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("expected", help="JSON session-to-visible-count mapping")
    parser.add_argument("capture", type=Path)
    args = parser.parse_args()
    failure = mismatches(json.loads(args.expected), args.capture.read_text())
    print(json.dumps({"result": "FAIL" if failure else "PASS", "mismatches": failure}))
    raise SystemExit(bool(failure))
