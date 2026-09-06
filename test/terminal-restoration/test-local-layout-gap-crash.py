#!/usr/bin/env python3
"""Test diagnostic crash targeting using disposable Python child processes."""
import json
from pathlib import Path
import signal
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest


class LayoutGapProbeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.children = []
        self.database = sqlite3.connect(self.root / 'state.vscdb')
        self.database.execute('create table ItemTable (key text primary key, value text)')
        self.database.execute('insert into ItemTable values (?, ?)',
                              ('terminal.integrated.layoutInfo', '{}'))
        self.database.commit()
        self.target = self.start_desktop(self.root / 'profile')
        self.bystander = self.start_desktop(self.root / 'profile-unrelated')

    def tearDown(self):
        for child in self.children:
            if child.poll() is None:
                child.kill()
            child.communicate()
        self.database.close()
        self.temp.cleanup()

    def start_desktop(self, profile):
        child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)',
                                  f'--user-data-dir={profile}'])
        self.children.append(child)
        return child

    def probe(self, timeout=3):
        child = subprocess.Popen([
            sys.executable, str(Path(__file__).with_name('local-layout-gap-crash.py')),
            '--executable', sys.executable, '--profile', str(self.root / 'profile'),
            '--database', str(self.root / 'state.vscdb'),
            '--ready-file', str(self.root / 'ready'), '--timeout', str(timeout)
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.children.append(child)
        return child

    def await_ready(self, child):
        deadline = time.monotonic() + 3
        while time.monotonic() < deadline:
            if (self.root / 'ready').exists():
                return
            if child.poll() is not None:
                self.fail(child.communicate())
            time.sleep(.01)
        self.fail('Probe did not arm')

    def delete_layout(self):
        self.database.execute('delete from ItemTable')
        self.database.commit()

    def test_gap_crashes_only_exact_profile(self):
        child = self.probe()
        self.await_ready(child)
        self.delete_layout()
        output, error = child.communicate(timeout=4)
        self.assertEqual((child.returncode, error), (0, ''))
        self.assertEqual(json.loads(output.splitlines()[-1])['event'], 'crashed-at-observed-gap')
        self.assertEqual(self.target.wait(timeout=2), -signal.SIGKILL)
        self.assertIsNone(self.bystander.poll())

    def test_missing_initial_layout_does_not_crash(self):
        self.delete_layout()
        child = self.probe()
        _, error = child.communicate(timeout=4)
        self.assertNotEqual(child.returncode, 0)
        self.assertIn('durable initial layout', error)
        self.assertIsNone(self.target.poll())

    def test_timeout_does_not_crash(self):
        child = self.probe(.15)
        _, error = child.communicate(timeout=4)
        self.assertNotEqual(child.returncode, 0)
        self.assertIn('inconclusive', error)
        self.assertIsNone(self.target.poll())

    def test_target_exit_does_not_redirect_crash(self):
        child = self.probe()
        self.await_ready(child)
        self.target.terminate()
        self.target.wait(timeout=2)
        _, error = child.communicate(timeout=4)
        self.assertNotEqual(child.returncode, 0)
        self.assertIn('Desktop exited', error)
        self.assertIsNone(self.bystander.poll())


if __name__ == '__main__':
    unittest.main()
