#!/usr/bin/env python3
import hashlib
import importlib.util
import json
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('maintenance', Path(__file__).with_name('archsurface-maintenance.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class MaintenanceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='maintenance-routing-test-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for name in ('key', 'known_hosts'):
            (self.root / name).write_text('fixture, not a real credential')
        self.config = {'host': 'agent@fixture', 'key': str(self.root / 'key'),
                       'known_hosts': str(self.root / 'known_hosts'),
                       'expected_hostname': 'fixture', 'expected_user': 'agent',
                       'verifier': '/remote/run-verified-helper.py', 'verifier_sha256': '1' * 64}
        self.request = {'script': '/remote/helper.py', 'sha256': '2' * 64,
                        'interpreter': '/usr/bin/python3', 'dependencies': [],
                        'arguments': ['path with spaces', "literal'; $HOME & value"], 'timeout_seconds': 20}
        self.calls = []

    def transport(self, argv, **kwargs):
        self.calls.append(argv)
        self.assertEqual(argv[0], 'ssh')
        self.assertEqual(argv[-2], 'agent@fixture')
        if len(self.calls) == 1:
            return subprocess.CompletedProcess(argv, 0, b'{"hostname":"fixture","user":"agent"}\n', b'probe warning\r\n')
        return subprocess.CompletedProcess(argv, 0, b'actual stdout\r\n\xff', b'actual stderr\r\n\xfe')

    def test_always_ssh_and_preserves_literal_argv_and_both_streams(self):
        out = self.root / 'evidence'
        result = m.invoke(self.config, self.request, out, self.transport)
        self.assertEqual(result['exit_code'], 0)
        self.assertEqual(result['remote_task_state'], 'unknown')
        self.assertEqual((out / 'invocation.stdout').read_bytes(), b'actual stdout\r\n\xff')
        self.assertEqual((out / 'invocation.stderr').read_bytes(), b'actual stderr\r\n\xfe')
        remote_argv = shlex.split(self.calls[1][-1])
        self.assertEqual(remote_argv[-2:], self.request['arguments'])
        self.assertIn('--sha256', remote_argv)
        self.assertEqual(len(self.calls), 2)

    def test_wrong_host_does_not_invoke_helper(self):
        self.config['expected_hostname'] = 'other'
        with self.assertRaisesRegex(ValueError, 'identity mismatch'):
            m.invoke(self.config, self.request, self.root / 'evidence', self.transport)
        self.assertEqual(len(self.calls), 1)

    def test_wrong_user_does_not_invoke_helper(self):
        self.config['expected_user'] = 'other'
        with self.assertRaisesRegex(ValueError, 'identity mismatch'):
            m.invoke(self.config, self.request, self.root / 'evidence', self.transport)
        self.assertEqual(len(self.calls), 1)

    def test_existing_evidence_never_overwritten(self):
        out = self.root / 'evidence'
        out.mkdir()
        (out / 'marker').write_text('retained')
        with self.assertRaisesRegex(ValueError, 'fresh'):
            m.invoke(self.config, self.request, out, self.transport)
        self.assertEqual(self.calls, [])
        self.assertEqual((out / 'marker').read_text(), 'retained')

    def test_bad_request_pin_is_refused(self):
        path = self.root / 'request.json'
        raw = json.dumps(self.request).encode()
        path.write_bytes(raw)
        with self.assertRaisesRegex(ValueError, 'checksum mismatch'):
            m.pinned_json(path, '0' * 64)
        self.assertEqual(m.pinned_json(path, hashlib.sha256(raw).hexdigest()), self.request)

    def test_shell_host_and_relative_script_refused_before_transport(self):
        self.config['host'] = 'agent@fixture; echo BAD'
        with self.assertRaises(ValueError):
            m.invoke(self.config, self.request, self.root / 'bad-host', self.transport)
        self.config['host'] = 'agent@fixture'
        self.request['script'] = 'helper.py'
        with self.assertRaises(ValueError):
            m.invoke(self.config, self.request, self.root / 'bad-script', self.transport)
        self.assertEqual(self.calls, [])

    def test_timeout_preserves_partial_streams_and_never_retries(self):
        def run(argv, **kwargs):
            if not self.calls:
                return self.transport(argv, **kwargs)
            self.calls.append(argv)
            raise subprocess.TimeoutExpired(argv, 20, output=b'partial\r\n', stderr=b'partial error')
        out = self.root / 'timeout'
        result = m.invoke(self.config, self.request, out, run)
        self.assertEqual(result['status'], 'observation_timeout')
        self.assertIsNone(result['exit_code'])
        self.assertFalse(result['automatic_retry'])
        self.assertEqual(result['remote_task_state'], 'unknown')
        self.assertEqual((out / 'invocation.stdout').read_bytes(), b'partial\r\n')
        self.assertEqual((out / 'invocation.stderr').read_bytes(), b'partial error')
        self.assertEqual(len(self.calls), 2)

    def test_nonzero_exit_is_not_converted_to_success(self):
        def run(argv, **kwargs):
            if not self.calls:
                return self.transport(argv, **kwargs)
            self.calls.append(argv)
            return subprocess.CompletedProcess(argv, 17, b'failure stdout', b'failure stderr')
        result = m.invoke(self.config, self.request, self.root / 'failed', run)
        self.assertEqual(result['exit_code'], 17)
        self.assertEqual(result['status'], 'completed')


if __name__ == '__main__':
    unittest.main(verbosity=2, testRunner=unittest.TextTestRunner(stream=sys.stdout, verbosity=2))
