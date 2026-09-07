#!/usr/bin/env python3
"""One argv/timeout boundary for Windows helpers reached through OpenSSH."""
import os
import subprocess
import sys


def remote_command(arguments):
    # OpenSSH serializes the remote command into a string. Windows uses its
    # own argv quoting rules, not POSIX shlex.quote or manually nested quotes.
    return subprocess.list2cmdline(arguments)


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Pass a Windows executable and its arguments")
    args = ["ssh", "-i", os.environ["VSCODE_WINDOWS_KEY"], "-o", "BatchMode=yes",
            "-o", "IdentitiesOnly=yes", "-o", "StrictHostKeyChecking=yes", "-o", "ConnectTimeout=10",
            os.environ["VSCODE_WINDOWS_VM"], remote_command(sys.argv[1:])]
    try:
        result = subprocess.run(args, timeout=80)
        return result.returncode
    except subprocess.TimeoutExpired:
        print("Windows helper exceeded its 80s transport deadline", file=sys.stderr)
        return 124


if __name__ == "__main__":
    sys.exit(main())
