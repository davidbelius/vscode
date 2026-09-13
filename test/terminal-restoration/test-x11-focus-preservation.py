#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
"""Input-boundary controls; no display/server or VS Code instance required."""
import contextlib
import io
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch


class FocusPreservationTests(unittest.TestCase):
    def run_click(self, already_active):
        window = Mock(id=42)
        window.get_wm_name.return_value = 'wanted'
        window.get_attributes.return_value = SimpleNamespace(map_state=2)
        window.get_geometry.return_value = SimpleNamespace(width=1440, height=900)
        window.query_tree.return_value = SimpleNamespace(children=[])
        root = Mock(id=1)
        root.get_wm_name.return_value = ''
        root.get_attributes.return_value = SimpleNamespace(map_state=2)
        root.get_geometry.return_value = SimpleNamespace(width=1920, height=1080)
        root.query_tree.return_value = SimpleNamespace(children=[window])
        root.get_full_property.return_value = SimpleNamespace(value=[42 if already_active else 99])
        connection = Mock()
        connection.screen.return_value = SimpleNamespace(root=root)
        connection.intern_atom.side_effect = lambda name: name
        x = SimpleNamespace(IsViewable=2, CurrentTime=0, SubstructureRedirectMask=1,
                            SubstructureNotifyMask=2, ButtonPress=4, ButtonRelease=5)
        xtest = SimpleNamespace(fake_input=Mock())
        library = SimpleNamespace(X=x, XK=Mock(), Xatom=SimpleNamespace(WINDOW=1, CARDINAL=2),
                                  display=SimpleNamespace(Display=lambda: connection),
                                  protocol=SimpleNamespace(event=SimpleNamespace(ClientMessage=Mock())))
        source = Path(__file__).with_name('x11_keys.py')
        with patch.dict(sys.modules, {'Xlib': library, 'Xlib.ext': SimpleNamespace(xtest=xtest)}), \
                patch.object(sys, 'argv', [str(source), '--title', 'wanted', 'click', '10,20']), \
                patch('time.sleep'), contextlib.redirect_stderr(io.StringIO()):
            runpy.run_path(str(source), run_name='__main__')
        return root.send_event.call_count, xtest.fake_input.call_count

    def test_active_window_click_does_not_request_activation(self):
        self.assertEqual(self.run_click(True), (0, 2))

    def test_other_window_is_activated_before_click(self):
        self.assertEqual(self.run_click(False), (1, 2))


if __name__ == '__main__':
    unittest.main()
