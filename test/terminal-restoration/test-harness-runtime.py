#!/usr/bin/env python3
"""Failure-injection checks for runner boundaries, independent of VS Code."""
import importlib.util
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import unittest
import venv
import zipfile
from unittest.mock import patch

import harness_runtime as harness


def module(filename):
    spec = importlib.util.spec_from_file_location(filename.replace("-", "_"), Path(__file__).with_name(filename))
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


workspace = module("find-windows-workspace-state.py")
cdp = module("cdp_driver.py")
runner = module("run-restoration-matrix.py")
status_reader = module("harness-status.py")
transport = module("windows_transport.py")
client_logs = module("collect-harness-client-logs.py")


class HarnessTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.config = {"schema": 1, "release": "stable", "commit": "a" * 40,
            "source_repository": str(self.root), "required_commits": ["b" * 40],
            "node": "/bin/true", "extension_vsix": str(self.root / "extension.vsix"),
            "extension_sha256": "c" * 64, "lanes": {
                "local": {"client": "/app/code", "launcher": "/app/bin/code", "x11_python": "/bin/python3",
                          "display": ":2", "xauthority": "/test/.Xauthority", "window_title": "Code"},
                "windows-remote": {"host": "tester@windows", "key": "/test/private-key",
                    "python": "C:/tools/python.exe", "app": "C:/app/Code - OSS.exe",
                    "state_root": "C:/test-root", "staging_root": "C:/runs",
                    "server_install_root": "/server", "server_data_dir": "/server/.vscode-server",
                    "remote_extensions": "/extensions"}}}

    def tearDown(self):
        for path in self.root.rglob("*"):
            if path.is_symlink(): continue
            if path.is_dir(): path.chmod(0o755)
            elif path.is_file(): path.chmod(0o644)
        self.tmp.cleanup()

    def load(self):
        path = self.root / "config.json"
        harness.write_json(path, self.config)
        return harness.load_config(path)

    def test_complete_manifest(self):
        self.assertEqual(self.load()["commit"], "a" * 40)

    def test_config_preserves_virtualenv_executable_identity(self):
        virtualenv = self.root / "x11-venv"
        venv.EnvBuilder(with_pip=False, symlinks=True).create(virtualenv)
        python = virtualenv / "bin/python"
        self.config["lanes"]["local"]["x11_python"] = str(python)
        selected = self.load()["lanes"]["local"]["x11_python"]
        self.assertEqual(harness.command([selected, "-c", "import sys; print(sys.prefix)"]), str(virtualenv))

    def test_missing_or_unknown_config_fails(self):
        for action in ("missing", "typo"):
            config = dict(self.config)
            if action == "missing": del self.config["node"]
            else: self.config["nodee"] = self.config["node"]
            with self.assertRaises(harness.InfrastructureError): self.load()
            self.config = config

    def test_short_commit_is_rejected(self):
        self.config["commit"] = "abcdef12345"
        with self.assertRaises(harness.InfrastructureError): self.load()

    def test_disabled_linux_remote_lane_rejected(self):
        self.config["lanes"]["linux-remote"] = {}
        with self.assertRaises(harness.InfrastructureError): self.load()

    def test_cmd_metacharacters_rejected(self):
        self.config["lanes"]["windows-remote"]["app"] = "C:/test&calc.exe"
        with self.assertRaises(harness.InfrastructureError): self.load()

    def test_adapter_cannot_omit_process_observer(self):
        env = harness.environment(self.load(), "windows-remote", "/frozen", self.root / "run")
        for operation, file in harness.HOOKS.items():
            self.assertEqual(env["VSCODE_EXTERNAL_" + operation], "/frozen/" + file)
        self.assertEqual(env["VSCODE_REMOTE_SERVER_COMMIT"], "a" * 40)

    def test_release_lines_share_adapter(self):
        first = harness.environment(self.load(), "windows-remote", "/frozen", self.root / "run")
        self.config["release"] = "insider"
        second = harness.environment(self.load(), "windows-remote", "/frozen", self.root / "run")
        self.assertEqual(first, second)

    def test_inherited_scenario_and_remote_settings_are_removed(self):
        with patch.dict(os.environ, {"VSCODE_TEST_MODE": "wrong", "VSCODE_EXTERNAL_KILL": "/bad",
                                    "VSCODE_IPC_HOOK_CLI": "/stale", "ELECTRON_RUN_AS_NODE": "1"}):
            env = harness.environment(self.load(), "local", "/frozen", self.root / "run")
        for key in ("VSCODE_TEST_MODE", "VSCODE_EXTERNAL_KILL", "VSCODE_IPC_HOOK_CLI", "ELECTRON_RUN_AS_NODE"):
            self.assertNotIn(key, env)

    def test_wrong_binary_identity_rejected(self):
        product = self.root / "product.json"
        harness.write_json(product, {"commit": "a" * 40, "quality": "stable"})
        with self.assertRaises(harness.InfrastructureError): harness.inspect_product(product, "b" * 40, "stable")
        with self.assertRaises(harness.InfrastructureError): harness.inspect_product(product, "a" * 40, "insider")

    def test_stable_client_without_quality_field_is_accepted(self):
        product = self.root / "product.json"
        harness.write_json(product, {"commit": "a" * 40})
        facts = harness.inspect_product(product, "a" * 40, "stable")
        self.assertEqual("stable", facts["quality"])
        with self.assertRaises(harness.InfrastructureError): harness.inspect_product(product, "a" * 40, "insider")

    def test_missing_executable_rejected(self):
        with self.assertRaises(harness.InfrastructureError): harness.require_file(self.root / "absent", executable=True)

    def test_snapshot_is_independent_and_tampering_detected(self):
        source = self.root / "source"
        source.mkdir()
        (source / "hook.py").write_text("print('old')\n")
        frozen = self.root / "frozen"
        hashes = harness.snapshot(source, frozen)
        (source / "hook.py").write_text("print('changed')\n")
        harness.verify_snapshot(frozen, hashes)
        (frozen / "hook.py").chmod(0o644)
        (frozen / "hook.py").write_text("print('tampered')\n")
        with self.assertRaises(harness.InfrastructureError): harness.verify_snapshot(frozen, hashes)

    def test_existing_snapshot_never_overwritten(self):
        with self.assertRaises(FileExistsError): harness.snapshot(self.root, self.root)

    def descriptor(self, key, uri):
        folder = self.root / key
        folder.mkdir()
        harness.write_json(folder / "workspace.json", {"folder": uri})
        (folder / "state.vscdb").touch()
        return folder / "state.vscdb"

    def test_workspace_lookup_does_not_substring_match_or_fall_back(self):
        self.descriptor("old", "vscode-remote://ssh-remote+host/work-old")
        with self.assertRaises(ValueError): workspace.locate(self.root, "/work")
        selected = self.descriptor("exact", "vscode-remote://ssh-remote+host/work")
        self.assertEqual(workspace.locate(self.root, "/work"), selected)

    def test_workspace_authority_and_uri_decoding(self):
        # VS Code serializes the Remote-SSH '+' in the URI authority as %2B.
        # The requested URI is constructed with the ordinary authority.
        selected = self.descriptor("one", "vscode-remote://ssh-remote%2Bhost/a%20b")
        self.descriptor("two", "vscode-remote://ssh-remote+other/a%20b")
        self.assertEqual(workspace.locate(self.root, "vscode-remote://ssh-remote+host/a b"), selected)
        with self.assertRaises(ValueError): workspace.locate(self.root, "/a b")

    def test_save_workspace_file_exact_match(self):
        folder = self.root / "saved"
        folder.mkdir()
        harness.write_json(folder / "workspace.json", {"workspace": "vscode-remote://ssh-remote+host/x/test.code-workspace"})
        (folder / "state.vscdb").touch()
        self.assertEqual(workspace.locate(self.root, "/x/test.code-workspace"), folder / "state.vscdb")

    def test_cdp_eof_fails_without_spin(self):
        client, peer = socket.socketpair()
        ws = cdp.WS.__new__(cdp.WS)
        ws.s = client
        peer.close()
        try:
            with self.assertRaises(ConnectionError): ws._exact(2)
        finally:
            client.close()

    def test_command_uses_explicit_working_directory(self):
        out = harness.command([sys.executable, "-c", "import os; print(os.getcwd())"], cwd=self.root)
        self.assertEqual(out, str(self.root))

    def test_failed_child_never_recorded_as_pass(self):
        journal = harness.Journal(self.root)
        status = runner.run_stage("fake-case", [sys.executable, "-c", "raise SystemExit(7)"],
                                  os.environ.copy(), self.root, journal, timeout=5)
        self.assertEqual(status, 7)
        self.assertEqual(harness.read_json(self.root / "status.json")["status"], "unresolved_failure")

    def test_observation_failure_retains_infrastructure_status(self):
        code = runner.run_stage("lost-observer", [sys.executable, "-c", "raise SystemExit(2)"],
                                os.environ.copy(), self.root, harness.Journal(self.root), timeout=5)
        self.assertEqual((code, harness.read_json(self.root / "status.json")["status"]),
                         (2, "infrastructure_failure"))

    def test_focused_dispatch_cannot_report_full_acceptance_or_skip_unknown_case(self):
        scripts = Path(__file__).parent
        for name, code in (("native-drag-location-race", 0), ("typo-case", 2)):
            root = self.root / name
            env = {**os.environ, "XDG_RUNTIME_DIR": str(self.root), "VSCODE_BINARY": "/bin/true",
                   "VSCODE_NATIVE_STRESS_SCRIPT": "/bin/true", "VSCODE_TS_STRESS_SCRIPT": "/bin/true",
                   "VSCODE_COMPREHENSIVE_STRESS_BASE": str(root), "VSCODE_MATRIX_CASE_FILTER": name}
            result = subprocess.run(["bash", str(scripts / "comprehensive-restoration-stress.sh")], env=env,
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, code, result.stdout + result.stderr)
            self.assertNotIn("all comprehensive restoration stress cases passed", result.stdout)
            if code == 0:
                self.assertIn("1 focused cases passed", result.stdout)

    def test_failure_collection_is_scoped_bounded_and_redacts_credentials(self):
        session = self.root / "logs" / "one"; session.mkdir(parents=True)
        (session / "1-Remote - SSH.log").write_text("connectionToken==secret==\n" + "progress\n" * 10)
        (session / "renderer.log").write_text("trace unneeded\nerror resolver stopped\n")
        (session / "unrelated.log").write_text("must not collect")
        result = client_logs.collect(self.root)
        self.assertEqual(set(result), {"one/1-Remote - SSH.log", "one/renderer.log"})
        self.assertEqual(result["one/renderer.log"], ["error resolver stopped"])
        self.assertNotIn("secret", json.dumps(result))

    def test_build_stage_uses_source_cwd_not_log_directory(self):
        source = self.root / "source"
        source.mkdir()
        (source / "input.txt").write_text("found source")
        status = runner.run_stage("build", [sys.executable, "-c", "print(open('input.txt').read())"],
                                  os.environ.copy(), self.root, harness.Journal(self.root), timeout=5, cwd=source)
        self.assertEqual(status, 0)
        self.assertEqual((self.root / "build.log").read_text().strip(), "found source")

    def test_real_existing_matrix_lock_blocks_new_controller(self):
        with patch.dict(os.environ, {"XDG_RUNTIME_DIR": str(self.root)}):
            lock = harness.acquire_lock()
            try:
                with self.assertRaises(harness.InfrastructureError): harness.acquire_lock()
            finally: lock.close()

    def test_status_rejects_reused_pid(self):
        harness.write_json(self.root / "status.json", {"status": "running", "controller_pid": os.getpid(),
                                                      "controller_start_ticks": "not-this-process"})
        self.assertEqual(status_reader.inspect(self.root)["observed_status"], "stopped_without_final_result")

    def test_status_reports_actual_live_controller(self):
        harness.Journal(self.root).record("smoke", "running")
        self.assertTrue(status_reader.inspect(self.root)["controller_alive"])

    def test_windows_transport_quotes_space_paths_once(self):
        text = transport.remote_command(["C:/Python Tools/python.exe", "C:/Harness Files/launch.py",
                                         "--app", "C:/VS Code/Code - OSS.exe"])
        self.assertEqual(text, '"C:/Python Tools/python.exe" "C:/Harness Files/launch.py" --app "C:/VS Code/Code - OSS.exe"')

    def test_powershell_allows_frozen_scripts_in_this_process_only(self):
        with patch.object(harness, "command", return_value="ok") as invoke:
            harness.powershell(self.config["lanes"]["windows-remote"], "& 'C:/run/check.ps1'")
        args = invoke.call_args.args[0]
        self.assertIn("-ExecutionPolicy", args)
        self.assertEqual(args[args.index("-ExecutionPolicy") + 1], "Bypass")
        self.assertNotIn("Set-ExecutionPolicy", args)

    def test_missing_hook_fails_preflight(self):
        with self.assertRaises(harness.InfrastructureError): harness.validate_scripts(self.root)

    def test_installed_extension_same_version_wrong_code_is_rejected(self):
        vsix = self.root / "extension.vsix"
        package = {"publisher": "test", "name": "term", "version": "1.0.0", "main": "./dist/main.js"}
        with zipfile.ZipFile(vsix, "w") as archive:
            archive.writestr("extension/package.json", json.dumps(package))
            archive.writestr("extension/dist/main.js", "correct()")
        installed = self.root / "extensions/test.term-1.0.0"
        (installed / "dist").mkdir(parents=True)
        harness.write_json(installed / "package.json", package)
        (installed / "dist/main.js").write_text("wrong()")
        expected = harness.extension_identity(vsix)
        with self.assertRaises(harness.InfrastructureError): harness.verify_installed_extension(installed.parent, expected)
        (installed / "dist/main.js").write_text("correct()")
        harness.verify_installed_extension(installed.parent, expected)

    def test_missing_fix_ancestor_is_rejected_against_real_git_history(self):
        repo = self.root / "repo"
        repo.mkdir()
        git = ["git", "-C", str(repo)]
        harness.command([*git, "init", "-q"])
        commit_cmd = [*git, "-c", "user.name=Harness Test", "-c", "user.email=harness@example.invalid",
                      "commit", "--allow-empty", "-qm"]
        harness.command([*commit_cmd, "base"])
        base = harness.command([*git, "rev-parse", "HEAD"])
        harness.command([*commit_cmd, "expected fix"])
        fix = harness.command([*git, "rev-parse", "HEAD"])
        harness.command([*git, "checkout", "--detach", base])
        harness.command([*commit_cmd, "incomplete integration"])
        candidate = harness.command([*git, "rev-parse", "HEAD"])
        self.config.update(source_repository=str(repo), commit=candidate, required_commits=[fix])
        with patch.object(harness, "validate_scripts"), patch.object(harness.shutil, "which", return_value="/bin/true"):
            with self.assertRaisesRegex(harness.InfrastructureError, "merge-base"):
                harness.preflight(self.config, "local", self.root)

    def test_dispatcher_can_share_controller_lock_without_releasing_it(self):
        with patch.dict(os.environ, {"XDG_RUNTIME_DIR": str(self.root)}):
            lock = harness.acquire_lock()
            try:
                # Same fd handoff as the real matrix; the case child closes 9.
                code = r'old=$1; exec 9<&"$old"; if [[ $old != 9 ]]; then exec {old}<&-; fi; flock -n 9; bash -c "test ! -e /proc/\$\$/fd/9" 9>&-'
                subprocess.run(["bash", "-c", code, "test", str(lock.fileno())], check=True, pass_fds=(lock.fileno(),))
                with self.assertRaises(harness.InfrastructureError): harness.acquire_lock()
            finally: lock.close()


if __name__ == "__main__":
    unittest.main()
