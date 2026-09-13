#!/usr/bin/env python3
"""Check native-input request sequencing without requiring a Windows desktop."""
import importlib.util
import base64
import json
import os
from pathlib import Path
import io
import sys
import unittest
from unittest.mock import patch, Mock
from types import SimpleNamespace

spec = importlib.util.spec_from_file_location("windows_input", Path(__file__).with_name("windows-vm-gui-input.py"))
module = importlib.util.module_from_spec(spec)
with patch.dict(os.environ, {"LOCALAPPDATA": "/unused-test-location"}):
    spec.loader.exec_module(module)


class ReplacementTests(unittest.TestCase):
    def test_window_inspection_never_focuses_or_sends_input(self):
        with patch.object(module, 'REQUEST') as request, patch.object(module, 'RESULT') as result, \
                patch.object(module, 'inspect_window', return_value={'hwnd': 42}) as inspect, \
                patch.object(module, 'focus_window') as focus, patch.object(module, 'send_mouse') as mouse:
            request.read_text.return_value = json.dumps({'id': 'inspect', 'action': 'inspect_window', 'value': 'Exact Title'})
            module.execute_request()
            self.assertEqual(json.loads(result.write_text.call_args.args[0]),
                             {'id': 'inspect', 'ok': True, 'geometry': {'hwnd': 42}})
            inspect.assert_called_once_with('Exact Title')
            focus.assert_not_called(); mouse.assert_not_called()

    def test_occluding_window_refuses_click_before_any_mouse_input(self):
        user = Mock()
        user.ClientToScreen.return_value = True
        user.WindowFromPoint.return_value = 99
        user.GetAncestor.return_value = 99
        with patch.object(module.ctypes, 'windll', SimpleNamespace(user32=user), create=True), \
                patch.object(module, 'send_mouse', side_effect=AssertionError('mouse input reached foreign window')) as send:
            with self.assertRaisesRegex(RuntimeError, 'occluded'):
                module.click('20,30', 42)
            send.assert_not_called()

    def test_missing_window_at_target_refuses_click_before_any_mouse_input(self):
        user = Mock()
        user.ClientToScreen.return_value = True
        user.WindowFromPoint.return_value = 0
        with patch.object(module.ctypes, 'windll', SimpleNamespace(user32=user), create=True), \
                patch.object(module, 'send_mouse', side_effect=AssertionError('mouse input reached unknown window')) as send:
            with self.assertRaisesRegex(RuntimeError, 'occluded'):
                module.click('20,30', 42)
            send.assert_not_called()

    def test_child_of_target_window_allows_click(self):
        user = Mock()
        user.ClientToScreen.return_value = True
        user.WindowFromPoint.return_value = 43
        user.GetAncestor.return_value = 42
        user.GetSystemMetrics.return_value = 100
        user.GetDpiForWindow.return_value = 96
        with patch.object(module.ctypes, 'windll', SimpleNamespace(user32=user), create=True), \
                patch.object(module, 'send_mouse') as send, patch.object(module.time, 'sleep'):
            module.click('20,30', 42)
            self.assertEqual([c.args for c in send.call_args_list], [(20,30,1), (20,30,2), (20,30,4)])

    def test_os_capture_never_focuses_or_sends_input_and_always_records_result(self):
        for error in (None, RuntimeError('not foreground')):
            with self.subTest(error=error), patch.object(module, 'REQUEST') as request, \
                    patch.object(module, 'RESULT') as result, \
                    patch('windows_window_capture.capture_request', return_value={'path': 'fixture.png'}, side_effect=error), \
                    patch.object(module, 'focus_window') as focus, patch.object(module, 'shortcut') as shortcut:
                request.read_text.return_value = json.dumps({'id': 'capture-id', 'action': 'capture_os', 'value': 'token'})
                module.execute_request()
                saved = json.loads(result.write_text.call_args.args[0])
                self.assertEqual((saved['id'], saved['ok']), ('capture-id', error is None))
                focus.assert_not_called(); shortcut.assert_not_called()

    def test_editor_navigation_uses_extended_keys_and_releases_modifiers(self):
        with patch.object(module, 'send_key') as send:
            module.shortcut('ctrl+end')
        self.assertEqual([call.kwargs for call in send.call_args_list], [
            {'vk': 0x11, 'flags': 0}, {'vk': 0x23, 'flags': 1},
            {'vk': 0x23, 'flags': 3}, {'vk': 0x11, 'flags': 2}])

    def test_common_editor_chords_are_supported_before_any_input_is_sent(self):
        for chord in ('ctrl+home', 'backspace', 'delete', 'left', 'right', 'up', 'down',
                      'pageup', 'pagedown', 'ctrl+v', 'ctrl+z', 'ctrl+shift+f10', 'alt+1'):
            with self.subTest(chord=chord), patch.object(module, 'send_key') as send:
                module.shortcut(chord)
                self.assertEqual(send.call_count, 2 * len(chord.split('+')))
        with patch.object(module, 'send_key') as send:
            with self.assertRaises(ValueError): module.shortcut('ctrl+not-a-key')
            send.assert_not_called()

    def test_failed_keydown_releases_already_pressed_modifier(self):
        with patch.object(module, 'send_key', side_effect=[None, RuntimeError('input failed'), None]) as send:
            with self.assertRaises(RuntimeError): module.shortcut('ctrl+end')
        self.assertEqual([call.kwargs for call in send.call_args_list], [
            {'vk': 0x11, 'flags': 0}, {'vk': 0x23, 'flags': 1}, {'vk': 0x11, 'flags': 2}])

    def test_result_read_uses_python_without_cmd_path_parsing_or_gui_input(self):
        payload = '{"id":"request-id","ok":true}'
        with patch.object(module, "RESULT") as result, patch.object(module, "serve_requests") as serve, \
                patch.object(sys, "argv", ["windows-vm-gui-input.py", "--read-result"]), \
                patch("sys.stdout", new_callable=io.StringIO) as output:
            result.read_text.return_value = payload
            module.main()
            self.assertEqual(output.getvalue().strip(), payload)
            serve.assert_not_called()

    def test_crash_rejects_invalid_pid_before_inspection_or_input(self):
        token = base64.b64encode(json.dumps({"pid": -1}).encode()).decode()
        with patch.object(module, "inspect_desktops") as inspect, patch.object(module, "shortcut") as shortcut:
            with self.assertRaises(ValueError):
                module.crash_desktop(token)
            inspect.assert_not_called()
            shortcut.assert_not_called()

    def test_crash_rejects_changed_scope_before_input(self):
        token = base64.b64encode(json.dumps({"pid": 42, "app": "app", "profile": "profile"}).encode()).decode()
        with patch.object(module, "inspect_desktops", return_value=[]) as inspect, patch.object(module, "shortcut") as shortcut:
            with self.assertRaises(RuntimeError):
                module.crash_desktop(token)
            inspect.assert_called_once_with("app", "profile")
            shortcut.assert_not_called()

    def test_crash_request_always_writes_result(self):
        for error in (None, RuntimeError("scope changed")):
            with self.subTest(error=error), patch.object(module, "REQUEST") as request, \
                    patch.object(module, "RESULT") as result, \
                    patch.object(module, "crash_desktop", return_value={"window": "test window"}, side_effect=error), \
                    patch.object(module, "ROOT"), \
                    patch.object(module, "focus_window") as focus:
                request.read_text.return_value = json.dumps({"id": "request-id", "action": "crash", "value": "token"})
                module.execute_request()
                saved = json.loads(result.write_text.call_args.args[0])
                self.assertEqual((saved["id"], saved["ok"]), ("request-id", error is None))
                focus.assert_not_called()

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
