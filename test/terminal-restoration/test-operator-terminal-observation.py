#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root for license information.
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from harness_runtime import InfrastructureError
from operator_terminal_observation import labels_from_response, observe


class OperatorTerminalObservationTests(unittest.TestCase):
    def response(self, labels):
        return json.dumps({'result': {'result': {'type': 'object', 'value': labels}}})

    def test_uses_shared_label_observer_and_string_command_contract(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'harness').mkdir()
            (root / 'harness/gui_menu_observation.mjs').write_text('export function visibleTerminalLabels(root) { return []; }')
            expected = [{'kind': 'panel', 'label': 'a'}]
            with patch('operator_terminal_observation.alive', return_value={'window_state': 'open', 'port': 12345}), \
                    patch('operator_terminal_observation.command', return_value=self.response(expected)) as invoke:
                self.assertEqual(observe(root), expected)
                expression = invoke.call_args.args[0][-1]
                self.assertIn('return visibleTerminalLabels(document)', expression)
                self.assertNotIn('export function', expression)
                self.assertNotIn('.innerText', expression)

    def test_retains_blank_wrong_and_duplicate_labels(self):
        expected = [{'kind': 'panel', 'label': name} for name in ('', 'bash', 'a', 'a')]
        self.assertEqual(labels_from_response(self.response(expected)), expected)

    def test_rejects_invalid_transport_and_label_shapes(self):
        for response in ('not json', '{}', self.response(None), self.response([None]),
                         self.response([{'kind': 'panel', 'label': None}]),
                         self.response([{'kind': 'file', 'label': 'a'}])):
            with self.subTest(response=response), self.assertRaises(InfrastructureError):
                labels_from_response(response)

    def test_refuses_closed_operator_before_cdp(self):
        with patch('operator_terminal_observation.alive', return_value={'window_state': 'closed'}), \
                patch('operator_terminal_observation.command') as invoke:
            with self.assertRaises(InfrastructureError):
                observe(Path('/not-used'))
            invoke.assert_not_called()


if __name__ == '__main__':
    unittest.main()
