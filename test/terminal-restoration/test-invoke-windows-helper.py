#!/usr/bin/env python3
"""Failure injection for data-only Windows setup dispatch; no product mutation."""
import contextlib
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('invoke_helper', Path(__file__).with_name('invoke-windows-helper.py'))
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)


class DispatchTests(unittest.TestCase):
    def request(self):
        return {'script': "C:/Users/Agent O'Brien/Downloads/helper.ps1", 'sha256': 'a' * 64,
                'parameters': {'Path': "C:/literal/$HOME/O'Brien/a;$(throw)", 'Resume': True, 'Count': 2}}

    def test_arguments_are_literals_not_expanded_source(self):
        code = helper.invocation(self.request())
        self.assertIn("'C:/Users/Agent O''Brien/Downloads/helper.ps1'", code)
        self.assertIn("'Path' = 'C:/literal/$HOME/O''Brien/a;$(throw)'", code)
        self.assertIn("'Resume' = $true", code)
        self.assertIn("'Count' = 2", code)
        self.assertLess(code.index('checksum mismatch'), code.index('& $helper @parameters'))

    def test_rejects_invalid_or_unpinned_requests(self):
        for change in ({'script': '$HOME/helper.ps1'}, {'script': 'helper.ps1'},
                       {'script': 'C:/helper.cmd'}, {'script': 'C:/bad\nhelper.ps1'},
                       {'sha256': 'unknown'}, {'parameters': []},
                       {'parameters': {'bad;name': 'x'}}, {'parameters': {'Good': ['x']}},
                       {'parameters': {'Good': 'bad\nvalue'}}, {'parameters': {'Good': 2 ** 40}},
                       {'unexpected': 'source'}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                helper.invocation({**self.request(), **change})

    def test_request_checks_precede_any_transport(self):
        with tempfile.TemporaryDirectory(prefix='windows-dispatch-test-') as directory:
            request = Path(directory) / 'request.json'
            request.write_text(json.dumps(self.request()))
            checksum = hashlib.sha256(request.read_bytes()).hexdigest()
            for request_path, pin, timeout in ((str(request), 'b' * 64, '60'),
                                                ('$HOME/request.json', checksum, '60'),
                                                (str(request), checksum, '0')):
                with self.subTest(request=request_path, pin=pin, timeout=timeout), \
                        patch.object(helper, 'powershell') as transport, \
                        patch.object(helper, 'load_config') as config, contextlib.redirect_stderr(io.StringIO()):
                    result = helper.main(['/absolute/manifest.json', request_path, '--request-sha256', pin,
                                          '--timeout', timeout])
                    self.assertEqual(result, 2)
                    config.assert_not_called()
                    transport.assert_not_called()

    def test_success_and_failure_are_not_retried(self):
        with tempfile.TemporaryDirectory(prefix='windows-dispatch-test-') as directory:
            request = Path(directory) / 'request.json'
            request.write_text(json.dumps(self.request()))
            checksum = hashlib.sha256(request.read_bytes()).hexdigest()
            for error, expected in ((None, 0), (helper.InfrastructureError('injected transport error'), 2)):
                with self.subTest(error=error), \
                        patch.object(helper, 'load_config', return_value={'lanes': {'windows-remote': {'host': 'test'}}}), \
                        patch.object(helper, 'powershell', return_value='verified\n', side_effect=error) as transport, \
                        contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    self.assertEqual(helper.main(['/absolute/manifest.json', str(request),
                                                 '--request-sha256', checksum, '--timeout', '45']), expected)
                    transport.assert_called_once()
                    self.assertEqual(transport.call_args.kwargs['timeout'], 45)


if __name__ == '__main__':
    unittest.main()
