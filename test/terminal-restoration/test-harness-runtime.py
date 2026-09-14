#!/usr/bin/env python3
"""Failure-injection checks for runner boundaries, independent of VS Code."""
import importlib.util
import base64
import gzip
import io
import re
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
from unittest.mock import Mock, patch

import harness_runtime as harness
from windows_profile_settings import case_settings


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
builder = module("run-vscode-build.py")


class HarnessTests(unittest.TestCase):
    def test_native_scope_does_not_require_terminal_sessions(self):
        for mode, cases, kind, expected in (
            ('full', (), None, True), ('preflight', (), None, True),
            ('smoke', (), None, False), ('operator', (), None, False),
            ('operator', (), 'terminal-sessions', True),
            ('focused', ('native-contributed-profile-focus',), None, False),
            ('focused', ('native-pseudoterminal-disposal',), None, False),
            ('focused', ('native-cursor-tab-list',), None, False),
            ('focused', ('packaged-server-create-process', 'native-hidden-tmux-client'), None, False),
            ('focused', ('native-hidden-tmux-client', 'terminal-sessions-hard-evolving'), None, True),
            ('focused', ('unknown-case',), None, True),
        ):
            with self.subTest(mode=mode, cases=cases, kind=kind):
                self.assertEqual(runner.requires_terminal_sessions(mode, cases, kind), expected)

    def test_native_adapters_do_not_export_extension_payload(self):
        for lane in ('local', 'windows-remote'):
            env = harness.environment(self.config, lane, self.root, self.root / 'native', require_terminal_sessions=False)
            self.assertNotIn('VSCODE_TEST_EXTENSION_VSIX', env)
            self.assertIn('VSCODE_TEST_EXTENSION_VSIX', harness.environment(self.config, lane, self.root, self.root / 'full'))

    def test_native_preflight_skips_nonexistent_extension_payload(self):
        def command(args, **kwargs):
            if args[-1] == '--version': return 'v24.18.0'
            if str(args[-1]).endswith(':.nvmrc'): return '24.18.0'
            if str(args[-1]).endswith(':package.json'): return '{"version":"1.135.0"}'
            return ''
        def require_file(path, **kwargs):
            if str(path) == self.config['extension_vsix']:
                raise AssertionError('native preflight inspected Terminal Sessions')
        self.config['lanes']['local']['client'] = str(self.root / 'absent/code')
        with patch.object(harness, 'validate_scripts'), patch.object(harness.shutil, 'which', return_value='/bin/true'), \
             patch.object(harness, 'command', side_effect=command), patch.object(harness, 'require_file', side_effect=require_file), \
             patch.object(harness, 'extension_identity', side_effect=AssertionError('unexpected VSIX read')), \
             patch.object(harness.os, 'getuid', return_value=987654321):
            with self.assertRaisesRegex(harness.InfrastructureError, 'Local desktop package is incomplete'):
                harness.preflight(self.config, 'local', self.root, require_terminal_sessions=False)

    def test_native_run_does_not_snapshot_missing_extension_payload(self):
        self.load()
        root = self.root / 'native-no-session-payload'
        args = ['run-restoration-matrix.py', str(self.root / 'config.json'), '--lane', 'local',
                '--mode', 'focused', '--case', 'native-hidden-tmux-client', '--run-root', str(root)]
        lock = Mock(); lock.fileno.return_value = 77
        with patch.object(sys, 'argv', args), patch.object(runner, 'acquire_lock', return_value=lock), \
             patch.object(runner, 'preflight', return_value={}) as preflight, \
             patch.object(runner, 'snapshot', return_value={}), patch.object(runner, 'verify_snapshot'), \
             patch.object(runner, 'run_stage', return_value=0), \
             patch.object(runner.shutil, 'copy2', side_effect=AssertionError('native run copied Terminal Sessions')):
            self.assertEqual(runner.main(), 0)
        self.assertFalse(preflight.call_args.kwargs['require_terminal_sessions'])
        self.assertFalse((root / 'extension.vsix').exists())
        self.assertNotIn('VSCODE_TEST_EXTENSION_VSIX', harness.read_json(root / 'adapter.json'))
        self.assertFalse(harness.read_json(root / 'status.json')['acceptance_passed'])

    def test_contributed_profile_fixture_requires_pinned_identity_input(self):
        self.config['contributed_profile_fixture'] = {'vsix': '/tmp/profile.vsix', 'sha256': 'a' * 64}
        config = self.load()
        env = harness.environment(config, 'local', self.root, self.root / 'run')
        self.assertEqual(env['VSCODE_CONTRIBUTED_PROFILE_FIXTURE'], '/tmp/profile.vsix')
        self.config['contributed_profile_fixture']['sha256'] = 'unpinned'
        with self.assertRaisesRegex(harness.InfrastructureError, 'contributed_profile_fixture'):
            self.load()

    def test_disposal_fixture_requires_pinned_identity_input(self):
        self.config['disposal_fixture'] = {'vsix': '/tmp/disposal.vsix', 'sha256': 'a' * 64}
        config = self.load()
        env = harness.environment(config, 'local', self.root, self.root / 'run')
        self.assertEqual(env['VSCODE_DISPOSAL_FIXTURE'], '/tmp/disposal.vsix')
        self.config['disposal_fixture']['sha256'] = 'unpinned'
        with self.assertRaisesRegex(harness.InfrastructureError, 'disposal_fixture'):
            self.load()

    def test_explicit_electron_typings_cache_prepares_missing_declarations_idempotently(self):
        source = self.root / 'source'
        checksums = source / 'build/checksums/electron.txt'
        checksums.parent.mkdir(parents=True)
        donor = self.root / 'cached-electron.d.ts'
        donor.write_text('pinned Electron declarations')
        checksums.write_text(harness.digest(donor) + ' *electron.d.ts\n')
        first = builder.prepare_electron_typings(source, donor)
        target = source / '.build/typings/electron.d.ts'
        self.assertEqual(target.read_bytes(), donor.read_bytes())
        self.assertEqual((first['copied'], first['sha256']), (True, harness.digest(donor)))
        before = target.stat().st_mtime_ns
        self.assertFalse(builder.prepare_electron_typings(source, donor)['copied'])
        self.assertEqual(target.stat().st_mtime_ns, before)

    def test_electron_typings_cache_rejects_wrong_donor_and_preserves_existing_content(self):
        source = self.root / 'source'
        checksums = source / 'build/checksums/electron.txt'
        checksums.parent.mkdir(parents=True)
        donor = self.root / 'cached-electron.d.ts'
        donor.write_text('pinned')
        checksums.write_text(harness.digest(donor) + ' *electron.d.ts\n')
        donor.write_text('other Electron release')
        with self.assertRaisesRegex(harness.InfrastructureError, 'cached Electron typings'):
            builder.prepare_electron_typings(source, donor)
        target = source / '.build/typings/electron.d.ts'
        self.assertFalse(target.exists())
        donor.write_text('pinned')
        target.parent.mkdir(parents=True)
        target.write_text('preserve this unexpected content')
        with self.assertRaisesRegex(harness.InfrastructureError, 'existing Electron typings'):
            builder.prepare_electron_typings(source, donor)
        self.assertEqual(target.read_text(), 'preserve this unexpected content')

    def test_electron_typings_cache_cannot_write_through_symlinked_output(self):
        source = self.root / 'source'
        checksums = source / 'build/checksums/electron.txt'
        checksums.parent.mkdir(parents=True)
        donor = self.root / 'cached-electron.d.ts'
        donor.write_text('pinned')
        checksums.write_text(harness.digest(donor) + ' *electron.d.ts\n')
        outside = self.root / 'outside'
        outside.mkdir()
        (source / '.build').symlink_to(outside, target_is_directory=True)
        with self.assertRaisesRegex(harness.InfrastructureError, 'physical source tree'):
            builder.prepare_electron_typings(source, donor)
        self.assertEqual(list(outside.iterdir()), [])

    def test_electron_typings_use_pinned_release_asset_not_node_headers(self):
        for version in ('42.8.1', '42.10.0'):
            self.assertEqual(builder.electron_typings_url(version),
                             f'https://github.com/electron/electron/releases/download/v{version}/electron.d.ts')
        for invalid in ('../latest', '', '42.8.1/other'):
            with self.assertRaises(harness.InfrastructureError):
                builder.electron_typings_url(invalid)

    def test_stage_cleanup_escalates_only_its_direct_child_and_preserves_interruption(self):
        child = Mock(pid=987654321)
        child.poll.return_value = None
        child.wait.side_effect = [runner.RunInterrupted(15), subprocess.TimeoutExpired('fixture', 5), 0]
        with patch.object(runner.subprocess, 'Popen', return_value=child), patch.object(runner, 'terminate_owned'):
            with self.assertRaises(runner.RunInterrupted):
                runner.run_stage('fixture', ['fixture'], {}, self.root, harness.Journal(self.root), timeout=1)
        child.terminate.assert_called_once_with()
        child.kill.assert_called_once_with()

    def test_unreapable_direct_child_is_a_reportable_infrastructure_failure(self):
        child = Mock(pid=987654321)
        child.poll.return_value = None
        child.wait.side_effect = [runner.RunInterrupted(15), subprocess.TimeoutExpired('fixture', 5),
                                 subprocess.TimeoutExpired('fixture', 5)]
        with patch.object(runner.subprocess, 'Popen', return_value=child), patch.object(runner, 'terminate_owned'):
            with self.assertRaisesRegex(harness.InfrastructureError, 'directly owned fixture child'):
                runner.run_stage('fixture', ['fixture'], {}, self.root, harness.Journal(self.root), timeout=1)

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

    def test_manifest_accepts_only_explicit_inactive_cache_paths(self):
        self.config['inactive_build_cache_sources'] = ['/cache/candidate/src']
        self.assertEqual(self.load()['inactive_build_cache_sources'], ['/cache/candidate/src'])
        for invalid in ('/cache/src', [None], ['relative/src'], ['/'], ['/cache/../src']):
            with self.subTest(value=invalid):
                self.config['inactive_build_cache_sources'] = invalid
                with self.assertRaises(harness.InfrastructureError):
                    self.load()

    def test_explicit_packaged_server_probe_is_forwarded_to_both_lanes(self):
        self.config['server_probe'] = {'root': '/server/exact-commit', 'transport_source_repository': '/compiled/transport'}
        config = self.load()
        for lane in ('local', 'windows-remote'):
            env = harness.environment(config, lane, self.root, self.root / 'run')
            self.assertEqual(env['VSCODE_PACKAGED_SERVER_ROOT'], '/server/exact-commit')
            self.assertEqual(env['VSCODE_PACKAGED_SERVER_SOURCE_REPO'], '/compiled/transport')
        self.config['server_probe']['typo'] = 'rejected'
        with self.assertRaises(harness.InfrastructureError): self.load()

    def test_full_run_cannot_silently_skip_packaged_server_gate(self):
        self.load()
        root = self.root / 'full-without-server'
        with patch.object(sys, 'argv', ['run-restoration-matrix.py', str(self.root / 'config.json'),
                                      '--lane', 'local', '--mode', 'full', '--run-root', str(root)]):
            self.assertEqual(runner.main(), 2)
        final = harness.read_json(root / 'status.json')
        self.assertIn('requires server_probe', final['detail'])
        self.assertFalse(final['acceptance_passed'])

    def test_full_and_focused_profile_coverage_require_minimal_fixture(self):
        self.config['server_probe'] = {'root': '/server/exact-commit', 'transport_source_repository': '/compiled/transport'}
        self.load()
        for mode in ('full', 'focused'):
            root = self.root / ('missing-profile-' + mode)
            arguments = ['run-restoration-matrix.py', str(self.root / 'config.json'),
                         '--lane', 'local', '--mode', mode, '--run-root', str(root)]
            if mode == 'focused':
                arguments += ['--case', 'native-contributed-profile-focus']
            with patch.object(sys, 'argv', arguments):
                self.assertEqual(runner.main(), 2)
            final = harness.read_json(root / 'status.json')
            self.assertIn('requires its pinned minimal fixture', final['detail'])
            self.assertFalse(final['acceptance_passed'])

    def test_unbranded_insiders_requires_pinned_source_version_evidence(self):
        product = self.root / 'product.json'
        harness.write_json(product, {'commit': self.config['commit'], 'version': '1.138.0'})
        with self.assertRaises(harness.InfrastructureError):
            harness.inspect_product(product, self.config['commit'], 'insider')
        with self.assertRaisesRegex(harness.InfrastructureError, 'source version'):
            harness.inspect_product(product, self.config['commit'], 'insider', source_version='1.137.0')
        facts = harness.inspect_product(product, self.config['commit'], 'insider', source_version='1.138.0')
        self.assertIsNone(facts['raw_quality'])
        self.assertEqual(facts['version'], '1.138.0')
        harness.write_json(product, {'commit': self.config['commit'], 'version': '1.138.0', 'quality': 'stable'})
        with self.assertRaisesRegex(harness.InfrastructureError, 'identity'):
            harness.inspect_product(product, self.config['commit'], 'insider', source_version='1.138.0')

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

    def test_source_diagnostic_guard_rejects_new_console_output_before_electron(self):
        facts = {'baseline': 'b' * 40, 'commit': 'a' * 40, 'files_checked': 1,
                 'violations': [{'file': 'src/test/fixture.test.ts', 'line': 12, 'method': 'log'}]}
        with patch.object(builder, 'command', return_value=json.dumps(facts)):
            with self.assertRaisesRegex(harness.InfrastructureError, 'assertion messages'):
                builder.validate_test_diagnostics(self.config, self.root)
        facts['violations'] = []
        with patch.object(builder, 'command', return_value=json.dumps(facts)):
            self.assertEqual(builder.validate_test_diagnostics(self.config, self.root), facts)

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


    def test_windows_runs_do_not_share_user_data(self):
        first = harness.environment(self.load(), "windows-remote", "/frozen", self.root / "one")
        second = harness.environment(self.load(), "windows-remote", "/frozen", self.root / "two")
        self.assertNotEqual(first["VSCODE_WINDOWS_USER_DATA"], second["VSCODE_WINDOWS_USER_DATA"])
        self.assertEqual("C:/test-root/runs/one/user-data", first["VSCODE_WINDOWS_USER_DATA"])

    def test_new_case_does_not_inherit_previous_terminal_profile(self):
        previous = {"remote.SSH.configFile": "C:/test/config", "terminal.integrated.defaultProfile.linux": "old",
                    "terminal.integrated.profiles.linux": {"old": {"path": "/bin/false"}}, "window.zoomLevel": 7}
        current = case_settings(previous, {"terminalSessions.sessionPrefix": "fixture"})
        self.assertEqual({"remote.SSH.configFile": "C:/test/config", "workbench.colorTheme": "Default Dark Modern",
                          "workbench.editor.titleScrollbarSizing": "large", "terminalSessions.sessionPrefix": "fixture"}, current)
        self.assertEqual("old", previous["terminal.integrated.defaultProfile.linux"])

    def test_explicit_case_settings_override_transport_baseline(self):
        current = case_settings({"remote.SSH.serverInstallPath": {"host": "/old"}},
                                {"remote.SSH.serverInstallPath": {"host": "/new"},
                                 "terminal.integrated.defaultProfile.linux": "Persistent Session"})
        self.assertEqual({"host": "/new"}, current["remote.SSH.serverInstallPath"])
        self.assertEqual("Persistent Session", current["terminal.integrated.defaultProfile.linux"])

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
        for extra in ({}, {"quality": None}, {"quality": "stable"}):
            harness.write_json(product, {"commit": "a" * 40, **extra})
            facts = harness.inspect_product(product, "a" * 40, "stable")
            self.assertEqual("stable", facts["quality"])
            with self.assertRaises(harness.InfrastructureError): harness.inspect_product(product, "b" * 40, "stable")
            with self.assertRaises(harness.InfrastructureError): harness.inspect_product(product, "a" * 40, "insider")
        for quality in ("", False, 0, "insider", "unknown"):
            harness.write_json(product, {"commit": "a" * 40, "quality": quality})
            with self.assertRaises(harness.InfrastructureError): harness.inspect_product(product, "a" * 40, "stable")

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


    def test_saved_remote_workspace_without_descriptor_uses_exact_windows_id(self):
        uri = ("vscode-remote://ssh-remote+archsurface-test/home/vscode-patch-agent/"
               "harness-isolation-insiders-windows-20260908-r1/matrix/"
               "native-save-workspace-mixed-close-reopen-state/workspace/save-workspace-mixed.code-workspace")
        folder = self.root / "1fed9dee43c3baa4da7ddc8f6103c8e0"
        folder.mkdir()
        (folder / "state.vscdb").touch()
        self.assertEqual(folder / "state.vscdb", workspace.locate(self.root, uri, platform="win32"))
        self.assertFalse((folder / "workspace.json").exists())

    def test_saved_remote_workspace_id_is_platform_specific(self):
        uri = "vscode-remote://ssh-remote+host/UPPER/one.code-workspace"
        self.assertNotEqual(workspace.saved_remote_workspace_id(uri, "win32"),
                            workspace.saved_remote_workspace_id(uri, "linux"))
        self.assertEqual(workspace.saved_remote_workspace_id(uri, "win32"),
                         workspace.saved_remote_workspace_id(uri.replace("+", "%2B"), "win32"))

    def test_missing_descriptor_never_selects_unrelated_database(self):
        self.descriptor("unrelated", "vscode-remote://ssh-remote+host/other.code-workspace")
        with self.assertRaises(ValueError):
            workspace.locate(self.root, "vscode-remote://ssh-remote+host/wanted.code-workspace", platform="win32")
        self.assertIsNone(workspace.saved_remote_workspace_id("/wanted.code-workspace", "win32"))
        self.assertIsNone(workspace.saved_remote_workspace_id("vscode-remote://ssh-remote+host/folder", "win32"))

    def test_id_fallback_rejects_conflicting_descriptor(self):
        uri = "vscode-remote://ssh-remote+host/wanted.code-workspace"
        folder = self.root / workspace.saved_remote_workspace_id(uri, "win32")
        folder.mkdir()
        (folder / "state.vscdb").touch()
        harness.write_json(folder / "workspace.json", {"workspace": "vscode-remote://ssh-remote+host/wrong.code-workspace"})
        with self.assertRaises(ValueError):
            workspace.locate(self.root, uri, platform="win32")


    def test_workspace_id_fallback_does_not_hide_ambiguous_identity(self):
        uri = "vscode-remote://ssh-remote+host/one.code-workspace"
        self.descriptor("with-meta", uri)
        folder = self.root / workspace.saved_remote_workspace_id(uri, "win32")
        folder.mkdir()
        (folder / "state.vscdb").touch()
        with self.assertRaises(ValueError):
            workspace.locate(self.root, uri, platform="win32")

    def test_descriptorless_snapshot_receipt_preserves_source_and_records_identity(self):
        import sqlite3
        uri = "vscode-remote://ssh-remote+host/one.code-workspace"
        folder = self.root / workspace.saved_remote_workspace_id(uri, "win32")
        folder.mkdir()
        database = folder / "state.vscdb"
        with sqlite3.connect(database) as db:
            db.execute("CREATE TABLE ItemTable (key TEXT, value TEXT)")
            db.execute("INSERT INTO ItemTable VALUES ('terminal-layout', 'original')")
        before = database.read_bytes()
        result = subprocess.run([sys.executable, str(Path(__file__).with_name("find-windows-workspace-state.py")),
                                 "--root", str(self.root), "--platform", "win32", "--snapshot", "--json", uri],
                                capture_output=True, text=True, check=True)
        receipt = json.loads(result.stdout)
        self.assertEqual((None, folder.name, uri, "win32"),
                         (receipt["descriptor"], receipt["workspaceId"], receipt["workspace"], receipt["platform"]))
        with sqlite3.connect(receipt["database"]) as db:
            self.assertEqual([("terminal-layout", "original")], db.execute("SELECT * FROM ItemTable").fetchall())
        self.assertEqual(before, database.read_bytes())
        self.assertFalse((folder / "workspace.json").exists())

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

    def test_cursor_case_is_mandatory_in_full_and_explicit_in_focused(self):
        for mode, cases, expected in (
            ('full', (), True), ('focused', ('native-cursor-tab-list',), True),
            ('focused', ('native-hidden-tmux-client',), False), ('smoke', (), False),
            ('operator', (), False), ('preflight', (), False),
        ):
            with self.subTest(mode=mode, cases=cases):
                self.assertEqual(runner.cursor_case_requested(mode, cases), expected)

    def test_cursor_outcome_distinguishes_product_and_input_failures(self):
        self.assertEqual(runner.cursor_result_status(0, {'status': 'passed'}), 0)
        self.assertEqual(runner.cursor_result_status(1, {'status': 'unresolved_failure', 'type': 'AssertionError'}), 1)
        self.assertEqual(runner.cursor_result_status(1, {'status': 'unresolved_failure', 'type': 'InfrastructureError'}), 2)
        for code, record in ((0, {}), (0, {'status': 'unresolved_failure'}), (1, {'status': 'passed'})):
            with self.subTest(code=code, record=record), self.assertRaises(harness.InfrastructureError):
                runner.cursor_result_status(code, record)

    def test_cursor_case_retains_full_facts_but_uses_native_only_adapter(self):
        scripts = self.root / 'frozen'
        scripts.mkdir()
        harness.write_json(self.root / 'preflight.json', {'terminal_sessions_required': True})
        native_facts = {'terminal_sessions_required': False, 'extension': None}
        with patch.object(runner, 'preflight', return_value=native_facts) as check, \
                patch.object(runner, 'run_stage', return_value=0) as stage:
            result = runner.run_native_cursor_case(self.config, 'local', scripts, self.root, harness.Journal(self.root))
        self.assertEqual(result, 0)
        check.assert_called_once_with(self.config, 'local', scripts, require_terminal_sessions=False)
        case_root = self.root / 'native-cursor-tab-list'
        self.assertEqual(harness.read_json(case_root / 'preflight.json'), native_facts)
        self.assertTrue(harness.read_json(self.root / 'preflight.json')['terminal_sessions_required'])
        env = stage.call_args.args[2]
        self.assertNotIn('VSCODE_TEST_EXTENSION_VSIX', env)
        self.assertEqual(env['VSCODE_TEST_MODE'], 'operator')
        self.assertEqual((case_root / 'harness').resolve(), scripts)

    def test_clean_operator_cannot_erase_regression_red(self):
        result = runner.run_stage('operator-red', [sys.executable, '-c', 'pass'],
                                  os.environ.copy(), self.root, harness.Journal(self.root), timeout=5,
                                  on_started=lambda child, env: 1)
        self.assertEqual(result, 1)
        self.assertEqual(harness.read_json(self.root / 'status.json')['status'], 'unresolved_failure')

    def test_operator_cleanup_failure_cannot_become_a_scenario_pass(self):
        result = runner.run_stage('operator-cleanup', [sys.executable, '-c', 'raise SystemExit(2)'],
                                  os.environ.copy(), self.root, harness.Journal(self.root), timeout=5,
                                  on_started=lambda child, env: 0)
        self.assertEqual(result, 2)
        self.assertEqual(harness.read_json(self.root / 'status.json')['status'], 'infrastructure_failure')

    def test_operator_callback_receives_owned_environment_and_reaps_on_failure(self):
        children = []
        def fail(child, env):
            children.append(child)
            self.assertIn(runner.OWNER_ENV, env)
            raise harness.InfrastructureError('deliberate callback failure')
        with self.assertRaisesRegex(harness.InfrastructureError, 'deliberate callback failure'):
            runner.run_stage('operator-callback', [sys.executable, '-c', 'import time; time.sleep(20)'],
                             os.environ.copy(), self.root, harness.Journal(self.root), timeout=5, on_started=fail)
        self.assertIsNotNone(children[0].poll())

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

    def test_client_logs_include_terminal_attachment_diagnostics_without_environment_dumps(self):
        session = self.root / 'logs' / '20260908T090000'
        session.mkdir(parents=True)
        attachment = '[warn] Attach to process failed for terminal {"id":41}'
        revival = '2026-09-08 09:00:01.123 [info] Revived process, old id workspace-41 -> new id 7'
        (session / 'terminal.log').write_text(attachment + '\n[trace] environment={"fixture":"error reconnect [warn]"}\n')
        (session / 'ptyhost.log').write_text(revival + '\n[warn] connectionToken=fixture-secret\n')
        self.assertEqual(client_logs.collect(self.root), {
            str(Path('20260908T090000/terminal.log')): [attachment],
            str(Path('20260908T090000/ptyhost.log')): [revival, '[credential-bearing log line omitted]'],
        })

    def test_client_logs_retain_actual_vscode_warning_prefix(self):
        session = self.root / 'logs' / '20260908T112334'
        session.mkdir(parents=True)
        # Prefix copied from the real local missing-PTY GUI probe. VS Code's
        # logger spells this severity "warning", not the earlier fixture's "warn".
        warning = '2026-09-08 11:23:36.183 [warning] [497fd58] Attach to process failed for terminal [{"id":1}]'
        (session / 'terminal.log').write_text(warning + '\n')
        self.assertEqual(client_logs.collect(self.root), {
            str(Path('20260908T112334/terminal.log')): [warning],
        })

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

    def test_long_powershell_payload_bypasses_windows_command_line_limit(self):
        code = "$value = 'Unicode: ∑';\n" + ('# padding\n' * 1500) + 'Write-Output $value'
        with patch.object(harness, 'command', return_value='Unicode: ∑') as invoke:
            result = harness.powershell(self.config['lanes']['windows-remote'], code, timeout=17)
        args = invoke.call_args.args[0]
        self.assertLess(len(' '.join(args)), 8000)
        loader = base64.b64decode(args[-1]).decode('utf-16le')
        compressed = re.search("FromBase64String\\('([A-Za-z0-9+/=]+)'\\)", loader).group(1)
        payload = gzip.decompress(base64.b64decode(compressed)).decode('utf-16le')
        self.assertIn(code, payload)
        self.assertIn('exit 1', payload)
        self.assertNotIn('input', invoke.call_args.kwargs)
        self.assertEqual(invoke.call_args.kwargs['timeout'], 17)
        self.assertEqual(result, 'Unicode: ∑')

    def test_short_powershell_payload_keeps_existing_inline_transport(self):
        with patch.object(harness, 'command', return_value='ok') as invoke:
            harness.powershell(self.config['lanes']['windows-remote'], "Write-Output 'ok'")
        self.assertNotIn('input', invoke.call_args.kwargs)

    def test_incompressible_powershell_payload_requires_explicit_file_transport(self):
        code = '# ' + base64.b64encode(os.urandom(12000)).decode()
        with patch.object(harness, 'command') as invoke:
            with self.assertRaisesRegex(harness.InfrastructureError, 'scoped .ps1 file'):
                harness.powershell(self.config['lanes']['windows-remote'], code)
        invoke.assert_not_called()

    def test_package_preflight_rejects_symlinked_root_dependencies(self):
        source = self.root / 'source'
        source.mkdir()
        cached = self.root / 'cache'
        cached.mkdir()
        (source / 'node_modules').symlink_to(cached, target_is_directory=True)
        with self.assertRaisesRegex(harness.InfrastructureError, 'materialized'):
            builder.validate_package_dependencies(self.config, source, 'vscode-linux-x64')

    def test_package_preflight_rejects_dependency_paths_outside_source(self):
        source = self.root / 'source'
        (source / 'node_modules').mkdir(parents=True)
        with patch.object(builder, 'command', return_value=json.dumps([str(self.root / 'outside/pkg')])):
            with self.assertRaisesRegex(harness.InfrastructureError, 'outside'):
                builder.validate_package_dependencies(self.config, source, 'vscode-linux-x64')

    def test_package_preflight_records_only_contained_dependency_paths(self):
        source = self.root / 'source'
        (source / 'node_modules').mkdir(parents=True)
        with patch.object(builder, 'command', return_value=json.dumps([str(source / 'node_modules/pkg')])):
            facts = builder.validate_package_dependencies(self.config, source, 'vscode-linux-x64')
        self.assertEqual(facts['dependency_count'], 1)

    def test_source_checks_do_not_require_materialized_package_dependencies(self):
        with patch.object(builder, 'command') as invoke:
            self.assertIsNone(builder.validate_package_dependencies(self.config, self.root, 'source-checks'))
        invoke.assert_not_called()

    def test_candidate_cache_release_never_follows_links_or_touches_neighbors(self):
        source = self.root / 'candidate/src'
        source.mkdir(parents=True)
        (source / 'input.txt').write_text('input')
        package = source.parent / 'VSCode-linux-x64'
        package.mkdir()
        (package / 'output.txt').write_text('output')
        outside = self.root / 'unrelated'
        outside.mkdir()
        (outside / 'private.txt').write_text('untouched')
        (source / 'linked-directory').symlink_to(outside, target_is_directory=True)
        (source / 'linked-file').symlink_to(outside / 'private.txt')
        advised = []
        with patch.object(builder.os, 'posix_fadvise', side_effect=lambda fd, *_: advised.append(os.readlink(f'/proc/self/fd/{fd}'))):
            facts = builder.release_candidate_file_cache(source)
        self.assertCountEqual(advised, [str(source / 'input.txt'), str(package / 'output.txt')])
        self.assertEqual(facts['files_advised'], 2)
        self.assertTrue((outside / 'private.txt').is_file())

    def test_candidate_cache_release_is_bounded(self):
        source = self.root / 'src'
        source.mkdir()
        (source / 'input.txt').write_text('input')
        with patch.object(builder.time, 'monotonic', side_effect=[0, 61]):
            facts = builder.release_candidate_file_cache(source, timeout=60)
        self.assertTrue(facts['deadline_reached'])
        self.assertEqual(facts['files_advised'], 0)

    def prepare_dependency_cache_fixture(self):
        source, donor = self.root / 'candidate/src', self.root / 'donor/src'
        for path in (source, donor):
            for name in ('.nvmrc', '.npmrc', 'package.json', 'package-lock.json',
                         'build/package.json', 'build/package-lock.json',
                         'remote/package.json', 'remote/package-lock.json'):
                target = path / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text('identical pinned input')
        return source, donor

    def test_cache_release_includes_explicit_dependency_donor_not_its_product_or_sources(self):
        source, donor = self.prepare_dependency_cache_fixture()
        dependency = donor / 'node_modules/pkg/runtime.js'
        dependency.parent.mkdir(parents=True)
        dependency.write_text('runtime')
        (donor / 'source.txt').write_text('source')
        product = donor.parent / 'VSCode-linux-x64/control'
        product.parent.mkdir()
        product.write_text('control')
        advised = []
        with patch.object(builder.os, 'posix_fadvise', side_effect=lambda fd, *_: advised.append(os.readlink(f'/proc/self/fd/{fd}'))):
            facts = builder.release_candidate_file_cache(source, cache_sources=[donor])
        self.assertIn(str(dependency), advised)
        self.assertNotIn(str(donor / 'source.txt'), advised)
        self.assertNotIn(str(product), advised)
        self.assertEqual(facts['cache_sources'], [str(donor)])

    def test_source_links_require_exact_declared_dependency_donor(self):
        source, donor = self.prepare_dependency_cache_fixture()
        for name in ('node_modules', 'build/node_modules'):
            (donor / name).mkdir()
            (source / name).symlink_to(donor / name, target_is_directory=True)
        with self.assertRaisesRegex(harness.InfrastructureError, 'must be declared'):
            builder.validate_linked_dependency_caches(source, [])
        self.assertEqual(builder.validate_linked_dependency_caches(source, [str(donor)]), {
            name: str(donor / name) for name in ('node_modules', 'build/node_modules')})
        (source / 'remote/node_modules').symlink_to(donor / 'node_modules', target_is_directory=True)
        with self.assertRaisesRegex(harness.InfrastructureError, 'must be declared'):
            builder.validate_linked_dependency_caches(source, [str(donor)])

    def test_cache_release_rejects_dependency_mismatch_before_any_advice(self):
        source, donor = self.prepare_dependency_cache_fixture()
        (donor / 'remote/package-lock.json').write_text('different dependencies')
        with patch.object(builder.os, 'posix_fadvise') as advise:
            with self.assertRaisesRegex(harness.InfrastructureError, 'cache dependency inputs differ'):
                builder.release_candidate_file_cache(source, cache_sources=[donor])
        advise.assert_not_called()

    def test_cache_release_rejects_broad_or_symlinked_donor(self):
        source, donor = self.prepare_dependency_cache_fixture()
        link = self.root / 'linked/src'
        link.parent.mkdir()
        link.symlink_to(donor, target_is_directory=True)
        for invalid in (Path('/'), Path.home(), donor.parent, link):
            with self.subTest(path=invalid), patch.object(builder.os, 'posix_fadvise') as advise:
                with self.assertRaisesRegex(harness.InfrastructureError, 'explicit physical src'):
                    builder.release_candidate_file_cache(source, cache_sources=[invalid])
                advise.assert_not_called()

    def test_server_packaging_uses_modern_bundle_then_ci_packaging(self):
        commands = builder.package_build_commands(self.config, self.root, 'vscode-reh-linux-x64')
        names = [name for name, _ in commands]
        self.assertLess(names.index('server-extensions'), names.index('server-copilot'))
        self.assertLess(names.index('server-copilot'), names.index('server-bundle'))
        bundle = dict(commands)['server-bundle']
        self.assertIn(str(self.root / 'build/next/index.ts'), bundle)
        self.assertEqual(bundle[bundle.index('--target') + 1], 'server')
        self.assertIn('--nls', bundle)
        self.assertIn('--minify', bundle)
        self.assertIn('--mangle-privates', bundle)
        self.assertEqual(commands[-1][1][-1], 'vscode-reh-linux-x64-min-ci')
        self.assertFalse(any(args[-1] == 'vscode-reh-linux-x64' for _, args in commands))

    def test_desktop_packaging_keeps_its_qualified_task(self):
        self.assertEqual(builder.package_build_commands(self.config, self.root, 'vscode-linux-x64'),
                         [('build', [self.config['node'], str(self.root / 'node_modules/gulp/bin/gulp.js'), 'vscode-linux-x64'])])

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

    def test_remote_provision_uses_frozen_vsix_then_verifies_installed_code(self):
        data = self.root / 'remote-data'
        target = data / 'bin' / self.config['commit']
        (target / 'bin').mkdir(parents=True)
        harness.write_json(target / 'product.json', {'serverApplicationName': 'server-cli'})
        cli = target / 'bin/server-cli'
        cli.write_text('#!/usr/bin/env bash\nexit 0\n')
        cli.chmod(0o755)
        frozen = self.root / 'frozen.vsix'
        frozen.write_bytes(b'frozen-input')
        self.config['lanes']['windows-remote']['server_data_dir'] = str(data)
        expected = {'id': 'codex-local.terminal-sessions-native-first', 'version': '0.22.2', 'main': 'extension.js'}
        with patch.object(harness, 'command', return_value='') as command, \
                patch.object(harness, 'verify_installed_extension') as verify:
            result = harness.provision_terminal_sessions(self.config, 'windows-remote', frozen, expected)
        command.assert_called_once_with([str(cli), '--server-data-dir', str(data),
                                         '--extensions-dir', str(data / 'extensions'),
                                         '--install-extension', str(frozen), '--force'], timeout=120)
        verify.assert_called_once_with(data / 'extensions', expected)
        self.assertEqual(result['vsix_sha256'], harness.digest(frozen))

    def test_local_provision_does_not_mutate_or_call_server_cli(self):
        with patch.object(harness, 'command') as command:
            self.assertIsNone(harness.provision_terminal_sessions(self.config, 'local', self.root / 'none', {}))
        command.assert_not_called()

    def test_terminal_sessions_operator_provisions_frozen_vsix_after_readonly_preflight(self):
        self.load()
        vsix = self.root / 'extension.vsix'
        vsix.write_bytes(b'fixture')
        self.config['extension_vsix'] = str(vsix)
        run_root = self.root / 'operator-provision'
        lock = Mock(); lock.fileno.return_value = 77
        facts = {'extension': {'id': 'codex-local.terminal-sessions-native-first', 'version': '0.22.2'}}
        generated_env = harness.environment(self.config, 'windows-remote', self.root, run_root,
                                            require_terminal_sessions=True)
        with patch.object(sys, 'argv', ['runner', 'manifest', '--lane', 'windows-remote', '--mode', 'operator',
                                       '--operator-kind', 'terminal-sessions', '--run-root', str(run_root)]), \
                patch.object(runner, 'load_config', return_value=self.config), \
                patch.object(runner, 'acquire_lock', return_value=lock), \
                patch.object(runner, 'preflight', return_value=facts), \
                patch.object(runner, 'snapshot', return_value={}), patch.object(runner, 'verify_snapshot'), \
                patch.object(runner, 'environment', return_value=generated_env), \
                patch.object(runner, 'verify_windows'), \
                patch.object(runner, 'windows_snapshot'), \
                patch.object(runner, 'cleanup_windows'), \
                patch.object(runner, 'provision_terminal_sessions', return_value={'id': facts['extension']['id']}) as provision, \
                patch.object(runner, 'run_stage', return_value=0):
            self.assertEqual(runner.main(), 0)
        provision.assert_called_once_with(self.config, 'windows-remote', str(run_root / 'extension.vsix'), facts['extension'])
        self.assertEqual(harness.read_json(run_root / 'terminal-sessions-provision.json')['id'], facts['extension']['id'])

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

    def test_windows_cleanup_attempts_both_tasks_after_stop_and_task_errors(self):
        env = {'VSCODE_EXTERNAL_KILL': '/test/stop', 'VSCODE_WINDOWS_LAUNCH_TASK': 'run-launch',
               'VSCODE_WINDOWS_INPUT_TASK': 'run-input'}
        with patch.object(runner, 'command', side_effect=harness.InfrastructureError('stop failed')), \
             patch.object(runner, 'powershell', side_effect=[harness.InfrastructureError('task failed'), '']) as ps:
            with self.assertRaisesRegex(harness.InfrastructureError, 'stop failed.*task failed'):
                runner.cleanup_windows(self.config, env, True)
        self.assertEqual(ps.call_count, 2)
        self.assertIn('run-input', ps.call_args_list[1].args[1])

    def build_fixture(self, *, server=False):
        source = self.root / 'src'
        source.mkdir()
        harness.write_json(source / 'package.json', {'version': '1.135.0'})
        output = self.root / ('vscode-reh-linux-x64' if server else 'VSCode-linux-x64')
        product = output / ('product.json' if server else 'resources/app/product.json')
        product.parent.mkdir(parents=True)
        harness.write_json(product, {'commit': self.config['commit'], 'version': '1.135.0',
                                     'serverApplicationName': 'code-server'})
        paths = (['node', 'bin/code-server', 'out/server-main.js', 'out/vs/platform/terminal/node/ptyHostMain.js'] if server
                 else ['code-oss', 'bin/code-oss', 'resources/app/out/vs/workbench/workbench.desktop.main.js'])
        for name in paths:
            path = output / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('fixture\n')
            path.chmod(0o755)
        self.config['lanes']['local']['client'] = str(output / 'code-oss')
        return source, output, product

    def test_build_output_requires_actual_payload_and_correct_identity(self):
        source, output, product = self.build_fixture()
        facts = builder.validate_build_output(self.config, source, 'vscode-linux-x64')
        self.assertEqual(facts['product']['commit'], self.config['commit'])
        self.assertEqual(facts['sha256']['code-oss'], harness.digest(output / 'code-oss'))
        harness.write_json(product, {'commit': 'f' * 40, 'quality': 'stable'})
        with self.assertRaisesRegex(harness.InfrastructureError, 'Wrong client/server identity'):
            builder.validate_build_output(self.config, source, 'vscode-linux-x64')
        harness.write_json(product, {'commit': self.config['commit'], 'version': '1.135.0'})
        (output / 'code-oss').unlink()
        with self.assertRaisesRegex(harness.InfrastructureError, 'Missing executable'):
            builder.validate_build_output(self.config, source, 'vscode-linux-x64')

    def test_build_output_must_match_manifest_directory(self):
        source, _, _ = self.build_fixture()
        self.config['lanes']['local']['client'] = '/different/code-oss'
        with self.assertRaisesRegex(harness.InfrastructureError, 'not the configured'):
            builder.validate_build_output(self.config, source, 'vscode-linux-x64')

    def test_server_build_output_requires_pty_host(self):
        source, output, _ = self.build_fixture(server=True)
        builder.validate_build_output(self.config, source, 'vscode-reh-linux-x64')
        (output / 'out/vs/platform/terminal/node/ptyHostMain.js').unlink()
        with self.assertRaisesRegex(harness.InfrastructureError, 'ptyHostMain'):
            builder.validate_build_output(self.config, source, 'vscode-reh-linux-x64')

    def test_server_cli_uses_product_name_instead_of_stable_name(self):
        _, output, _ = self.build_fixture(server=True)
        product = harness.read_json(output / 'product.json')
        product['serverApplicationName'] = 'code-server-insiders'
        harness.write_json(output / 'product.json', product)
        (output / 'bin/code-server').rename(output / 'bin/code-server-oss')
        (output / 'bin/code-server-insiders').symlink_to('code-server-oss')
        builder.validate_build_output(self.config, self.root / 'src', 'vscode-reh-linux-x64')
        self.assertEqual(harness.server_cli(output), output / 'bin/code-server-insiders')

    def test_server_cli_rejects_missing_declared_name_without_fallback(self):
        _, output, _ = self.build_fixture(server=True)
        product = harness.read_json(output / 'product.json')
        product['serverApplicationName'] = 'code-server-insiders'
        harness.write_json(output / 'product.json', product)
        with self.assertRaisesRegex(harness.InfrastructureError, 'Missing executable'):
            harness.server_cli(output)

    def test_server_cli_rejects_path_traversal(self):
        _, output, _ = self.build_fixture(server=True)
        product = harness.read_json(output / 'product.json')
        for name in (None, '../code-server', '/bin/true', 'code server'):
            product['serverApplicationName'] = name
            harness.write_json(output / 'product.json', product)
            with self.assertRaisesRegex(harness.InfrastructureError, 'serverApplicationName'):
                harness.server_cli(output)

    def test_server_cli_rejects_link_outside_package(self):
        _, output, _ = self.build_fixture(server=True)
        (output / 'bin/code-server').unlink()
        (output / 'bin/code-server').symlink_to('/bin/true')
        with self.assertRaisesRegex(harness.InfrastructureError, 'outside the package'):
            harness.server_cli(output)

    def test_remote_bootstrap_requires_the_client_declared_server_launcher(self):
        _, output, _ = self.build_fixture(server=True)
        client = {'serverApplicationName': 'code-server-oss', 'serverDataFolderName': '.vscode-server'}
        with self.assertRaisesRegex(harness.InfrastructureError, 'Missing executable'):
            harness.verify_remote_server_contract(output, client, '/test', '/test/.vscode-server')
        (output / 'bin/code-server-oss').symlink_to('code-server')
        result = harness.verify_remote_server_contract(output, client, '/test', '/test/.vscode-server')
        self.assertEqual(result['bootstrap_cli'], str(output / 'bin/code-server-oss'))
        self.assertEqual(result['bootstrap_cli_sha256'], harness.digest(output / 'bin/code-server'))

    def test_remote_bootstrap_rejects_different_launcher_even_when_executable(self):
        _, output, _ = self.build_fixture(server=True)
        other = output / 'bin/other-server'
        other.write_text('wrong launcher'); other.chmod(0o755)
        client = {'serverApplicationName': 'other-server', 'serverDataFolderName': '.vscode-server'}
        with self.assertRaisesRegex(harness.InfrastructureError, 'same packaged server'):
            harness.verify_remote_server_contract(output, client, '/test', '/test/.vscode-server')

    def test_remote_bootstrap_rejects_client_data_directory_mismatch(self):
        _, output, _ = self.build_fixture(server=True)
        client = {'serverApplicationName': 'code-server', 'serverDataFolderName': '.vscode-server-oss'}
        with self.assertRaisesRegex(harness.InfrastructureError, 'server data directory'):
            harness.verify_remote_server_contract(output, client, '/test', '/test/.vscode-server')

    def test_remote_bootstrap_rejects_missing_or_escaping_client_metadata(self):
        _, output, _ = self.build_fixture(server=True)
        for key in ('serverApplicationName', 'serverDataFolderName'):
            for value in (None, '../outside', '/bin/true', 'invalid name'):
                client = {'serverApplicationName': 'code-server', 'serverDataFolderName': '.vscode-server'}
                client[key] = value
                with self.assertRaisesRegex(harness.InfrastructureError, key):
                    harness.verify_remote_server_contract(output, client, '/test', '/test/.vscode-server')

    def test_server_signing_requires_module_and_successful_packaged_node_probe(self):
        _, output, _ = self.build_fixture(server=True)
        with self.assertRaisesRegex(harness.InfrastructureError, 'vsda'):
            harness.verify_server_signing(output)
        package = output / 'node_modules/vsda/package.json'
        package.parent.mkdir(parents=True); package.write_text('{}')
        with patch.object(harness, 'command', return_value='signing-ok') as probe:
            self.assertEqual(harness.verify_server_signing(output)['self_test'], 'passed')
            self.assertEqual(probe.call_args.args[0][0], str(output / 'node'))
            self.assertEqual(probe.call_args.kwargs['cwd'], str(output))
        with patch.object(harness, 'command', return_value=''):
            with self.assertRaisesRegex(harness.InfrastructureError, 'signing self-test'):
                harness.verify_server_signing(output)
        with patch.object(harness, 'command', side_effect=harness.InfrastructureError('wrong ABI')):
            with self.assertRaisesRegex(harness.InfrastructureError, 'wrong ABI'):
                harness.verify_server_signing(output)

    def test_source_checks_use_desktop_electron_for_shutdown_regressions(self):
        source = self.root / 'source'
        source.mkdir()
        (source / '.npmrc').write_text('target="42.8.1"\n')
        toolchain, electron_dir = self.root / 'toolchain', self.root / 'electron'
        toolchain.mkdir(); electron_dir.mkdir()
        (toolchain / 'npm').write_text('fixture')
        electron = electron_dir / 'code-oss'
        electron.write_text('fixture'); electron.chmod(0o755)
        (electron_dir / 'version').write_text('42.8.1')
        self.config['node'] = str(toolchain / 'node')
        with self.assertRaisesRegex(harness.InfrastructureError, 'Electron typings'):
            builder.source_check_commands(self.config, source, electron)
        typings = source / '.build/typings/electron.d.ts'
        typings.parent.mkdir(parents=True)
        typings.write_text('fixture Electron declarations')
        checksums = source / 'build/checksums/electron.txt'
        checksums.parent.mkdir(parents=True)
        checksums.write_text(harness.digest(typings) + ' *electron.d.ts\n')
        checks = builder.source_check_commands(self.config, source, electron)
        self.assertEqual([name for name, _ in checks],
                         ['typecheck', 'layers', 'transpile', 'electron-regressions', 'electron-storage-regression',
                          'electron-profile-regressions', 'electron-profile-service-regressions'])
        # Browser execution takes the intentional isWeb shutdown shortcut and
        # cannot validate the native close/revival lifecycle exercised here.
        self.assertEqual(checks[3][1], [str(electron), str(source / 'test/unit/electron/index.js'),
                                      '--runGlob', '**/{terminal,storage,extensions}/**/*.test.js'])
        self.assertIn('src/vs/platform/storage/test/electron-main/storageMainService.test.ts', checks[4][1])
        self.assertEqual(checks[5][1], [str(electron), str(source / 'test/unit/electron/index.js'),
                                      '--run', 'src/vs/workbench/api/test/common/extHostTerminalService.test.ts'])
        self.assertEqual(checks[6][1], [str(electron), str(source / 'test/unit/electron/index.js'),
                                      '--run', 'src/vs/workbench/contrib/terminal/test/browser/terminalProfileService.integrationTest.ts'])
        typings.write_text('wrong Electron declarations')
        with self.assertRaisesRegex(harness.InfrastructureError, 'Electron typings'):
            builder.source_check_commands(self.config, source, electron)
        (electron_dir / 'version').write_text('wrong')
        with self.assertRaisesRegex(harness.InfrastructureError, 'matching'):
            builder.source_check_commands(self.config, source, electron)

    def test_source_checks_default_to_the_qualified_small_heap(self):
        self.assertEqual(builder.heap_for_task('source-checks', None), 1024)
        for task in ('vscode-linux-x64', 'vscode-reh-linux-x64'):
            self.assertEqual(builder.heap_for_task(task, None), 6144)
        for explicit in (512, 1024, 3072, 8192, 16384):
            # Validation remains the caller's existing 1024..8192 guard;
            # default selection must never silently clamp a requested value.
            self.assertEqual(builder.heap_for_task('source-checks', explicit), explicit)

    def test_build_memory_plan_replays_the_two_retained_refusals(self):
        for current in (6683725824, 5757902848):
            facts = builder.memory_budget(current, 10 * 1024**3, 4096)
            self.assertFalse(facts['fits_now'])
            self.assertEqual(facts['heap_mb'], 4096)
            self.assertEqual(facts['native_reserve_mb'], 1024)

    def test_build_output_location_is_checked_before_packaging_exists(self):
        source = self.root / 'new-build/src'
        expected = source.parent / 'VSCode-linux-x64'
        self.config['lanes']['local']['client'] = str(expected / 'code-oss')
        self.assertEqual(builder.expected_build_output(self.config, source, 'vscode-linux-x64'), expected)
        self.assertFalse(expected.exists())
        self.config['lanes']['local']['client'] = str(source.parent / 'archived-control/code-oss')
        with self.assertRaisesRegex(harness.InfrastructureError, 'configured local client directory'):
            builder.expected_build_output(self.config, source, 'vscode-linux-x64')
        self.assertEqual(builder.expected_build_output(self.config, source, 'vscode-reh-linux-x64'),
                         source.parent / 'vscode-reh-linux-x64')

    def test_plan_is_read_only_and_does_not_claim_source_or_build_validation(self):
        output = io.StringIO()
        args = ['run-vscode-build.py', str(self.root / 'candidate.json'),
                '--source', str(self.root / 'unbuilt-source'), '--task', 'vscode-linux-x64',
                '--heap-mb', '3072', '--plan']
        with patch.object(sys, 'argv', args), patch.object(sys, 'stdout', output), \
                patch.object(builder, 'load_config', return_value=self.config), \
                patch.object(Path, 'read_text', side_effect=['5757902848', str(10 * 1024**3)]), \
                patch.object(builder, 'acquire_lock') as lock, \
                patch.object(builder, 'validate_source_inputs') as validate, \
                patch.object(builder, 'mark_started') as started:
            self.assertEqual(builder.main(), 0)
        facts = json.loads(output.getvalue())
        self.assertTrue(facts['fits_with_planning_margin'])
        self.assertFalse(facts['build_started'])
        self.assertFalse(facts['source_validated'])
        self.assertFalse(facts['acceptance_passed'])
        lock.assert_not_called()
        validate.assert_not_called()
        started.assert_not_called()

    def test_smaller_explicit_heap_retains_guard_and_planning_margin(self):
        facts = builder.memory_budget(5757902848, 10 * 1024**3, 3072)
        self.assertTrue(facts['fits_with_planning_margin'])
        self.assertEqual(facts['required_bytes'], 4096 * 1024**2)
        tight = builder.memory_budget(6 * 1024**3, 10 * 1024**3, 3072)
        self.assertTrue(tight['fits_now'])
        self.assertFalse(tight['fits_with_planning_margin'])

    def test_build_memory_plan_rejects_invalid_values_without_clamping(self):
        for current, maximum, heap in ((-1, 10 * 1024**3, 3072), (0, 0, 3072),
                                       (0, 12 * 1024**3, 3072), (0, 10 * 1024**3, 512),
                                       (0, 10 * 1024**3, 16384)):
            with self.subTest(values=(current, maximum, heap)):
                with self.assertRaises(harness.InfrastructureError):
                    builder.memory_budget(current, maximum, heap)

    def test_private_build_environment_pins_insiders_publish_counter(self):
        self.config['release'] = 'insider'
        inherited = {'PATH': '/usr/bin', 'VSCODE_PUBLISH_COUNTER': 'invalid',
                     'ELECTRON_RUN_AS_NODE': '1', 'BUILD_SOURCEVERSION': 'wrong'}
        with patch.dict(os.environ, inherited, clear=True):
            env = builder.build_environment(self.config, 3072)
        self.assertEqual({key: env.get(key) for key in ('VSCODE_QUALITY', 'VSCODE_PUBLISH_COUNTER',
                          'BUILD_SOURCEVERSION', 'NODE_OPTIONS', 'ELECTRON_RUN_AS_NODE')},
                         {'VSCODE_QUALITY': 'insider', 'VSCODE_PUBLISH_COUNTER': '0',
                          'BUILD_SOURCEVERSION': self.config['commit'],
                          'NODE_OPTIONS': '--max-old-space-size=3072', 'ELECTRON_RUN_AS_NODE': None})
        self.config['release'] = 'stable'
        with patch.dict(os.environ, inherited, clear=True):
            self.assertNotIn('VSCODE_PUBLISH_COUNTER', builder.build_environment(self.config, 3072))

    def test_build_dependencies_are_probed_from_build_package_before_compile(self):
        source = self.root / 'source'
        (source / 'build').mkdir(parents=True)
        (source / 'build/package-lock.json').write_text('{}')
        with patch.object(builder, 'command', return_value='build-dependencies-ready') as probe:
            facts = builder.validate_build_dependencies(self.config, source)
        self.assertEqual(probe.call_args.kwargs, {'cwd': source / 'build', 'timeout': 30})
        self.assertIn("import { transform } from 'esbuild'", probe.call_args.args[0][-1])
        self.assertEqual(facts['build_lock_sha256'], harness.digest(source / 'build/package-lock.json'))
        with patch.object(builder, 'command', side_effect=harness.InfrastructureError('esbuild missing')):
            with self.assertRaisesRegex(harness.InfrastructureError, 'build/node_modules'):
                builder.validate_build_dependencies(self.config, source)
        with patch.object(builder, 'command', return_value=''):
            with self.assertRaisesRegex(harness.InfrastructureError, 'acknowledge'):
                builder.validate_build_dependencies(self.config, source)

    def test_dependency_probe_accepts_the_builds_commonjs_glob_api(self):
        import shutil
        node = shutil.which('node')
        if not node:
            self.skipTest('Node is required for the actual module-resolution probe')
        source = self.root / 'source'
        dependencies = source / 'build/node_modules'
        for name in ('esbuild', 'glob'):
            (dependencies / name).mkdir(parents=True)
        (source / 'build/package-lock.json').write_text('{}')
        (dependencies / 'esbuild/package.json').write_text('{"type":"module","main":"index.js"}')
        (dependencies / 'esbuild/index.js').write_text('export async function transform() {}')
        (dependencies / 'glob/index.js').write_text('module.exports = function glob() {};')
        self.config['node'] = node
        self.assertIn('build_lock_sha256', builder.validate_build_dependencies(self.config, source))
    def test_archive_core_inputs_are_compared_to_pinned_source_not_synthetic_head(self):
        repo, source = self.root / 'repo', self.root / 'archive'
        repo.mkdir(); source.mkdir()
        git = ['git', '-C', str(repo)]
        harness.command([*git, 'init', '-q'])
        for base in (repo, source):
            (base / 'src').mkdir()
            (base / 'src/core.ts').write_text('original\n')
            (base / 'build').mkdir()
            (base / 'build/package-lock.json').write_text('{"lockfileVersion":3}\n')
        harness.command([*git, 'add', '.'])
        harness.command([*git, '-c', 'user.name=Harness Test', '-c', 'user.email=harness@example.invalid',
                         'commit', '-qm', 'base'])
        self.config.update(source_repository=str(repo), commit=harness.command([*git, 'rev-parse', 'HEAD']))
        builder.validate_source_inputs(self.config, source)
        (source / 'build/package-lock.json').write_text('{"lockfileVersion":2}\n')
        with self.assertRaisesRegex(harness.InfrastructureError, 'build/package-lock.json'):
            builder.validate_source_inputs(self.config, source)
        (source / 'build/package-lock.json').write_text('{"lockfileVersion":3}\n')
        (source / 'src/core.ts').write_text('wrong\n')
        with self.assertRaisesRegex(harness.InfrastructureError, 'core.ts'):
            builder.validate_source_inputs(self.config, source)
        (source / 'src/core.ts').write_text('original\n')
        (source / 'src/extra.ts').write_text('untracked\n')
        with self.assertRaisesRegex(harness.InfrastructureError, 'extra.ts'):
            builder.validate_source_inputs(self.config, source)
        # The authoritative mirror may be checked out on another release line.
        # Its index must not decide which files the pinned candidate tracks.
        base = self.config['commit']
        (repo / 'src/extra.ts').write_text('untracked\n')
        harness.command([*git, 'add', '.'])
        harness.command([*git, '-c', 'user.name=Harness Test', '-c', 'user.email=harness@example.invalid',
                         'commit', '-qm', 'candidate adds a source file'])
        self.config['commit'] = harness.command([*git, 'rev-parse', 'HEAD'])
        harness.command([*git, 'checkout', '--detach', base])
        builder.validate_source_inputs(self.config, source)


if __name__ == "__main__":
    unittest.main()
