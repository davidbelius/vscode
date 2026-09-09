#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
"""Read-only attestation of Git-archive bytes, including attribute conversions."""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import tarfile


def selected_bytes(stream, paths):
    selected = {}
    with tarfile.open(fileobj=stream, mode='r|*', encoding='utf-8', errors='strict') as archive:
        for member in archive:
            if member.name not in paths:
                continue
            if not member.isfile() or member.name in selected:
                raise ValueError('Pinned archive input is not one unique regular file: ' + member.name)
            selected[member.name] = archive.extractfile(member).read()
    if set(selected) != set(paths):
        raise ValueError('Pinned files missing from archive: ' + repr(sorted(set(paths) - set(selected))))
    return selected


def attest(repository, commit, paths, archive, archive_sha256):
    paths = list(paths)
    if not re.fullmatch(r'[a-f0-9]{40}', commit) or not paths or len(set(paths)) != len(paths):
        raise ValueError('Require a full commit and unique explicit source paths')
    for path in paths:
        if (not isinstance(path, str) or not path or path.startswith('-') or ':' in path
                or '\\' in path or PurePosixPath(path).is_absolute()
                or '..' in PurePosixPath(path).parts):
            raise ValueError('Invalid pinned source path')
    with Path(archive).open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != archive_sha256:
            raise ValueError('Archive checksum mismatch')
        stream.seek(0)
        actual = selected_bytes(stream, paths)
    # git show emits repository blob bytes; git archive applies .gitattributes
    # such as *.bat eol=crlf. Compare to the same materialization that was built.
    exported = subprocess.check_output(
        ['git', '-C', str(repository), 'archive', '--format=tar', commit, '--', *paths])
    expected = selected_bytes(io.BytesIO(exported), paths)
    mismatched = [path for path in paths if actual[path] != expected[path]]
    if mismatched:
        raise ValueError('Archive differs from canonical Git export: ' + repr(mismatched))
    return {path: hashlib.sha256(expected[path]).hexdigest() for path in paths}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, required=True)
    parser.add_argument('--manifest', type=Path, required=True)
    parser.add_argument('--archive', type=Path, required=True)
    parser.add_argument('--archive-sha256', required=True)
    args = parser.parse_args()
    spec = json.loads(args.manifest.read_text(encoding='utf-8-sig'))
    expected = attest(args.repository, spec['commit'], spec['fileSha256'],
                      args.archive, args.archive_sha256)
    mismatches = {path: {'manifest': spec['fileSha256'][path], 'canonicalArchive': checksum}
                  for path, checksum in expected.items() if spec['fileSha256'][path] != checksum}
    print(json.dumps({'commit': spec['commit'], 'archiveSha256': args.archive_sha256,
                      'fileSha256': expected, 'manifestMismatches': mismatches}, indent=2))
    if mismatches:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
