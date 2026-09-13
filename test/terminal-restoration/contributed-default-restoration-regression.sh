#!/usr/bin/env bash
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
# Public profile API and native GUI only; no Terminal Sessions or tmux process.

contributed_default_labels() {
  local observer
  observer=$(sed 's/^export //' "$(dirname "${BASH_SOURCE[0]}")/gui_menu_observation.mjs")
  "$driver" --port "$port" eval "(()=>{$observer;return visibleTerminalLabels(document)})()" |
    jq -ce '.result.result.value'
}

wait_for_contributed_default_fixture() {
  local observation='[]' deadline=$((SECONDS + ${1:-30})) pending_captured=false
  while :; do
    observation=$(contributed_default_labels) || return 2
    printf '%s\n' "$observation" >>"$artifacts/default-profile-created-labels.jsonl"
    printf '%s\n' "$observation" >"$artifacts/default-profile-created-labels.json"
    if jq -e 'length == 1 and .[0].kind == "single" and
      (.[0].label | test("^regression-bash-1(?: - workspace)?$"))' <<<"$observation" >/dev/null; then
      "$driver" --port "$port" screenshot "$artifacts/default-profile-created.png" || return 2
      return 0
    fi
    # Only an absent/empty initial title is pending. Never wait away a wrong
    # nonempty profile name, extra terminal, or malformed observation.
    if ! jq -e 'length == 0 or (length == 1 and .[0].kind == "single" and .[0].label == "")' \
      <<<"$observation" >/dev/null || (( SECONDS >= deadline )); then
      "$driver" --port "$port" screenshot "$artifacts/default-profile-created-failed.png" || return 2
      printf 'HARNESS FAIL: contributed default did not create the intended plain-bash fixture: %s\n' "$observation" >&2
      return 2
    fi
    if [[ $pending_captured == false ]]; then
      "$driver" --port "$port" screenshot "$artifacts/default-profile-created-pending.png" || return 2
      pending_captured=true
    fi
    sleep .2
  done
}

assert_contributed_default_restoration() {
  local expected=$1 actual deadline=$((SECONDS + 30))
  # Readiness only: do not create/focus a replacement or retry the restart.
  while (( SECONDS < deadline )); do
    actual=$(contributed_default_labels) || return 2
    printf '%s\n' "$actual" >>"$artifacts/$phase-labels.jsonl"
    [[ $actual == "$expected" ]] && break
    sleep .2
  done
  "$driver" --port "$port" screenshot "$artifacts/$phase.png" || return 2
  "$driver" --port "$port" text >"$artifacts/$phase-ui.txt" || return 2
  if [[ $actual != "$expected" ]]; then
    printf 'FAIL: %s replaced the renamed panel: expected %s; observed %s\n' \
      "$phase" "$expected" "$actual" | tee -a "$artifacts/results.log"
    return 1
  fi
}

run_contributed_default_restoration_regression() {
  local observation coords deadline expected
  phase=default-profile-selection
  command 'Terminal: Select Default Profile' || return 2
  deadline=$((SECONDS + 15))
  coords=
  while (( SECONDS < deadline )); do
    observation=$("$driver" --port "$port" eval \
      '(()=>{const rows=[...document.querySelectorAll(".quick-input-list .monaco-list-row")].filter(e=>e.offsetParent&&e.innerText.trim()==="Regression Bash Profile");if(rows.length!==1)return null;const r=rows[0].getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2}})()') || return 2
    coords=$(jq -r '(.result.result.value // empty) | "\(.x),\(.y)"' <<<"$observation")
    [[ -n $coords ]] && break
    sleep .2
  done
  printf '%s\n' "$observation" >"$artifacts/$phase.json"
  if [[ -z $coords ]]; then
    printf 'HARNESS FAIL: exact Regression Bash Profile default picker row missing\n' >&2
    return 2
  fi
  gui_click "$coords" || return 2
  phase=default-profile-created
  command 'View: Toggle Terminal' || return 2
  wait_for_rendered_panel_instance || return 1
  wait_for_contributed_default_fixture || return 2
  rename_active_terminal retained-panel || return 2
  # Mark the ordinary shell as interacted with, avoiding the intentional
  # no-input serialization policy. Focus is setup, not the regression oracle:
  # an unfixed contributed-profile focus issue must not prevent this independent
  # restoration test from reaching its restart stimulus.
  phase=default-profile-marker-focus
  command 'Terminal: Focus Terminal' || return 2
  deadline=$((SECONDS + 15))
  while (( SECONDS < deadline )); do
    observation=$("$driver" --port "$port" eval \
      '({tag:document.activeElement?.tagName,label:document.activeElement?.getAttribute("aria-label"),focused:document.activeElement?.classList.contains("xterm-helper-textarea") === true})') || return 2
    printf '%s\n' "$observation" >>"$artifacts/$phase.jsonl"
    jq -e '.result.result.value | .focused and (.label | startswith("Terminal ") and contains(", retained-panel"))' <<<"$observation" >/dev/null && break
    sleep .2
  done
  if ! jq -e '.result.result.value | .focused and (.label | startswith("Terminal ") and contains(", retained-panel"))' <<<"$observation" >/dev/null; then
    "$driver" --port "$port" screenshot "$artifacts/$phase-failed.png" || return 2
    printf 'HARNESS FAIL: renamed panel did not receive GUI focus before marker input\n' >&2
    return 2
  fi
  gui_type "printf 'contributed-default-marker\\n'" || return 2
  gui_shortcut enter || return 2
  expected=$(contributed_default_labels) || return 2
  if ! jq -e 'length == 1 and .[0].kind == "single" and
    (.[0].label | test("^retained-panel(?: - workspace)?$"))' <<<"$expected" >/dev/null; then
    printf 'HARNESS FAIL: initial renamed single-panel fixture not established: %s\n' "$expected" >&2
    return 2
  fi
  printf '%s\n' "$expected" >"$artifacts/default-profile-before-labels.json"
  assert_contributed_default_restoration "$expected" || return $?
  phase=default-profile-after-reload
  command 'Developer: Reload Window' || return 2
  wait_for_workbench || return 2
  assert_contributed_default_restoration "$expected" || return $?
  phase=default-profile-after-full-reopen
  close_test_window_gracefully || return 2
  launch || return 2
  assert_contributed_default_restoration "$expected" || return $?
  printf 'PASS: contributed default did not replace the renamed panel on reload or full reopen\n' |
    tee -a "$artifacts/results.log"
}
