#!/usr/bin/env python3
"""Find the exact workspace database; never substitute the newest database."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import posixpath
import sqlite3
import sys
from urllib.parse import quote, unquote, urlsplit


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


def saved_remote_workspace_id(workspace, platform):
    parsed = urlsplit(workspace)
    # Pinned source: platform/workspaces/node/workspaces.ts and base/common/uri.ts.
    # Saved remote workspaces have deterministic IDs; local folder IDs can
    # depend on filesystem metadata, so do not guess those.
    path = unquote(parsed.path)
    authority = unquote(parsed.netloc)
    if (parsed.scheme != "vscode-remote" or not authority.startswith("ssh-remote+")
            or not path.endswith(".code-workspace") or parsed.query or parsed.fragment
            or "@" in authority or ":" in authority or not path.startswith("/")
            or posixpath.normpath(path) != path):
        return None
    serialized = "vscode-remote://" + quote(authority.lower(), safe="[]:") + quote(path, safe="/")
    if platform != "linux":
        serialized = serialized.lower()
    return hashlib.md5(serialized.encode("utf-8")).hexdigest()


def locate(root, workspace, *, platform=None):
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
    exact_id = saved_remote_workspace_id(workspace, platform or sys.platform)
    if exact_id:
        folder = Path(root) / exact_id
        database = folder / "state.vscdb"
        # Chat migration can create the directory before storage opens it.
        # VS Code then skips optional metadata creation for the existing
        # directory. Use its exact ID only when the descriptor is absent;
        # never ignore conflicting or malformed metadata, nor scan by mtime.
        if database.is_file() and not (folder / "workspace.json").exists():
            matches.append(database)
    if len(matches) != 1:
        raise ValueError(f"Expected one database for {workspace!r}, found {len(matches)} under {root}")
    return matches[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace")
    parser.add_argument("--root", type=Path)
    parser.add_argument("--snapshot", action="store_true")
    parser.add_argument("--json", action="store_true", help="Include optional descriptor and identity in the snapshot receipt")
    parser.add_argument("--platform", choices=("win32", "linux", "darwin"), default=sys.platform)
    args = parser.parse_args()
    root = args.root or (Path(os.environ["LOCALAPPDATA"]) / "vscode-terminal-restoration-insiders-test"
                        / "profile/user-data/User/workspaceStorage")
    try:
        database = locate(root, args.workspace, platform=args.platform)
        descriptor = database.with_name("workspace.json")
        if args.snapshot:
            snapshot = database.with_name("state.matrix-snapshot.vscdb")
            # A read-only connection must never create a missing source DB.
            with sqlite3.connect(database.as_uri() + "?mode=ro", uri=True, timeout=5) as source:
                with sqlite3.connect(snapshot, timeout=5) as destination:
                    source.backup(destination)
            database = snapshot
        if args.json:
            print(json.dumps({"database": str(database), "workspace": args.workspace,
                              "workspaceId": database.parent.name, "platform": args.platform,
                              "descriptor": str(descriptor) if descriptor.is_file() else None}))
        else:
            print(database)
    except (ValueError, OSError, sqlite3.Error) as error:
        parser.exit(2, f"Workspace state lookup failed: {error}\n")


if __name__ == "__main__":
    main()
