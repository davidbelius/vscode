#!/usr/bin/env python3
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

RUNNER = Path(__file__).with_name('run-verified-helper.py')


class VerifiedHelperTests(unittest.TestCase):
    def test_prerequisite_failures_never_execute_child(self):
        with tempfile.TemporaryDirectory(prefix='vscode-helper-fixture-') as directory:
            root = Path(directory)
            script, marker, dependency = root / 'helper.py', root / 'marker', root / 'dependency'
            script.write_text('import pathlib,sys; pathlib.Path(sys.argv[1]).touch()\n')
            checksum = hashlib.sha256(script.read_bytes()).hexdigest()
            dependency.write_text('required')
            dependency_hash = hashlib.sha256(dependency.read_bytes()).hexdigest()
            base = [sys.executable, str(RUNNER), '--interpreter', sys.executable]
            cases = [
                ['--script', str(root / 'missing.py'), '--sha256', checksum],
                ['--script', str(script), '--sha256', '0' * 64],
                ['--script', str(script), '--sha256', checksum, '--dependency', dependency_hash, str(root / 'missing')],
                ['--script', str(script), '--sha256', checksum, '--dependency', '0' * 64, str(dependency)],
            ]
            for flags in cases:
                with self.subTest(flags=flags):
                    result = subprocess.run([*base, *flags, '--', str(marker)], capture_output=True, text=True)
                    self.assertEqual(result.returncode, 2, result.stderr)
                    self.assertFalse(marker.exists())
            result = subprocess.run([*base, '--script', str(script), '--sha256', checksum,
                                     '--dependency', dependency_hash, str(dependency), '--', str(marker)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(marker.exists())


if __name__ == '__main__':
    unittest.main()
