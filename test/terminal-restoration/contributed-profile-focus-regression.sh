#!/usr/bin/env bash
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
# Sourced by the native harness: plain bash, real dropdown clicks, no TS/tmux.

prepare_contributed_profile_fixture() {
  local fixture=${1:-${VSCODE_CONTRIBUTED_PROFILE_FIXTURE:?Pinned minimal fixture required}}
  profile_fixture_id=${2:-vscode-regression-test.contributed-profile-focus}
  profile_fixture_cli=$launcher
  profile_fixture_extensions=$extensions
  if [[ -n $remote_authority ]]; then
    local data=${VSCODE_REMOTE_SERVER_DATA_DIR:?Private server data directory required}
    local commit=${VSCODE_REMOTE_SERVER_COMMIT:?Pinned server commit required}
    profile_fixture_cli=$(python3 "$(dirname "${BASH_SOURCE[0]}")/resolve-server-cli.py" "$data/bin/$commit") || return 2
    profile_fixture_extensions="$data/extensions"
  fi
  profile_fixture_cli_args=(--extensions-dir "$profile_fixture_extensions" --user-data-dir "$base/fixture-install-state")
  local installed
  installed=$("$profile_fixture_cli" "${profile_fixture_cli_args[@]}" --list-extensions) || return 2
  if grep -Fxq "$profile_fixture_id" <<<"$installed"; then
    printf 'HARNESS FAIL: minimal profile fixture already installed; preserve and inspect its owner\n' >&2
    return 2
  fi
  "$profile_fixture_cli" "${profile_fixture_cli_args[@]}" --install-extension "$fixture" >"$artifacts/fixture-install.log" 2>&1 || return 2
  profile_fixture_owned=true
  sha256sum "$fixture" >"$artifacts/fixture-vsix-sha256.txt"
}

cleanup_contributed_profile_fixture() {
  if [[ ${profile_fixture_owned:-false} == true ]]; then
    "$profile_fixture_cli" "${profile_fixture_cli_args[@]}" --uninstall-extension "$profile_fixture_id" >"$artifacts/fixture-uninstall.log" 2>&1 || return 2
    profile_fixture_owned=false
  fi
}

assert_contributed_profile_focus() {
  local expected_count=$1 expected_label=$2 observer observation
  local deadline=$((SECONDS + 30))
  observer=$(sed 's/^export //' "$(dirname "${BASH_SOURCE[0]}")/gui_menu_observation.mjs")
  # Observation only: never select a row or type into a terminal to repair focus.
  while (( SECONDS < deadline )); do
    observation=$("$driver" --port "$port" eval "(()=>{$observer; return observePanelSelection(document)})()") || return 2
    printf '%s\n' "$observation" >>"$artifacts/$phase-selection.jsonl"
    if jq -e --argjson count "$expected_count" --arg label "$expected_label" \
      '.result.result.value | (.tabs | length) == $count and
        ([.tabs[] | select(.active) | .label] == [$label]) and .terminalInputFocused' <<<"$observation" >/dev/null; then
      "$driver" --port "$port" screenshot "$artifacts/$phase.png"
      "$driver" --port "$port" text >"$artifacts/$phase-ui.txt"
      return 0
    fi
    sleep .2
  done
  "$driver" --port "$port" screenshot "$artifacts/$phase-failed.png"
  "$driver" --port "$port" text >"$artifacts/$phase-failed-ui.txt"
  printf 'FAIL: newly contributed terminal %s was not the selected, keyboard-focused terminal (expected %s rows)\n' \
    "$expected_label" "$expected_count" | tee -a "$artifacts/results.log"
  return 1
}

run_contributed_profile_focus_regression() {
  source "$(dirname "${BASH_SOURCE[0]}")/gui-terminal-profile.sh"
  command 'View: Toggle Terminal'
  for profile_number in 1 2; do
    phase="contributed-profile-created-$profile_number"
    before_command_count=$profile_number
    create_terminal_from_profile_gui 'Regression Bash Profile'
    assert_contributed_profile_focus "$((profile_number + 1))" "regression-bash-$profile_number"
  done
  printf 'PASS: each native dropdown creation selects and focuses the new plain-bash terminal without a corrective click\n' |
    tee -a "$artifacts/results.log"
}
