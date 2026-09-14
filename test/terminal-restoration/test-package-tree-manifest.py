#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

spec = importlib.util.spec_from_file_location(
    'package_manifest', Path(__file__).with_name('package-tree-manifest.py'))
package_manifest = importlib.util.module_from_spec(spec)
spec.loader.exec_module(package_manifest)


class PackageManifestTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='package-manifest-test-')
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name) / 'package'
        self.root.mkdir()
        (self.root / 'out').mkdir()
        (self.root / 'out' / 'main.js').write_text('main payload', encoding='utf-8')
        (self.root / 'out' / 'workbench.js').write_text('workbench payload', encoding='utf-8')
        self.manifest = package_manifest.inventory(self.root)

    def test_complete_tree_roundtrip(self):
        self.assertEqual(package_manifest.verify(self.root, self.manifest),
                         {'verified': True, 'entries': 3, 'files': 2})

    def test_missing_main_not_hidden_by_workbench(self):
        (self.root / 'out' / 'main.js').unlink()
        with self.assertRaisesRegex(ValueError, 'out/main.js'):
            package_manifest.verify(self.root, self.manifest)

    def test_changed_main_same_size(self):
        (self.root / 'out' / 'main.js').write_text('MAIN payload', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'out/main.js'):
            package_manifest.verify(self.root, self.manifest)

    def test_unexpected_file(self):
        (self.root / 'unexpected').write_text('extra', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'unexpected'):
            package_manifest.verify(self.root, self.manifest)

    def test_manifest_unknown_metadata_rejected(self):
        changed = copy.deepcopy(self.manifest)
        changed['untested'] = True
        with self.assertRaisesRegex(ValueError, 'manifest structure'):
            package_manifest.verify(self.root, changed)

    def test_empty_package_rejected(self):
        empty = Path(self.temporary.name) / 'empty'
        empty.mkdir()
        with self.assertRaisesRegex(ValueError, 'no regular files'):
            package_manifest.inventory(empty)

    def test_cli_requires_correct_manifest_pin(self):
        path = Path(self.temporary.name) / 'manifest.json'
        raw = json.dumps(self.manifest).encode('utf-8')
        path.write_bytes(raw)
        command = [sys.executable, str(Path(package_manifest.__file__)), 'verify',
                   '--root', str(self.root), '--manifest', str(path),
                   '--manifest-sha256']
        bad = subprocess.run(command + ['0' * 64], capture_output=True, text=True)
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn('Manifest checksum mismatch', bad.stderr)
        good = subprocess.run(command + [hashlib.sha256(raw).hexdigest()],
                              capture_output=True, text=True, check=True)
        self.assertTrue(json.loads(good.stdout)['verified'])

    @unittest.skipIf(os.name == 'nt', 'Unix executable permission contract')
    def test_changed_executable_mode(self):
        (self.root / 'out' / 'main.js').chmod(0o755)
        with self.assertRaisesRegex(ValueError, 'out/main.js'):
            package_manifest.verify(self.root, self.manifest)

    @unittest.skipIf(os.name == 'nt', 'Requires symlink creation privileges')
    def test_internal_link_verified_without_dereferencing_inventory(self):
        (self.root / 'entry').symlink_to('out/main.js')
        manifest = package_manifest.inventory(self.root)
        self.assertEqual(package_manifest.verify(self.root, manifest)['files'], 2)

    @unittest.skipIf(os.name == 'nt', 'Requires symlink creation privileges')
    def test_external_link_rejected(self):
        outside = Path(self.temporary.name) / 'outside'
        outside.write_text('outside', encoding='utf-8')
        (self.root / 'entry').symlink_to('../outside')
        with self.assertRaisesRegex(ValueError, 'External package symlink'):
            package_manifest.inventory(self.root)

    @unittest.skipUnless(os.name == 'nt', 'Windows directory junction contract')
    def test_external_directory_junction_rejected(self):
        outside = Path(self.temporary.name) / 'outside'
        outside.mkdir()
        (outside / 'external.txt').write_text('not a package file', encoding='utf-8')
        subprocess.run([str(Path(os.environ['WINDIR']) / 'System32' / 'cmd.exe'),
                        '/d', '/c', 'mklink', '/J', str(self.root / 'junction'),
                        str(outside)], check=True, capture_output=True)
        with self.assertRaisesRegex(ValueError, 'reparse|junction|physical'):
            package_manifest.inventory(self.root)

    @unittest.skipUnless(os.name == 'nt', 'Windows directory junction contract')
    def test_junction_package_root_rejected(self):
        junction = Path(self.temporary.name) / 'junction-root'
        subprocess.run([str(Path(os.environ['WINDIR']) / 'System32' / 'cmd.exe'),
                        '/d', '/c', 'mklink', '/J', str(junction), str(self.root)],
                       check=True, capture_output=True)
        with self.assertRaisesRegex(ValueError, 'reparse|junction|physical'):
            package_manifest.inventory(junction)


if __name__ == '__main__':
    # The read-only Windows dispatcher returns stdout on success. Preserve the
    # actual unit report there, rather than inferring counts from an exit code.
    unittest.main(verbosity=2, testRunner=unittest.TextTestRunner(
        stream=sys.stdout, verbosity=2))
