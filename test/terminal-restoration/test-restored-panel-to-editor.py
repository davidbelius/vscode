#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
"""Exercise the scenario's exact-label oracle against observed GUI snapshots."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


SCRIPTS = Path(__file__).resolve().parent


class RoundtripLabelTests(unittest.TestCase):
    def test_local_remote_and_editor_labels_are_exact(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = root / 'scenario-functions.sh'
            fixture.write_text((SCRIPTS / 'restored-panel-to-editor-regression.sh').read_text()
                               .split('\nphase=roundtrip-created-panel\n')[0])
            shutil.copy2(SCRIPTS / 'gui_menu_observation.mjs', root)
            driver = root / 'driver'
            driver.write_text('#!/bin/sh\nprintf "%s\\n" "$OBSERVATION"\n')
            driver.chmod(0o755)
            cases = [
                ('local-panel', '', 'panel', [{'kind': 'single', 'label': 'a'}], True),
                ('remote-panel', 'ssh-remote+test', 'panel', [{'kind': 'single', 'label': 'a - workspace'}], True),
                ('editor', '', 'editor', [{'kind': 'editor', 'label': 'a'}], True),
                ('remote-editor', 'ssh-remote+test', 'editor', [{'kind': 'editor', 'label': 'a'}], True),
                ('wrong-local', '', 'panel', [{'kind': 'single', 'label': 'bash'}], False),
                ('wrong-remote', 'ssh-remote+test', 'panel', [{'kind': 'single', 'label': 'bash - workspace'}], False),
                ('blank', '', 'editor', [{'kind': 'editor', 'label': ''}], False),
                ('missing', '', 'editor', [], False),
                ('duplicate', '', 'editor', [{'kind': 'editor', 'label': 'a'}] * 2, False),
                ('null', '', 'editor', [{'kind': 'editor', 'label': None}], False),
            ]
            for name, remote, location, labels, passes in cases:
                with self.subTest(name=name):
                    env = {**os.environ, 'driver': str(driver), 'port': '1', 'artifacts': str(root),
                           'phase': 'roundtrip-restored-' + location, 'remote_authority': remote,
                           'OBSERVATION': json.dumps({'result': {'result': {'value': labels}}})}
                    result = subprocess.run(['bash', '-ec', 'source "$1"; roundtrip_assert_title',
                                             'fixture', str(fixture)], env=env, text=True,
                                            capture_output=True, timeout=5)
                    self.assertEqual(result.returncode, 0 if passes else 1, result.stdout + result.stderr)


if __name__ == '__main__':
    unittest.main()
