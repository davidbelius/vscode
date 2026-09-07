#!/usr/bin/env python3
"""Oracle self-tests, not a substitute for a red GUI product regression."""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location(
    "oracle", Path(__file__).with_name("assert-tmux-client-counts.py"))
oracle = importlib.util.module_from_spec(spec)
spec.loader.exec_module(oracle)


class ClientCounts(unittest.TestCase):
    def test_one_to_one(self):
        self.assertEqual({}, oracle.mismatches({"a": 1}, "a|123|/dev/pts/1\n"))

    def test_hidden_survivor(self):
        self.assertEqual({"a": {"visible": 1, "attached": 2}},
                         oracle.mismatches({"a": 1}, "a|123|/dev/pts/1\na|124|/dev/pts/2\n"))

    def test_intentional_two_terminals_are_allowed(self):
        self.assertEqual({}, oracle.mismatches({"a": 2}, "a|123|/dev/pts/1\na|124|/dev/pts/2\n"))

    def test_missing_client(self):
        self.assertEqual({"a": {"visible": 1, "attached": 0}}, oracle.mismatches({"a": 1}, ""))

    def test_unrelated_session_ignored(self):
        self.assertEqual({}, oracle.mismatches({"a": 0}, "unrelated|123|/dev/pts/1\n"))

    def test_duplicate_capture_is_invalid(self):
        with self.assertRaises(ValueError):
            oracle.mismatches({"a": 1}, "a|123|/dev/pts/1\na|123|/dev/pts/1\n")

    def test_three_distinct_sessions(self):
        self.assertEqual({}, oracle.mismatches({"a": 1, "b": 1, "c": 1},
                         "a|101|/dev/pts/1\nb|102|/dev/pts/2\nc|103|/dev/pts/3\n"))

    def test_equal_total_with_wrong_session_distribution(self):
        self.assertEqual({"a": {"visible": 1, "attached": 2},
                          "b": {"visible": 1, "attached": 0}},
                         oracle.mismatches({"a": 1, "b": 1, "c": 1},
                         "a|101|/dev/pts/1\na|102|/dev/pts/2\nc|103|/dev/pts/3\n"))


if __name__ == "__main__":
    unittest.main()
