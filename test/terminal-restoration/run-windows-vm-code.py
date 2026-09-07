#!/usr/bin/env python3
"""Interactive scheduled-task trampoline, snapshotted alongside its caller."""
import json
import os
import pathlib
import subprocess
import sys

request = pathlib.Path(os.environ["LOCALAPPDATA"]) / "vscode-terminal-restoration-insiders-test" / "launch-request.json"
payload = json.loads(request.read_text(encoding="utf-8"))
with request.with_name("windows-client-launch.log").open("ab", buffering=0) as log:
    process = subprocess.Popen([payload["app"], *payload["arguments"]], stdin=subprocess.DEVNULL,
                               stdout=log, stderr=subprocess.STDOUT, close_fds=True,
                               creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP)
if "--wait" in sys.argv[1:]:
    raise SystemExit(process.wait())
