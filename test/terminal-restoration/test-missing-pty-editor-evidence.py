#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
"""Reject revival-only false positives in the native missing-PTY GUI case."""
import copy
import json
import unittest

from missing_pty_editor_evidence import saved_terminal, check_before, check_closed, check_reopened


class MissingPtyEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.terminal = {'id': 307, 'pid': 100, 'title': 'a', 'titleSource': 0,
                         'shellLaunchConfig': {'name': 'a', 'executable': '/usr/bin/tmux',
                                              'args': ['new-session', '-A', '-s', 'fixture']}}
        self.editor = {'editorpart.state': {'serializedGrid': {'root': {'data': [
            {'data': {'editors': [{'id': 'workbench.editors.terminal',
                                  'value': json.dumps(self.terminal)}]}}]}}}}
        self.before = {'terminal': self.terminal, 'session': 'fixture',
                       'clients': [{'pid': 100, 'start_ticks': '10'}],
                       'panes': [{'id': '%1', 'pid': 200, 'start_ticks': '20', 'cwd': '/fixture'}]}
        self.closed = {**copy.deepcopy(self.before), 'clients': [], 'old_client_identity': None}
        self.after = {**copy.deepcopy(self.closed), 'clients': [{'pid': 101, 'start_ticks': '30'}]}
        self.logs = {'new/terminal.log': [
            '2026-09-08 13:03:54.980 [warning] [a55d198] Attach to process failed for terminal '
            + json.dumps([{'id': 307, 'pid': 100, 'findRevivedId': True}])]}

    def test_real_warning_and_single_original_shell_qualify(self):
        self.assertEqual(saved_terminal(self.editor), self.terminal)
        check_before(self.before, 'a')
        check_closed(self.before, self.closed)
        check_reopened(self.before, self.after, self.logs)

    def test_ambiguous_editor_and_default_shell_are_rejected(self):
        editors = self.editor['editorpart.state']['serializedGrid']['root']['data'][0]['data']['editors']
        editors.append(copy.deepcopy(editors[0]))
        with self.assertRaises(ValueError):
            saved_terminal(self.editor)
        for key, value in [('executable', '/bin/bash'), ('args', ['-l']), ('name', 'bash')]:
            before = copy.deepcopy(self.before)
            before['terminal']['shellLaunchConfig'][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                check_before(before, 'a')

    def test_old_process_must_be_gone_and_saved_editor_unchanged(self):
        for key, value in [('old_client_identity', '10'), ('clients', self.before['clients']),
                           ('terminal', {**self.terminal, 'id': 308}), ('panes', [])]:
            closed = copy.deepcopy(self.closed); closed[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                check_closed(self.before, closed)

    def test_buffer_revival_or_unrelated_warning_cannot_pass(self):
        for lines in [[], ['[info] Revived process, old id 307, new id 308'],
                      ['[trace] payload includes Attach to process failed for terminal ' + json.dumps([self.terminal])],
                      ['[warning] [other] Attach to process failed for terminal [{"id":308,"pid":100}]']]:
            with self.subTest(lines=lines), self.assertRaises(ValueError):
                check_reopened(self.before, self.after, {'terminal.log': lines})

    def test_extra_clients_reused_process_and_changed_shell_are_rejected(self):
        for key, value in [('clients', self.before['clients']),
                           ('clients', self.after['clients'] * 2),
                           ('panes', [{**self.before['panes'][0], 'start_ticks': '21'}]),
                           ('old_client_identity', '10')]:
            after = copy.deepcopy(self.after); after[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                check_reopened(self.before, after, self.logs)


if __name__ == '__main__':
    unittest.main()
