#!/usr/bin/env python3
"""Retire captured dconf socket holders only after a proven normal GUI exit."""
import argparse
import base64
import importlib.util
import json
import os
from pathlib import Path
import signal

spec = importlib.util.spec_from_file_location("desktop_observer", Path(__file__).with_name("desktop-process-observer.py"))
observer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(observer)


def listener_inodes(port):
    found = set()
    for family in ("tcp", "tcp6"):
        for line in (Path("/proc/net") / family).read_text().splitlines()[1:]:
            fields = line.split()
            if fields[3] == "0A" and int(fields[1].split(":")[-1], 16) == port:
                found.add(f"socket:[{fields[9]}]")
    return found


def helper_info(entry):
    if entry.stat().st_uid != os.getuid():
        return None
    argv = observer.arguments((entry / "cmdline").read_bytes())
    if len(argv) != 3 or Path(argv[0]).name != "dconf" or argv[1:] != ["watch", "/system/proxy/"]:
        return None
    token = observer.identity(int(entry.name))
    if token is None or token["state"] == "Z":
        return None
    parent = int((entry / "stat").read_text().rsplit(") ", 1)[1].split()[1])
    return {**token, "parent": parent, "executable": str((entry / "exe").resolve())}


def capture(desktop, port):
    listeners = listener_inodes(port)
    helpers = []
    for entry in Path("/proc").iterdir():
        if not entry.name.isdigit():
            continue
        try:
            helper = helper_info(entry)
            if helper is None or helper["parent"] != desktop["pid"]:
                continue
            sockets = {os.readlink(fd) for fd in (entry / "fd").iterdir()}
            if listeners & sockets:
                helpers.append(helper)
        except (OSError, ValueError):
            continue
    return {"desktop": desktop, "helpers": helpers}


def cleanup(token):
    # Refuse to turn a failed normal close into a successful forced close.
    observer.wait(token["desktop"], 0)
    for expected in token["helpers"]:
        try:
            handle = os.pidfd_open(expected["pid"])
        except ProcessLookupError:
            continue
        try:
            current = helper_info(Path("/proc") / str(expected["pid"]))
            if current is None or any(current[key] != expected[key] for key in ("created", "executable")):
                continue
            # pidfd pins the process across the final identity check/signal.
            signal.pidfd_send_signal(handle, signal.SIGTERM)
            observer.wait(expected, 5)
        except (FileNotFoundError, ProcessLookupError):
            continue
        finally:
            os.close(handle)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("capture", "cleanup"))
    parser.add_argument("token")
    parser.add_argument("--port", type=int)
    args = parser.parse_args()
    token = json.loads(base64.b64decode(args.token))
    if args.mode == "capture":
        if args.port is None or not 1 <= args.port <= 65535:
            parser.error("capture requires --port 1..65535")
        print(base64.b64encode(json.dumps(capture(token, args.port)).encode()).decode())
    else:
        cleanup(token)
        print("Harness cleanup: captured dconf debug-port holders retired after normal exit")
