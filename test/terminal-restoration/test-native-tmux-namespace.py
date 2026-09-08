#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
"""Harness isolation regression; no VS Code or personal tmux server required."""
import importlib.util
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from native_tmux_namespace import require_native_profile, session_name

spec = importlib.util.spec_from_file_location("oracle", Path(__file__).with_name("assert-tmux-client-counts.py"))
oracle = importlib.util.module_from_spec(spec)
spec.loader.exec_module(oracle)


class NativeTmuxNamespaceTests(unittest.TestCase):
    def test_refusing_existing_root_does_not_run_cleanup(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            marker = root / "cleanup-called"
            for name in ("tmux", "fuser"):
                stub = root / name
                stub.write_text('#!/bin/sh\nprintf cleanup >> "$CLEANUP_MARKER"\n')
                stub.chmod(0o755)
            result = subprocess.run(
                ["bash", str(Path(__file__).with_name("native-tmux-bidirectional-restart.sh")), "59997"],
                env={**os.environ, "PATH": str(root) + os.pathsep + os.environ["PATH"],
                     "CLEANUP_MARKER": str(marker), "VSCODE_NATIVE_HANDOFF_BASE": str(root),
                     "VSCODE_BINARY": "/nonexistent-native-harness-test"},
                capture_output=True, text=True, timeout=5)
            self.assertEqual(2, result.returncode, result.stderr)
            self.assertFalse(marker.exists(), "A refused run must not clean up another run's session")

    def test_interrupted_windows_client_cannot_contaminate_next_local_run(self):
        old = session_name("/test/windows-r1/matrix/native-hard-evolving-state/workspace", 19501)
        current = session_name("/test/local-r1/matrix/native-hard-evolving-state/workspace", 19501)
        capture = f"{old}|939656|/dev/pts/687\n"
        capture += "".join(f"{current}|{981970 + i}|/dev/pts/{692 + i}\n" for i in range(4))
        self.assertNotEqual(old, current)
        self.assertEqual({}, oracle.mismatches({current: 4}, capture))

    def test_duplicate_in_current_run_still_fails(self):
        name = session_name("/test/run/workspace", 19501)
        capture = "".join(f"{name}|{100 + i}|/dev/pts/{i}\n" for i in range(5))
        self.assertEqual({name: {"visible": 4, "attached": 5}}, oracle.mismatches({name: 4}, capture))

    def test_restarts_retain_identity(self):
        self.assertEqual(session_name("/test/run/workspace", 19501), session_name("/test/run/workspace/", 19501))

    def test_parent_path_and_port_both_contribute(self):
        identities = {session_name(root, port) for root in ("/one/run/workspace", "/two/run/workspace")
                      for port in (19501, 19502)}
        self.assertEqual(4, len(identities))

    def test_safe_name_with_spaces_and_unicode_in_workspace(self):
        self.assertRegex(session_name("/test/a b/ä:one/workspace", 19501), r"^native-handoff-19501-[a-f0-9]{24}$")

    def test_reject_ambiguous_roots_and_ports(self):
        for root in ("relative", "/", "/one/../two"):
            with self.subTest(root=root), self.assertRaises(ValueError):
                session_name(root, 19501)
        for port in (0, 65536):
            with self.subTest(port=port), self.assertRaises(ValueError):
                session_name("/run/workspace", port)

    def test_windows_launch_preserves_staged_profile_after_save_as(self):
        name = session_name("/test/original/workspace", 19501) + "-2"
        settings = {"terminal.integrated.defaultProfile.linux": "Matrix native tmux 2",
                    "terminal.integrated.profiles.linux": {"Matrix native tmux 2": {
                        "path": "/usr/bin/tmux", "args": ["new-session", "-A", "-s", name]}}}
        self.assertEqual(name, require_native_profile(settings))
        self.assertEqual(name, require_native_profile(settings))

    def test_missing_profile_is_not_silently_replaced_with_port_only_identity(self):
        with self.assertRaises(ValueError):
            require_native_profile({})


if __name__ == "__main__":
    unittest.main()
