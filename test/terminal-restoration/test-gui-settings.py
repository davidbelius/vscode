#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root.
"""Exercise the shared Settings helper, including single-dispatch failures."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parent


class SettingsTests(unittest.TestCase):
    def run_case(self, case):
        with tempfile.TemporaryDirectory() as root:
            code = r'''
set -euo pipefail
artifacts=$1; phase=fixture; port=1; case_name=$2
events="$artifacts/events"; external_gui_input=''; driver=mock_driver
command() { printf 'command:%s\n' "$1" >>"$events"; }
gui_click() { printf 'click:%s\n' "$1" >>"$events"; }
gui_shortcut() { printf 'key:%s\n' "$1" >>"$events"; }
gui_type() { printf 'type:%s\n' "$1" >>"$events"; }
sleep() { SECONDS=$((SECONDS+10)); }
mock_driver() {
  if [[ $case_name == transport ]]; then return 9; fi
  if [[ $case_name == malformed ]]; then echo '{"result":{"exceptionDetails":{"text":"SyntaxError"}}}'; return; fi
  local query='' selected=false checked=true
  if [[ -f $events ]] && grep -q '^type:' "$events" && [[ $case_name != stale_search ]]; then
    query='@id:terminal.integrated.enablePersistentSessions'
  fi
  if [[ -f $events ]] && grep -q '^click:443,195$' "$events" && [[ $case_name != unacknowledged_scope ]]; then selected=true; fi
  if [[ $case_name == already_false ]] || { [[ -f $events ]] && grep -q '^click:384,269$' "$events" && [[ $case_name != unacknowledged_checkbox ]]; }; then checked=false; fi
  jq -n --arg query "$query" --argjson selected "$selected" --argjson checked "$checked" --arg kind "$case_name" \
    '{result:{result:{value:{roots:1,search:[{x:300,y:160,value:$query}],
      workspace:([{x:443,y:195,selected:$selected}] | if $kind=="duplicate_scope" then .+. else . end),
      checkbox:([{x:384,y:269,checked:$checked,disabled:false}] | if $kind=="duplicate_checkbox" then .+. else . end)}}}}'
}
source ./gui-settings.sh
set_workspace_boolean_setting terminal.integrated.enablePersistentSessions false
'''
            result = subprocess.run(['bash', '-c', code, 'fixture', root, case],
                                    text=True, capture_output=True, timeout=20, cwd=SCRIPTS)
            events = Path(root, 'events')
            return result, events.read_text().splitlines() if events.exists() else []

    def test_exact_scope_then_checkbox_uses_client_coordinates(self):
        result, events = self.run_case('exact')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual([e for e in events if e.startswith('click:')],
                         ['click:300,160', 'click:443,195', 'click:384,269'])

    def test_already_matching_value_does_not_toggle(self):
        result, events = self.run_case('already_false')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn('click:384,269', events)

    def test_ambiguous_or_bad_observation_never_changes_setting(self):
        for case in ('transport', 'malformed', 'stale_search', 'duplicate_scope', 'duplicate_checkbox'):
            with self.subTest(case=case):
                result, events = self.run_case(case)
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                self.assertNotIn('click:384,269', events)

    def test_unacknowledged_scope_never_toggles_or_replays(self):
        result, events = self.run_case('unacknowledged_scope')
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertEqual(events.count('click:443,195'), 1)
        self.assertNotIn('click:384,269', events)

    def test_unacknowledged_checkbox_never_replays(self):
        result, events = self.run_case('unacknowledged_checkbox')
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertEqual(events.count('click:384,269'), 1)


if __name__ == '__main__':
    unittest.main()
