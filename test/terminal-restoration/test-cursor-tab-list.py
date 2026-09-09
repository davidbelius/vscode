#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root for license information.
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('cursor_regression', Path(__file__).with_name('cursor-tab-list-regression.py'))
regression = importlib.util.module_from_spec(spec)
spec.loader.exec_module(regression)


class CursorOracleTests(unittest.TestCase):
    def terminal(self, **changes):
        return {'label': 'Terminal 6, bash', 'input': '', 'left': 330, 'cell': 7.5, 'top': 0, **changes}

    def test_unchanged_column(self):
        self.assertTrue(regression.same_idle_cursor(self.terminal(), self.terminal()))

    def test_observed_eight_column_shift_is_rejected(self):
        self.assertFalse(regression.same_idle_cursor(self.terminal(), self.terminal(left=270)))

    def test_other_terminal_cannot_substitute(self):
        self.assertFalse(regression.same_idle_cursor(self.terminal(), self.terminal(label='Terminal 7, bash')))

    def test_input_or_wrapping_cannot_pass(self):
        for changes in ({'input': 'hello'}, {'top': 17}):
            with self.subTest(changes=changes):
                self.assertFalse(regression.same_idle_cursor(self.terminal(), self.terminal(**changes)))

    def test_nonmeasurable_geometry_is_rejected(self):
        for changes in ({'cell': 0}, {'cell': None}, {'left': float('nan')}, {'left': None}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                regression.cursor_column(self.terminal(**changes))


if __name__ == '__main__':
    unittest.main()
