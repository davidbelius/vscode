#!/usr/bin/env bash
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root for license information.
# Shared read-only observations for native restoration/relaunch GUI cases.

source "$(dirname "${BASH_SOURCE[0]}")/wait-restored-panel-titles.sh"

roundtrip_snapshot() {
  local db
  "$driver" --port "$port" screenshot "$artifacts/$phase.png"
  "$driver" --port "$port" text >"$artifacts/$phase-ui.txt"
  db=$(workspace_db)
  sqlite3 -cmd '.timeout 5000' "$db" ".backup '$artifacts/$phase-state.vscdb'"
}

roundtrip_assert_title() {
  local observation observer expected
  # Require the exact visible label, not a substring such as 'a' in 'bash'.
  observer=$(sed 's/^export //' "$(dirname "${BASH_SOURCE[0]}")/gui_menu_observation.mjs")
  local expression="(()=>{$observer; return visibleTerminalLabels(document)})()"
  if [[ $phase == *panel ]]; then
    observation=$(read_restored_panel_titles 1 "$expression") || return
  else
    observation=$("$driver" --port "$port" eval "$expression") || return
  fi
  printf '%s\n' "$observation" >"$artifacts/$phase-labels.json"
  if [[ $phase == *panel ]]; then
    expected=$(jq -cn --arg label "a${remote_authority:+ - workspace}" '[{kind:"single",label:$label}]')
  else
    expected='[{"kind":"editor","label":"a"}]'
  fi
  if ! jq -e --argjson expected "$expected" '.result.result.value == $expected' <<<"$observation" >/dev/null; then
    printf 'FAIL: %s did not retain exactly one visible terminal named a\n' "$phase" |
      tee -a "$artifacts/results.log"
    return 1
  fi
}
