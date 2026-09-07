#!/usr/bin/env python3
"""Ensure post-close helper cleanup cannot kill the desktop or unrelated PIDs."""
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("cleanup", Path(__file__).with_name("local-debug-listener-cleanup.py"))
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class CleanupTests(unittest.TestCase):
    def setUp(self):
        self.helper = {"pid": 42, "created": "123", "executable": "/usr/bin/dconf"}
        self.token = {"desktop": {"pid": 41, "created": "122"}, "helpers": [self.helper]}

    def test_live_desktop_prevents_any_signal(self):
        with patch.object(module.observer, "wait", side_effect=RuntimeError("still live")), \
                patch.object(module.os, "pidfd_open") as open_pid:
            with self.assertRaises(RuntimeError):
                module.cleanup(self.token)
            open_pid.assert_not_called()

    def test_reused_pid_or_changed_executable_is_not_signalled(self):
        for change in ({"created": "other"}, {"executable": "/usr/bin/something-else"}):
            with patch.object(module.observer, "wait"), patch.object(module.os, "pidfd_open", return_value=100), \
                    patch.object(module.os, "close"), patch.object(module, "helper_info", return_value={**self.helper, **change}), \
                    patch.object(module.signal, "pidfd_send_signal") as send:
                module.cleanup(self.token)
                send.assert_not_called()

    def test_only_captured_helper_is_terminated_after_observed_exit(self):
        with patch.object(module.observer, "wait") as wait, patch.object(module.os, "pidfd_open", return_value=100) as open_pid, \
                patch.object(module.os, "close") as close, patch.object(module, "helper_info", return_value=self.helper), \
                patch.object(module.signal, "pidfd_send_signal") as send:
            module.cleanup(self.token)
            self.assertEqual(wait.call_args_list[0].args, (self.token["desktop"], 0))
            open_pid.assert_called_once_with(42)
            send.assert_called_once_with(100, module.signal.SIGTERM)
            self.assertEqual(wait.call_args_list[1].args, (self.helper, 5))
            close.assert_called_once_with(100)


if __name__ == "__main__":
    unittest.main()
