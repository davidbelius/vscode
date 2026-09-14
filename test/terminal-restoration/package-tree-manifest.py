#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
"""Inventory or verify a complete staged package without modifying its contents.

The manifest is evidence of bytes, not proof that a package passed GUI tests.
Keep it outside the package root and pin its hash separately at installation.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat


def file_hash(path):
    with path.open('rb') as stream:
        before = os.fstat(stream.fileno())
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
        after = os.fstat(stream.fileno())
    if (before.st_size, before.st_mtime_ns, before.st_ino) != (
            after.st_size, after.st_mtime_ns, after.st_ino):
        raise ValueError(f'File changed while hashing: {path}')
    return digest


def inventory(root):
    if not root.is_absolute() or root.is_symlink() or not root.is_dir():
        raise ValueError('Package root must be an absolute physical directory')
    reparse_flag = getattr(stat, 'FILE_ATTRIBUTE_REPARSE_POINT', 0)
    if getattr(root.lstat(), 'st_file_attributes', 0) & reparse_flag:
        raise ValueError('Package root must be a physical directory, not a reparse point')
    root = root.resolve(strict=True)
    entries = []

    def visit(directory):
        for child in sorted(directory.iterdir(), key=lambda item: item.name):
            relative = child.relative_to(root).as_posix()
            metadata = child.lstat()
            mode = metadata.st_mode
            if (getattr(metadata, 'st_file_attributes', 0) & reparse_flag
                    and not stat.S_ISLNK(mode)):
                # Junctions are directories to stat, but may redirect outside
                # the package. Do not traverse them or other opaque reparse tags.
                raise ValueError(f'Unsupported package reparse point: {relative}')
            if stat.S_ISLNK(mode):
                target = os.readlink(child)
                if os.path.isabs(target):
                    raise ValueError(f'Absolute package symlink: {relative}')
                # Reject dangling, cyclic and external links: a portable payload
                # must not depend on the build machine's other directories.
                resolved = child.resolve(strict=True)
                if not resolved.is_relative_to(root):
                    raise ValueError(f'External package symlink: {relative}')
                entry = {'path': relative, 'kind': 'symlink', 'target': target}
            elif stat.S_ISDIR(mode):
                entry = {'path': relative, 'kind': 'directory'}
            elif stat.S_ISREG(mode):
                entry = {'path': relative, 'kind': 'file', 'size': metadata.st_size,
                         'sha256': file_hash(child)}
                after = child.lstat()
                if (after.st_mode, after.st_size, after.st_mtime_ns, after.st_ino,
                    after.st_dev) != (metadata.st_mode, metadata.st_size,
                                      metadata.st_mtime_ns, metadata.st_ino,
                                      metadata.st_dev):
                    raise ValueError(f'File changed during inventory: {relative}')
            else:
                raise ValueError(f'Unsupported package entry: {relative}')
            # Unix executable bits are part of the server/desktop contract.
            # Windows stat modes are not portable permission evidence.
            if os.name != 'nt':
                entry['mode'] = stat.S_IMODE(mode)
            entries.append(entry)
            if stat.S_ISDIR(mode):
                visit(child)

    visit(root)
    if not any(entry['kind'] == 'file' for entry in entries):
        raise ValueError('Package contains no regular files')
    return {'schema': 1, 'platform': os.name, 'entries': entries}


def verify(root, manifest):
    if manifest.get('schema') != 1 or manifest.get('platform') != os.name:
        raise ValueError('Unsupported schema or different platform')
    actual = inventory(root)
    if manifest != actual:
        expected_entries = manifest.get('entries', [])
        expected = {entry['path']: entry for entry in expected_entries}
        observed = {entry['path']: entry for entry in actual['entries']}
        differences = sorted(path for path in expected.keys() | observed.keys()
                             if expected.get(path) != observed.get(path))
        raise ValueError('Package differs from manifest: ' +
                         ', '.join(differences[:20] or ['manifest structure']))
    return {'verified': True, 'entries': len(actual['entries']),
            'files': sum(entry['kind'] == 'file' for entry in actual['entries'])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['inventory', 'verify'])
    parser.add_argument('--root', required=True, type=Path)
    parser.add_argument('--manifest', type=Path)
    parser.add_argument('--manifest-sha256')
    args = parser.parse_args()
    if args.mode == 'inventory':
        if args.manifest or args.manifest_sha256:
            parser.error('Inventory writes JSON to stdout; redirect outside the package')
        result = inventory(args.root)
    else:
        if not args.manifest or not args.manifest_sha256:
            parser.error('Verification requires a manifest and its pinned SHA-256')
        raw = args.manifest.read_bytes()
        if hashlib.sha256(raw).hexdigest() != args.manifest_sha256:
            raise ValueError('Manifest checksum mismatch')
        result = verify(args.root, json.loads(raw))
    print(json.dumps(result, ensure_ascii=True, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
