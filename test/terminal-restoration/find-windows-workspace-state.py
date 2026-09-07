#!/usr/bin/env python3
"""Find the exact workspace database; never substitute the newest database."""
import argparse
import json
import os
from pathlib import Path
import posixpath
import sqlite3
from urllib.parse import unquote, urlsplit


def identity(value):
    parsed = urlsplit(value.replace("\\", "/"))
    # Match exact decoded paths, not substrings such as work versus work-old.
    if parsed.scheme in ("file", "vscode-remote"):
        # VS Code writes a Remote-SSH authority as ssh-remote%2Bhost in
        # workspace.json, while launch/configuration code uses ssh-remote+host.
        # The authority is part of the identity, so normalize it as well as
        # the path; do not fall back to a different/newest workspace database.
        return parsed.scheme, unquote(parsed.netloc), posixpath.normpath(unquote(parsed.path))
    return "", "", posixpath.normpath(value.replace("\\", "/"))


def locate(root, workspace):
    expected = identity(workspace)
    matches = []
    for descriptor in Path(root).glob("*/workspace.json"):
        try:
            metadata = json.loads(descriptor.read_text(encoding="utf-8-sig"))
            actual = identity(metadata.get("workspace") or metadata.get("folder") or "")
            match = actual == expected if expected[0] else actual[2] == expected[2]
            database = descriptor.with_name("state.vscdb")
            if match and database.is_file():
                matches.append(database)
        except (OSError, UnicodeError, ValueError):
            continue
    if len(matches) != 1:
        raise ValueError(f"Expected one database for {workspace!r}, found {len(matches)} under {root}")
    return matches[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace")
    parser.add_argument("--root", type=Path)
    parser.add_argument("--snapshot", action="store_true")
    args = parser.parse_args()
    root = args.root or (Path(os.environ["LOCALAPPDATA"]) / "vscode-terminal-restoration-insiders-test"
                        / "profile/user-data/User/workspaceStorage")
    try:
        database = locate(root, args.workspace)
        if args.snapshot:
            snapshot = database.with_name("state.matrix-snapshot.vscdb")
            # A read-only connection must never create a missing source DB.
            with sqlite3.connect(database.as_uri() + "?mode=ro", uri=True, timeout=5) as source:
                with sqlite3.connect(snapshot, timeout=5) as destination:
                    source.backup(destination)
            database = snapshot
        print(database)
    except (ValueError, OSError, sqlite3.Error) as error:
        parser.exit(2, f"Workspace state lookup failed: {error}\n")


if __name__ == "__main__":
    main()
