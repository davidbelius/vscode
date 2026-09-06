#!/usr/bin/env python3
"""Check native-input request sequencing without requiring a Windows desktop."""
import importlib.util
import json
import os
from pathlib import Path
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("windows_input", Path(__file__).with_name("windows-vm-gui-input.py"))
module = importlib.util.module_from_spec(spec)
with patch.dict(os.environ, {"LOCALAPPDATA": "/unused-test-location"}):
    spec.loader.exec_module(module)


class ReplacementTests(unittest.TestCase):
    def test_click_select_type_are_one_ordered_request(self):
        events = []
        with patch.object(module, "click", side_effect=lambda xy, hwnd: events.append(("click", xy, hwnd))), \
                patch.object(module, "shortcut", side_effect=lambda chord: events.append(("shortcut", chord))), \
                patch.object(module, "type_text", side_effect=lambda text: events.append(("type", text))):
            module.replace_input(json.dumps({"x": 100, "y": 25, "text": ">Terminal: Rename..."}), 42)
        self.assertEqual(events, [("click", "100,25", 42), ("shortcut", "ctrl+a"), ("type", ">Terminal: Rename...")])

    def test_bad_coordinates_do_not_send_input(self):
        with patch.object(module, "click") as click:
            with self.assertRaises(ValueError):
                module.replace_input(json.dumps({"x": "bad", "y": 25, "text": "name"}), 42)
            click.assert_not_called()

    def test_failed_click_does_not_type_into_an_unknown_target(self):
        with patch.object(module, "click", side_effect=RuntimeError("no window")), patch.object(module, "type_text") as type_text:
            with self.assertRaises(RuntimeError):
                module.replace_input(json.dumps({"x": 100, "y": 25, "text": "name"}), 42)
            type_text.assert_not_called()


if __name__ == "__main__":
    unittest.main()
