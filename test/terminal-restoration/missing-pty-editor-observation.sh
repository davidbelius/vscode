#!/usr/bin/env bash
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
# Observation only: no tmux detach/kill, database edits or internal VS Code calls.

missing_pty_assert_visible() {
  local observation observer state deadline=$((SECONDS + 30))
  observer=$(sed 's/^export //' "$(dirname "${BASH_SOURCE[0]}")/gui_menu_observation.mjs")
  while (( SECONDS < deadline )); do
    state=$(visible_ids)
    observation=$("$driver" --port "$port" eval \
      "(()=>{$observer;return visibleTerminalLabels(document)})()") || return 2
    printf '%s\n' "$observation" >"$artifacts/$phase-labels.json"
    if layout_matches "$state" 'panel=none editor=[0-9]*' &&
      jq -e '.result.result.value == [{kind:"editor",label:"missing-pty-title-marker"}]' <<<"$observation" >/dev/null; then
      return 0
    fi
    sleep .2
  done
  printf 'FAIL: missing-PTY recovery did not show exactly one correctly named editor\n' >&2
  return 1
}

missing_pty_capture() {
  local stage=$1 db script_dir saved_phase=$phase
  script_dir=$(dirname "${BASH_SOURCE[0]}")
  local -a args=("$stage" --session "$session" --output "$artifacts/missing-pty-$stage.json")
  if [[ $stage != closed ]]; then
    if [[ -n $external_gui_input ]]; then
      # Reuse the qualified no-focus OS capture. Sourcing defines the operator
      # loop but does not start it. launch() itself still sends its usual Escape.
      source "$script_dir/operator-workbench.sh"
      phase="missing-pty-$stage-os"
      operator_capture_os
      phase=$saved_phase
    fi
    "$driver" --port "$port" screenshot "$artifacts/missing-pty-$stage.png"
    "$driver" --port "$port" text >"$artifacts/missing-pty-$stage-ui.txt"
  fi
  if [[ $stage == before || $stage == closed ]]; then
    db=$(workspace_db)
    args+=(--database "$db")
  fi
  if [[ $stage != before ]]; then
    args+=(--before "$artifacts/missing-pty-before.json")
  fi
  if [[ $stage == reopened ]]; then
    if [[ -n $external_gui_input ]]; then
      python3 "$script_dir/windows_transport.py" "$VSCODE_WINDOWS_PYTHON" \
        "$VSCODE_WINDOWS_SCRIPTS/collect-harness-client-logs.py" \
        --profile "$VSCODE_WINDOWS_USER_DATA" >"$artifacts/missing-pty-client-logs.json"
    else
      python3 "$script_dir/collect-harness-client-logs.py" --profile "$profile" \
        >"$artifacts/missing-pty-client-logs.json"
    fi
    args+=(--logs "$artifacts/missing-pty-client-logs.json")
  fi
  python3 "$script_dir/missing_pty_editor_evidence.py" "${args[@]}"
}
