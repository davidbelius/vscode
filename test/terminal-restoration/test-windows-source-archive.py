#!/usr/bin/env python3
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest

READER = Path(__file__).with_name('windows-source-archive.py')


class ArchiveTests(unittest.TestCase):
    def test_utf8_names_and_bytes(self):
        with tempfile.TemporaryDirectory(prefix='vscode-utf8-archive-') as directory:
            root = Path(directory)
            source = root / 'src'
            source.mkdir()
            archive = root / 'input.tar.gz'
            name = 'src/\u00fcm laut\u6c49\u8bed/\u6c49\u8bed.txt'
            with tarfile.open(archive, 'w:gz', encoding='utf-8', format=tarfile.USTAR_FORMAT) as stream:
                entry = tarfile.TarInfo(name)
                entry.size = 5
                stream.addfile(entry, io.BytesIO(b'exact'))
            checksum = hashlib.sha256(archive.read_bytes()).hexdigest()
            for mode in ['inventory', 'extract']:
                result = subprocess.run([sys.executable, str(READER), mode, '--archive', str(archive),
                                         '--sha256', checksum, '--source', str(source)], capture_output=True, check=True)
                self.assertEqual(json.loads(result.stdout.decode('ascii')), [name])
            self.assertEqual((source / name).read_bytes(), b'exact')

    def test_traversal_is_rejected_before_extraction(self):
        with tempfile.TemporaryDirectory(prefix='vscode-archive-scope-') as directory:
            root = Path(directory)
            archive = root / 'input.tar'
            with tarfile.open(archive, 'w') as stream:
                stream.addfile(tarfile.TarInfo('../outside'))
            checksum = hashlib.sha256(archive.read_bytes()).hexdigest()
            result = subprocess.run([sys.executable, str(READER), 'inventory', '--archive', str(archive),
                                     '--sha256', checksum], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse((root / 'outside').exists())


if __name__ == '__main__':
    unittest.main()
