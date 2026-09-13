#!/usr/bin/env bash
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root.
# Shared native and extension helper. DOM is read-only; activation is one OS
# mouse click on the exact visible label, never Enter on an assumed selection.

gui_observe_command_palette() {
  local response
  response=$("$driver" --port "$port" eval \
    "(()=>{$observer; return observeCommandPalette(document)})()" 2>/dev/null) || return 2
  jq -e '(.result.result.value.input | type == "string") and
    (.result.result.value.rows | type == "array")' <<<"$response" >/dev/null || return 2
  printf '%s\n' "$response"
}

command() {
  local requested=$1 label=$1 state coords observer expected count
  local deadline=$((SECONDS + 90)) attempt=0 next_progress=$SECONDS
  if [[ -n ${remote_authority:-} && $label == 'Terminal: Create New Terminal' ]]; then
    label='Terminal: Create New Terminal (In Active Workspace)'
  elif [[ $label == 'Terminal: Create New Terminal (With Profile)' ]]; then
    # This action has no Terminal category in VS Code's registered title.
    label='Create New Terminal (With Profile)'
  fi
  expected=">$label"
  observer=$(sed 's/^export //' "$(dirname "${BASH_SOURCE[0]}")/gui_menu_observation.mjs")
  while (( SECONDS < deadline && attempt < 3 )); do
    attempt=$((attempt + 1))
    # Do not send Escape into a focused terminal: Readline keeps it as a Meta
    # prefix and can consume the first character typed after this palette closes.
    # The palette shortcut itself opens/switches Quick Input; verify it below.
    gui_shortcut ctrl+shift+p || return 2
    # Wait for the actual palette before replacing its query. A focus loss can
    # restart lookup, but a stable absent command does not reopen it 20 times.
    local open_deadline=$((SECONDS + 10))
    while (( SECONDS < open_deadline && SECONDS < deadline )); do
      state=$(gui_observe_command_palette) || return 2
      if jq -e '.result.result.value.input | startswith(">")' <<<"$state" >/dev/null; then break; fi
      sleep .2
    done
    gui_replace_palette_query "$expected" || continue
    while (( SECONDS < deadline )); do
      state=$(gui_observe_command_palette) || return 2
      printf '%s\n' "$state" >"$artifacts/$phase-command-palette-state.json"
      [[ $(jq -r '.result.result.value.input' <<<"$state") == "$expected" ]] || break
      count=$(jq --arg label "$label" '[.result.result.value.rows[] | select(.label == $label)] | length' <<<"$state")
      if [[ $count == 1 ]]; then
        coords=$(jq -r --arg label "$label" '.result.result.value.rows[] |
          select(.label == $label) | "\(.x),\(.y)"' <<<"$state")
        # Dispatch exactly once. A missing acknowledgement must not rerun a
        # terminal-creation command or send Enter to its subsequent picker.
        gui_click "$coords" || return 2
        local close_deadline=$((SECONDS + 15))
        while (( SECONDS < close_deadline )); do
          if ! state=$(gui_observe_command_palette); then
            # Reload intentionally replaces this renderer. Its caller must
            # separately wait for the new workbench and inspect its result.
            [[ $label == 'Developer: Reload Window' ]] && return 0
            return 2
          fi
          if ! jq -e '.result.result.value.input | startswith(">")' <<<"$state" >/dev/null; then
            return 0
          fi
          sleep .2
        done
        printf 'HARNESS FAIL: command click was not acknowledged (not replaying): %s\n' "$label" >&2
        return 2
      fi
      if (( count > 1 )); then
        printf 'HARNESS FAIL: ambiguous exact command labels: %s\n' "$label" >&2
        return 2
      fi
      if (( SECONDS >= next_progress )); then
        printf 'Waiting for exact command %s; visible labels: %s\n' "$label" \
          "$(jq -c '[.result.result.value.rows[].label]' <<<"$state")"
        next_progress=$((SECONDS + 10))
      fi
      sleep .2
    done
  done
  printf 'HARNESS FAIL: exact command unavailable within lookup budget: %s (requested %s)\n' \
    "$label" "$requested" | tee -a "$artifacts/results.log" >&2
  "$driver" --port "$port" text >"$artifacts/$phase-command-palette-failure-ui.txt" 2>/dev/null || true
  return 2
}
