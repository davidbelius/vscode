#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
"""Stable tmux identity within a case; isolated across fresh case roots."""
import argparse
import hashlib
from pathlib import PurePosixPath


def session_name(workspace, port):
    # This is the ArchSurface workspace path even when called from Windows.
    # Do not resolve it using the Windows filesystem or derive it from a port alone.
    if not isinstance(workspace, str) or not workspace.startswith("/"):
        raise ValueError("A run-specific absolute remote workspace path is required")
    if not isinstance(port, int) or not 1 <= port <= 65535:
        raise ValueError("A valid debug port is required")
    path = PurePosixPath(workspace)
    if ".." in path.parts or path == PurePosixPath("/"):
        raise ValueError("Workspace must identify a case, without parent traversal")
    identity = hashlib.sha256(str(path).encode("utf-8")).hexdigest()[:24]
    return f"native-handoff-{port}-{identity}"


def require_native_profile(settings):
    # Settings are staged by the scenario before launch, then persist through
    # Save Workspace As/restarts. Never reconstruct their identity at launch.
    profiles = settings.get("terminal.integrated.profiles.linux", {})
    profile = profiles.get(settings.get("terminal.integrated.defaultProfile.linux"), {})
    args = profile.get("args", [])
    if profile.get("path") != "/usr/bin/tmux" or len(args) != 4 or args[:3] != ["new-session", "-A", "-s"]:
        raise ValueError("Stage the case's native tmux profile before launching")
    return args[3]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace")
    parser.add_argument("port", type=int)
    args = parser.parse_args()
    print(session_name(args.workspace, args.port))

