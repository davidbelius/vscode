#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
"""Create an initialized sparse test-only worktree without dropping source objects."""
import argparse
from pathlib import Path
import re
import subprocess


def create(repo, target, branch, base):
    repo, target = Path(repo).resolve(), Path(target).absolute()
    def git(directory, *args):
        return subprocess.check_output(['git', '-C', str(directory), *args], text=True,
                                       stderr=subprocess.PIPE, timeout=60).strip()
    if target.exists() or target.is_symlink():
        raise ValueError('Refusing an existing worktree path')
    if not branch.startswith('test/') or not re.fullmatch(r'[a-f0-9]{40}', base):
        raise ValueError('Require a test/ branch and a pinned full upstream commit')
    git(repo, 'check-ref-format', '--branch', branch)
    if git(repo, 'for-each-ref', '--format=%(refname)', 'refs/heads/' + branch):
        raise ValueError('Refusing an existing branch')
    expected = git(repo, 'rev-parse', base + '^{tree}')
    git(repo, 'worktree', 'add', '--no-checkout', '-b', branch, str(target), base)
    # --no-checkout leaves an empty index. Sparse patterns alone do not populate
    # it: initialize from the pinned tree BEFORE adding any new test files.
    git(target, 'read-tree', base)
    git(target, 'sparse-checkout', 'set', '--no-cone', '/test/terminal-restoration/',
        '/AGENTS.md', '/.github/copilot-instructions.md')
    # Materialize the selected files too. This is a newly allocated worktree,
    # before any task file is written; never reset a reused worktree here.
    git(target, 'read-tree', '--reset', '-u', base)
    if git(target, 'write-tree') != expected or git(target, 'status', '--porcelain'):
        raise ValueError('Worktree did not retain the exact clean upstream tree; preserved for inspection')
    (target / 'test/terminal-restoration').mkdir(parents=True, exist_ok=True)
    return expected


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repository', type=Path)
    parser.add_argument('target', type=Path)
    parser.add_argument('branch')
    parser.add_argument('base')
    args = parser.parse_args()
    print(create(args.repository, args.target, args.branch, args.base))
