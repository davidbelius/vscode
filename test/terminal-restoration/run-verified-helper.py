#!/usr/bin/env python3
"""Refuse missing or changed staged helpers before executing any task action."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import sys


def verify(path, checksum):
    target = Path(path)
    if not target.is_absolute() or target.is_symlink() or not target.is_file():
        raise ValueError(f'Missing/nonphysical helper: {target}')
    if hashlib.sha256(target.read_bytes()).hexdigest() != checksum:
        raise ValueError(f'Staged helper checksum differs: {target}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--script', required=True)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--interpreter', required=True)
    parser.add_argument('--dependency', nargs=2, action='append', default=[], metavar=('SHA256', 'PATH'))
    parser.add_argument('arguments', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    try:
        verify(args.script, args.sha256)
        for checksum, path in args.dependency:
            verify(path, checksum)
        executable = Path(args.interpreter)
        if not executable.is_absolute() or not executable.is_file():
            raise ValueError('Require an explicit installed interpreter')
    except (ValueError, OSError) as error:
        print(str(error), file=sys.stderr)
        return 2
    trailing = args.arguments[1:] if args.arguments[:1] == ['--'] else args.arguments
    return subprocess.run([args.interpreter, args.script, *trailing], cwd=Path(args.script).parent).returncode


if __name__ == '__main__':
    raise SystemExit(main())
