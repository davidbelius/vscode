#!/usr/bin/env python3
"""Read-only Linux desktop identity/exit observer for GUI close tests."""
import argparse
import base64
import json
import os
import shlex
from pathlib import Path
import time

def arguments(raw):
    argv = [os.fsdecode(a) for a in raw.split(b'\0') if a]
    # Electron's process-title rewrite can flatten argv into a single NUL-
    # terminated command line. Preserve ordinary argument lists unchanged.
    if len(argv) == 1 and ' --' in argv[0]:
        return shlex.split(argv[0])
    return argv

def identity(pid):
    try:
        fields = (Path('/proc') / str(pid) / 'stat').read_text().rsplit(') ', 1)[1].split()
        return {'pid': pid, 'created': fields[19], 'state': fields[0]}
    except (OSError, IndexError):
        return None

def capture(executable, profile):
    executable = Path(executable).resolve()
    profile = Path(profile).resolve()
    matches = []
    candidates = []
    for entry in Path('/proc').iterdir():
        if not entry.name.isdigit():
            continue
        try:
            if entry.stat().st_uid != os.getuid():
                continue
            argv = arguments((entry / 'cmdline').read_bytes())
            if any(a.startswith('--type=') for a in argv):
                continue
            image = (entry / 'exe').resolve()
            profiles = [a.split('=', 1)[1] for a in argv if a.startswith('--user-data-dir=')]
            profiles += [argv[i + 1] for i, a in enumerate(argv[:-1]) if a == '--user-data-dir']
            if image == executable or any(str(profile) in a for a in argv):
                candidates.append({'pid': int(entry.name), 'image': str(image), 'profiles': profiles})
            if image != executable:
                continue
            if not any(Path(p).resolve() == profile for p in profiles):
                continue
            # The packaged bin/code-oss launcher briefly runs out/cli.js in
            # the same Electron executable with the same profile arguments.
            # It is not the GUI desktop whose exit this observer must await.
            environment = (entry / 'environ').read_bytes().split(b'\0')
            if b'ELECTRON_RUN_AS_NODE=1' in environment:
                continue
            token = identity(int(entry.name))
            if token and token['state'] != 'Z':
                matches.append(token)
        except OSError:
            continue
    if len(matches) != 1:
        raise RuntimeError(f'Expected one scoped desktop process, found {len(matches)}; candidates={candidates}')
    return matches[0]

def wait(token, timeout):
    deadline = time.monotonic() + timeout
    while True:
        current = identity(token['pid'])
        if not current or current['created'] != token['created'] or current['state'] == 'Z':
            return
        if time.monotonic() >= deadline:
            raise RuntimeError('Original desktop did not finish normal shutdown before timeout')
        time.sleep(.1)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=('capture', 'wait'))
    parser.add_argument('token', nargs='?')
    parser.add_argument('--executable')
    parser.add_argument('--profile')
    parser.add_argument('--timeout', type=float, default=60)
    args = parser.parse_args()
    if args.mode == 'capture':
        print(base64.b64encode(json.dumps(capture(args.executable, args.profile)).encode()).decode())
    else:
        wait(json.loads(base64.b64decode(args.token)), args.timeout)
        print('PASS: original desktop process exited')
