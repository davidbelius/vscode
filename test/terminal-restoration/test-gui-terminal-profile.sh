#!/usr/bin/env bash
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/gui-terminal-profile.sh"
artifacts=$(mktemp -d)
events="$artifacts/events"
trap 'rm -f -- "$events" "$artifacts/profile-menu-1.txt" "$artifacts/profile-menu-1.json" "$artifacts/profile-menu-1-targets.json" "$artifacts/profile-created-2.json"; rmdir -- "$artifacts"' EXIT
port=1
before_command_count=1
driver=mock_driver
command() { printf 'command:%s\n' "$1" >>"$events"; }
gui_click() { printf 'click:%s\n' "$1" >>"$events"; }
sleep() { :; }
mock_driver() {
  local action=$3 expression=${4:-}
  case "$action" in
    eval)
      if [[ $expression == *'Launch Profile...'* ]]; then
        if [[ $failure == dropdown ]]; then echo '{"result":{"result":{"value":null}}}'
        else echo '{"result":{"result":{"value":{"x":10,"y":20}}}}'; fi
      elif [[ $expression == *'.monaco-menu .action-label'* ]]; then
        if [[ $failure == menu ]]; then echo '{"result":{"result":{"value":null}}}'
        else echo '{"result":{"result":{"value":[{"label":"Persistent Session","x":30,"y":40}]}}}'; fi
      else return 1; fi ;;
    screenshot) : ;;
    targets) echo '[]' ;;
    text) echo 'Persistent Session' ;;
    *) return 1 ;;
  esac
}
for failure in none dropdown menu; do
  : >"$events"
  if create_terminal_from_profile_gui 'Persistent Session'; then
    [[ $failure == none ]] || exit 1
  else
    status=$?
    [[ $failure != none && $status == 2 ]] || exit 1
  fi
  actual=$(paste -sd'|' "$events")
  case $failure in
    none) expected='command:Terminal: Focus Terminal|click:10,20|click:30,40' ;;
    dropdown) expected='command:Terminal: Focus Terminal' ;;
    menu) expected='command:Terminal: Focus Terminal|click:10,20' ;;
  esac
  [[ $actual == "$expected" ]] || { printf 'Expected %s, got %s\n' "$expected" "$actual"; exit 1; }
done
printf 'PASS: native profile-menu mouse sequence and missing-control guards (3 cases)\n'
mock_panel_driver() {
  [[ $3 == eval && $4 == *'return visiblePanelTabs(document)'* ]] || return 1
  printf '%s\n' '{"result":{"result":{"value":[{"label":"old","x":10,"y":20},{"label":"new","x":30,"y":40}]}}}'
}
driver=mock_panel_driver
: >"$events"
focus_new_profile_terminal 2
[[ $(paste -sd'|' "$events") == 'click:30,40' ]]
printf 'PASS: rename setup focuses the new visible row rather than the preceding terminal\n'
