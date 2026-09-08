#!/usr/bin/env bash
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root.
# Shared native GUI Settings control. No storage edits or DOM activation.

gui_observe_workspace_setting() {
  local response
  response=$("$driver" --port "$port" eval \
    "(()=>{$settings_observer;return observeWorkspaceSetting(document,$settings_json)})()") || return 2
  printf '%s\n' "$response" >"$artifacts/$phase-settings-$settings_stage.json"
  jq -e '.result.exceptionDetails == null and (.result.result.value |
    (.roots | type == "number") and (.search | type == "array") and
    (.workspace | type == "array") and (.checkbox | type == "array"))' \
    <<<"$response" >/dev/null || return 2
  settings_state=$(jq -c '.result.result.value' <<<"$response")
}

gui_wait_workspace_setting() {
  local predicate=$1 deadline=$((SECONDS + 15))
  while (( SECONDS < deadline )); do
    gui_observe_workspace_setting || return 2
    if jq -e --arg query "$settings_query" --argjson wanted "$settings_value" \
      "$predicate" <<<"$settings_state" >/dev/null; then return 0; fi
    sleep .2
  done
  printf 'HARNESS FAIL: Settings %s acknowledgement missing; input will not be replayed\n' "$settings_stage" >&2
  return 2
}

set_workspace_boolean_setting() {
  local setting=$1 settings_value=$2 settings_observer settings_json settings_state settings_stage=search
  local settings_query="@id:$setting" coords payload
  [[ $setting =~ ^[A-Za-z][A-Za-z0-9_.]*$ && $settings_value =~ ^(true|false)$ ]] || return 2
  settings_json=$(jq -Rn --arg setting "$setting" '$setting')
  settings_observer=$(sed 's/^export //' "$(dirname "${BASH_SOURCE[0]}")/gui_settings_observation.mjs")
  command 'Preferences: Open Settings (UI)' || return 2
  gui_wait_workspace_setting '.roots == 1 and (.search | length == 1)' || return 2
  payload=$(jq -c --arg text "$settings_query" '.search[0] + {text:$text}' <<<"$settings_state")
  if [[ -n ${external_gui_input:-} ]]; then
    "$external_gui_input" replace_input "$payload" || return 2
  else
    coords=$(jq -r '.search[0] | "\(.x),\(.y)"' <<<"$settings_state")
    gui_click "$coords" || return 2
    gui_shortcut ctrl+a || return 2
    gui_type "$settings_query" || return 2
  fi
  settings_stage=query
  gui_wait_workspace_setting '.roots == 1 and (.search | length == 1) and .search[0].value == $query' || return 2
  settings_stage=scope
  gui_wait_workspace_setting '.roots == 1 and (.workspace | length == 1)' || return 2
  if ! jq -e '.workspace[0].selected == true' <<<"$settings_state" >/dev/null; then
    coords=$(jq -r '.workspace[0] | "\(.x),\(.y)"' <<<"$settings_state")
    gui_click "$coords" || return 2
  fi
  gui_wait_workspace_setting '(.workspace | length == 1) and .workspace[0].selected == true' || return 2
  settings_stage=checkbox
  gui_wait_workspace_setting '.roots == 1 and (.search | length == 1) and .search[0].value == $query and
    (.workspace | length == 1) and .workspace[0].selected == true and
    (.checkbox | length == 1) and .checkbox[0].disabled == false' || return 2
  if ! jq -e --argjson wanted "$settings_value" '.checkbox[0].checked == $wanted' <<<"$settings_state" >/dev/null; then
    coords=$(jq -r '.checkbox[0] | "\(.x),\(.y)"' <<<"$settings_state")
    gui_click "$coords" || return 2
  fi
  settings_stage=changed
  gui_wait_workspace_setting '.roots == 1 and (.search | length == 1) and .search[0].value == $query and
    (.workspace | length == 1) and .workspace[0].selected == true and
    (.checkbox | length == 1) and .checkbox[0].checked == $wanted' || return 2
  printf 'Workspace setting %s is visibly %s; Settings left open for inspection.\n' "$setting" "$settings_value"
}
