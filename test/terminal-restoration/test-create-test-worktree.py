#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
"""A sparse GUI-regression branch must retain every upstream source object."""
from pathlib import Path
import subprocess
import tempfile
import unittest

from create_test_worktree import create


def git(repo, *args):
    return subprocess.check_output(['git', '-C', str(repo), *args], text=True,
                                   stderr=subprocess.PIPE).strip()


class WorktreeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.repo = self.root / 'canonical'; self.repo.mkdir()
        git(self.repo, 'init', '-q')
        git(self.repo, 'config', 'user.name', 'Fixture')
        git(self.repo, 'config', 'user.email', 'fixture@example.invalid')
        (self.repo / 'src').mkdir()
        (self.repo / 'src/code.ts').write_text('upstream source\n')
        (self.repo / 'AGENTS.md').write_text('fixture instructions\n')
        git(self.repo, 'add', '.')
        git(self.repo, 'commit', '-qm', 'upstream')
        self.base = git(self.repo, 'rev-parse', 'HEAD')

    def test_first_test_commit_changes_only_the_test(self):
        target = self.root / 'test-tree'
        create(self.repo, target, 'test/gui', self.base)
        self.assertEqual(git(target, 'write-tree'), git(self.repo, 'rev-parse', self.base + '^{tree}'))
        self.assertEqual(git(target, 'status', '--porcelain'), '')
        self.assertFalse((target / 'src/code.ts').exists())
        test = target / 'test/terminal-restoration/example.py'
        self.assertTrue(test.parent.is_dir())
        test.write_text('assert True\n')
        git(target, 'add', 'test/terminal-restoration/example.py')
        git(target, 'commit', '-qm', 'regression only')
        self.assertEqual(git(target, 'diff', '--name-status', self.base),
                         'A\ttest/terminal-restoration/example.py')
        self.assertEqual(git(target, 'show', 'HEAD:src/code.ts'), 'upstream source')

    def test_reused_branch_or_path_are_rejected_without_replacement(self):
        target = self.root / 'test-tree'
        create(self.repo, target, 'test/gui', self.base)
        before = git(self.repo, 'worktree', 'list', '--porcelain')
        for path, branch in [(target, 'test/other'), (self.root / 'another', 'test/gui')]:
            with self.subTest(branch=branch), self.assertRaises(ValueError):
                create(self.repo, path, branch, self.base)
        self.assertEqual(git(self.repo, 'worktree', 'list', '--porcelain'), before)

    def test_uninitialized_no_checkout_reproduces_empty_index(self):
        target = self.root / 'uninitialized'
        git(self.repo, 'worktree', 'add', '--no-checkout', '-b', 'test/negative', str(target), self.base)
        git(target, 'sparse-checkout', 'set', '--no-cone', '/test/terminal-restoration/')
        self.assertNotEqual(git(target, 'write-tree'), git(self.repo, 'rev-parse', self.base + '^{tree}'))


if __name__ == '__main__':
    unittest.main()
