#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root.
"""Failure-injection checks for the real shared command-palette helper."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parent


class PaletteTests(unittest.TestCase):
    def run_case(self, case, label):
        helper = SCRIPTS / 'gui-command-palette.sh'
        legacy = os.environ.get('GUI_COMMAND_LEGACY_SOURCE')
        if helper.exists() and not legacy:
            implementation = helper.read_text()
        else:
            # Qualify the regression against the previously duplicated helper.
            old = Path(legacy or SCRIPTS / 'native-tmux-bidirectional-restart.sh').read_text()
            start = old.index('\ncommand() {') + 1
            implementation = old[start:old.index('\n}\n', start) + 3]
        with tempfile.TemporaryDirectory() as root:
            setup = r'''
set -euo pipefail
artifacts=$1; phase=fixture; port=1; remote_authority=ssh-remote+test
case_name=$2; label=$3; events="$artifacts/events"
driver=mock_driver
gui_shortcut() { printf 'key:%s\n' "$1" >>"$events"; }
gui_click() { printf 'click:%s\n' "$1" >>"$events"; }
gui_replace_palette_query() { printf 'query:%s\n' "$1" >>"$events"; }
sleep() { SECONDS=$((SECONDS+10)); }
mock_driver() {
  local expression=${4:-} current=$label query=">$label"
  if [[ -f $events ]] && grep -q '^query:' "$events"; then
    query=$(sed -n 's/^query://p' "$events" | tail -1)
  fi
  if [[ $3 == text ]]; then echo 'observed fixture'; return; fi
  if [[ $case_name == transport ]]; then return 9; fi
  if [[ $case_name == malformed ]]; then echo '{"result":{"exceptionDetails":{}}}'; return; fi
  if [[ $expression == *'return observeCommandPalette(document)'* ]]; then
    if [[ $case_name != unacknowledged && -f $events ]] && grep -q '^click:' "$events"; then
      echo '{"result":{"result":{"value":{"input":"","rows":[]}}}}'
      return
    fi
    if [[ $case_name == alias ]]; then current='Create New Terminal (With Profile)'; fi
    if [[ $case_name == prefix ]]; then current="$label (With Profile)"; fi
    jq -n --arg input "$query" --arg title "$current" --arg kind "$case_name" \
      '{result:{result:{value:{input:$input,rows:([{label:$title,x:30,y:40}] |
        if $kind == "duplicate" then . + . else . end)}}}}'
  elif [[ $expression == *'match:'* ]]; then
    jq -n --arg input ">$label" --arg kind "$case_name" \
      '{result:{result:{value:{input:$input,match:($kind != "alias")}}}}'
  else
    if [[ -f $events ]] && grep -q '^key:enter' "$events"; then
      echo '{"result":{"result":{"value": false}}}'
    else echo '{"result":{"result":{"value": true}}}'; fi
  fi
}
'''
            code = setup + '\n' + implementation + '\ncommand "$label"\n'
            result = subprocess.run(['bash', '-c', code, 'fixture', root, case, label],
                                    text=True, capture_output=True, timeout=20,
                                    cwd=SCRIPTS)
            events = Path(root, 'events')
            return result, events.read_text().splitlines() if events.exists() else []

    def test_qualified_profile_alias_uses_the_exact_visible_row(self):
        result, events = self.run_case('alias', 'Terminal: Create New Terminal (With Profile)')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual([e for e in events if e.startswith('click:')], ['click:30,40'])
        self.assertNotIn('key:enter', events)

    def test_target_row_is_clicked_instead_of_unverified_highlight(self):
        result, events = self.run_case('exact', 'Developer: Reload Window')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual([e for e in events if e.startswith('click:')], ['click:30,40'])
        self.assertNotIn('key:enter', events)

    def test_opening_palette_does_not_send_escape_into_focused_shell(self):
        result, events = self.run_case('exact', 'Terminal: Rename...')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        # A bare Escape enters Readline's Meta prefix. After the palette closes,
        # the next typed character can become an editing command (ESC-t) rather
        # than terminal input. Open the palette without touching shell input.
        self.assertNotIn('key:escape', events)
        self.assertEqual(events[0], 'key:ctrl+shift+p')

    def test_missing_prefix_duplicate_and_transport_never_activate(self):
        for case in ('prefix', 'duplicate', 'transport', 'malformed'):
            with self.subTest(case=case):
                result, events = self.run_case(case, 'Example Command')
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                self.assertFalse(any(e.startswith('click:') or e == 'key:enter' for e in events))
                self.assertLessEqual(events.count('key:ctrl+shift+p'), 3)

    def test_unacknowledged_click_is_not_replayed(self):
        result, events = self.run_case('unacknowledged', 'Example Command')
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertEqual([e for e in events if e.startswith('click:')], ['click:30,40'])
        self.assertNotIn('key:enter', events)


if __name__ == '__main__':
    unittest.main()
