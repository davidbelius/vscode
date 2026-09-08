#!/usr/bin/env bash
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root for license information.
# Explicit manual input, using the scenario's already-qualified GUI/lifecycle
# functions. No scripted exploration, product assertions, or acceptance claim.
operator_capture_os() {
  local token result remote_image expected_hash
  if [[ -z ${external_gui_input:-} || -z ${VSCODE_EXTERNAL_PROCESS_OBSERVER:-} ]]; then
    printf 'OS pixel capture currently requires the Windows adapter.\n' >&2
    return 2
  fi
  token=$("$VSCODE_EXTERNAL_PROCESS_OBSERVER" capture) || return 2
  result=$("$external_gui_input" capture_os "$token") || return 2
  printf '%s\n' "$result" >"$artifacts/$phase-native.json"
  remote_image=$(jq -er '.capture.path' <<<"$result") || return 2
  remote_image=${remote_image//\\//}
  expected_hash=$(jq -er '.capture.sha256' <<<"$result") || return 2
  scp -q -i "$VSCODE_WINDOWS_KEY" -o BatchMode=yes -o IdentitiesOnly=yes \
    -o StrictHostKeyChecking=yes -o ConnectTimeout=10 \
    "$VSCODE_WINDOWS_VM:$remote_image" "$artifacts/$phase.png" || return 2
  [[ $(sha256sum "$artifacts/$phase.png" | cut -d ' ' -f1) == "$expected_hash" ]] || return 2
}

operator_workbench() {
  local root=${VSCODE_OPERATOR_ROOT:?Missing operator run root}
  local protocol="$(dirname "${BASH_SOURCE[0]}")/operator_workbench.py"
  local request_id action value status window_state=open
  local -a fields
  python3 "$protocol" ready "$root" "$$" "$port" "$workspace" "$base" "$artifacts"
  while true; do
    if [[ ! -f $root/operator/pending.json ]]; then
      sleep .2
      continue
    fi
    # Claim and validate before decoding; no shell eval, even for typed text.
    python3 "$protocol" take "$root"
    mapfile -d '' -t fields < <(python3 "$protocol" fields "$root")
    [[ ${#fields[@]} == 3 ]] || return 2
    request_id=${fields[0]}; action=${fields[1]}; value=${fields[2]}
    phase="operator-$request_id-$action"
    status=0
    case $action in
      command) command "$value" >"$artifacts/$phase.log" 2>&1 || status=$? ;;
      shortcut) gui_shortcut "$value" >"$artifacts/$phase.log" 2>&1 || status=$? ;;
      type) gui_type "$value" >"$artifacts/$phase.log" 2>&1 || status=$? ;;
      click) gui_click "$value" >"$artifacts/$phase.log" 2>&1 || status=$? ;;
      drag) gui_drag "$value" >"$artifacts/$phase.log" 2>&1 || status=$? ;;
      workspace-setting)
        source "$(dirname "${BASH_SOURCE[0]}")/gui-settings.sh"
        set_workspace_boolean_setting "${value%=*}" "${value##*=}" >"$artifacts/$phase.log" 2>&1 || status=$?
        ;;
      wait-ready) wait_for_workbench >"$artifacts/$phase.log" 2>&1 || status=$? ;;
      close)
        close_test_window_gracefully >"$artifacts/$phase.log" 2>&1 || status=$?
        [[ $status != 0 ]] || window_state=closed
        ;;
      crash)
        kill_build >"$artifacts/$phase.log" 2>&1 || status=$?
        [[ $status != 0 ]] || window_state=closed
        ;;
      reopen)
        [[ -z $value ]] || workspace=$value
        launch >"$artifacts/$phase.log" 2>&1 || status=$?
        [[ $status != 0 ]] || window_state=open
        ;;
      capture)
        "$driver" --port "$port" screenshot "$artifacts/$phase.png" >"$artifacts/$phase.log" 2>&1 || status=$?
        "$driver" --port "$port" text >"$artifacts/$phase.txt" 2>>"$artifacts/$phase.log" || status=$?
        ;;
      capture-os) operator_capture_os >"$artifacts/$phase.log" 2>&1 || status=$? ;;
      finish) ;;
      *) status=2 ;;
    esac
    python3 "$protocol" complete "$root" "$status" "$window_state" "$workspace"
    # Unexpected input/lifecycle failures must stop this attempt for diagnosis,
    # not become unrecorded retries during free-form exploration.
    [[ $status == 0 ]] || return 2
    if [[ $action == finish ]]; then
      printf 'Operator session complete; no automatic product acceptance. Exit trap performs scoped cleanup.\n'
      return 0
    fi
  done
}
