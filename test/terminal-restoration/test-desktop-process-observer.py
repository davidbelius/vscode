#!/usr/bin/env python3
import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('observer', Path(__file__).with_name('desktop-process-observer.py'))
observer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(observer)

class ObserverTests(unittest.TestCase):
    def test_flattened_electron_arguments(self):
        self.assertEqual(observer.arguments(b'/opt/code --user-data-dir="/tmp/test profile" --type=renderer\0'),
                         ['/opt/code', '--user-data-dir=/tmp/test profile', '--type=renderer'])

    def test_normal_arguments_preserve_spaces(self):
        self.assertEqual(observer.arguments(b'/opt/code\0--user-data-dir=/tmp/test profile\0'),
                         ['/opt/code', '--user-data-dir=/tmp/test profile'])

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='vscode-observer-')
        self.children = []

    def tearDown(self):
        for child in self.children:
            if child.poll() is None:
                child.terminate()
            child.wait()
        self.temp.cleanup()

    def child(self):
        child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)',
                                  '--user-data-dir=' + self.temp.name])
        self.children.append(child)
        return child

    def test_capture_resolves_executable_alias(self):
        child = self.child()
        alias = Path(self.temp.name) / 'python-alias'
        alias.symlink_to(sys.executable)
        self.assertEqual(observer.capture(alias, self.temp.name)['pid'], child.pid)

    def test_rejects_ambiguous_desktop(self):
        self.child()
        self.child()
        with self.assertRaisesRegex(RuntimeError, 'found 2'):
            observer.capture(sys.executable, self.temp.name)

    def test_wait_does_not_kill(self):
        child = self.child()
        token = observer.capture(sys.executable, self.temp.name)
        with self.assertRaisesRegex(RuntimeError, 'timeout'):
            observer.wait(token, .1)
        self.assertIsNone(child.poll())
        child.terminate()
        child.wait()
        observer.wait(token, .1)

    def test_reused_pid_is_not_original_process(self):
        child = self.child()
        token = observer.capture(sys.executable, self.temp.name)
        token['created'] = 'different-start-time'
        observer.wait(token, .1)
        self.assertIsNone(child.poll())

unittest.main()
