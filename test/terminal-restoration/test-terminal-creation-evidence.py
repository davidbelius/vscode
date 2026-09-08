#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root for license information.
import json
from pathlib import Path
import tempfile
import unittest

from terminal_creation_evidence import creation, collect


class CreationEvidenceTests(unittest.TestCase):
    def trace(self, extra=(), persist=False, cwd='/fixture'):
        args = [{'executable': '/bin/bash', 'cwd': cwd, 'env': {'SECRET': 'do-not-export'}},
                cwd, 80, 24, '11', {'SECRET': 'do-not-export'}, {}, {}, persist, 'workspace-id',
                'workspace [SSH: host]', *extra]
        return '2026-09-08 14:46:00 [trace] [RPC Request] PtyService#createProcess(' + ', '.join(map(json.dumps, args)) + ')'

    def test_both_optional_arguments_and_persistence_policies(self):
        for extra in ((), (None,), (False,), (True,), (True, 'raw-private-buffer')):
            for persist in (False, True):
                with self.subTest(extra=extra, persist=persist):
                    value = creation(self.trace(extra, persist))
                    self.assertEqual(value['shouldPersist'], persist)
                    self.assertEqual(value['isReviving'], extra[0] if extra else None)
                    self.assertEqual(value['workspace_id'], 'workspace-id')
                    self.assertNotIn('do-not-export', json.dumps(value))
                    self.assertNotIn('raw-private-buffer', json.dumps(value))

    def test_original_index_error_and_corrected_collector(self):
        trace = self.trace()
        args = json.loads('[' + trace.split('createProcess(', 1)[1][:-1] + ']')
        with self.assertRaises(IndexError):
            _ = args[11]
        self.assertIsNone(creation(trace)['isReviving'])

    def test_unknown_or_truncated_shape_fails_without_sensitive_output(self):
        for trace in (self.trace()[:-1], self.trace(('not-a-bool',)), self.trace((True, '', 'extra'))):
            with self.subTest(trace=trace), self.assertRaises(ValueError) as failure:
                creation(trace)
            self.assertNotIn('do-not-export', str(failure.exception))
        self.assertIsNone(creation('unrelated log line'))

    def test_exact_workspace_filter(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'logs').mkdir()
            (root / 'logs/ptyhost.log').write_text('\n'.join([
                self.trace(cwd='/fixture-old'), self.trace(cwd='/fixture'), 'unrelated']))
            records = collect(root, Path('/fixture'))
            self.assertEqual(len(records), 1)
            self.assertEqual(records[0]['line'], 2)


if __name__ == '__main__':
    unittest.main()
