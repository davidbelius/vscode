#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
import hashlib
import io
from pathlib import Path
import subprocess
import tarfile
import tempfile
import unittest

from git_archive_input_hashes import attest


class ArchiveInputTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='vscode-archive-inputs-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.repo = self.root / 'repo'
        self.repo.mkdir()
        self.git('init', '-q')
        self.git('config', 'user.name', 'Fixture')
        self.git('config', 'user.email', 'fixture@example.invalid')
        self.git('config', 'core.autocrlf', 'false')
        (self.repo / '.gitattributes').write_bytes(b'*.bat eol=crlf\n*.ts eol=lf\n')
        (self.repo / 'test.bat').write_bytes(b'@echo off\necho exact\n')
        (self.repo / 'code.ts').write_bytes(b'export const exact = true;\n')
        self.git('add', '.')
        self.git('commit', '-qm', 'fixture')
        self.commit = self.git('rev-parse', 'HEAD').decode().strip()
        self.archive = self.root / 'export.tar'
        self.archive.write_bytes(self.git('archive', '--format=tar', self.commit))
        self.checksum = hashlib.sha256(self.archive.read_bytes()).hexdigest()

    def git(self, *args):
        return subprocess.check_output(['git', '-C', str(self.repo), *args], stderr=subprocess.PIPE)

    def test_attribute_conversion_is_part_of_exact_identity(self):
        hashes = attest(self.repo, self.commit, ['test.bat', 'code.ts'], self.archive, self.checksum)
        legacy = hashlib.sha256(self.git('show', self.commit + ':test.bat')).hexdigest()
        self.assertNotEqual(hashes['test.bat'], legacy)
        self.assertEqual(hashes['test.bat'], hashlib.sha256(b'@echo off\r\necho exact\r\n').hexdigest())
        self.assertEqual(hashes['code.ts'], hashlib.sha256(self.git('show', self.commit + ':code.ts')).hexdigest())

    def test_modified_bytes_are_not_normalized_or_accepted(self):
        with tarfile.open(self.archive, 'w') as stream:
            data = b'@echo off\r\necho changed\r\n'
            member = tarfile.TarInfo('test.bat')
            member.size = len(data)
            stream.addfile(member, io.BytesIO(data))
        checksum = hashlib.sha256(self.archive.read_bytes()).hexdigest()
        with self.assertRaisesRegex(ValueError, 'differs from canonical'):
            attest(self.repo, self.commit, ['test.bat'], self.archive, checksum)

    def test_wrong_archive_checksum_missing_paths_and_traversal_are_rejected(self):
        for paths, checksum, error in [(['test.bat'], '0' * 64, 'checksum'),
                                       (['missing.ts'], self.checksum, 'missing'),
                                       (['../outside'], self.checksum, 'Invalid')]:
            with self.subTest(paths=paths), self.assertRaisesRegex(ValueError, error):
                attest(self.repo, self.commit, paths, self.archive, checksum)


if __name__ == '__main__':
    unittest.main()
