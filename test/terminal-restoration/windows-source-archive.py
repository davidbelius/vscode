#!/usr/bin/env python3
"""Use explicit UTF-8 tar headers, independent of Windows/OEM code pages."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import tarfile

EXCLUDED = 'extensions/terminal-suggest/src/test/fixtures/symlink-test/symlink-executable.sh'


def inspect_members(archive):
    members = []
    for member in archive.getmembers():
        name = member.name
        if name == EXCLUDED:
            continue
        if (PurePosixPath(name).is_absolute() or '..' in PurePosixPath(name).parts
                or ':' in name or '\\' in name or not (member.isfile() or member.isdir())):
            raise ValueError('Unsafe or unsupported archive member: ' + ascii(name))
        members.append(member)
    return members


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['inventory', 'extract'])
    parser.add_argument('--archive', type=Path, required=True)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--source', type=Path)
    args = parser.parse_args()
    with args.archive.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != args.sha256:
            raise ValueError('Archive checksum mismatch')
    with tarfile.open(args.archive, encoding='utf-8', errors='strict') as archive:
        members = inspect_members(archive)
        core = sorted(m.name for m in members if m.isfile() and m.name.startswith('src/'))
        if not core:
            raise ValueError('Archive has no core source files')
        if args.mode == 'extract':
            if (not args.source or not args.source.is_absolute() or args.source.name != 'src'
                    or args.source.is_symlink() or not args.source.is_dir()):
                raise ValueError('Require an explicit physical source directory named src')
            archive.extractall(args.source, members=members, filter='data')
        # ASCII JSON keeps even PowerShell 5/OEM stdout decoding lossless.
        print(json.dumps(core, ensure_ascii=True))


if __name__ == '__main__':
    main()
