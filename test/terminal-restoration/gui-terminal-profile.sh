#!/usr/bin/env bash
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
# Requires the scenario's read-only driver and native gui_click adapter.

focus_new_profile_terminal() {
  local expected=${1:?Expected visible count required} observation coords observer
  local deadline=$((SECONDS + 30))
  observer=$(sed 's/^export //' "$(dirname "${BASH_SOURCE[0]}")/gui_menu_observation.mjs")
  while (( SECONDS < deadline )); do
    observation=$("$driver" --port "$port" eval \
      "(()=>{$observer;return visiblePanelTabs(document)})()" 2>/dev/null || true)
    coords=$(jq -r --argjson count "$expected" '.result.result.value |
      if length == $count then last | "\(.x),\(.y)" else empty end' <<<"$observation" 2>/dev/null || true)
    if [[ -n $coords ]]; then
      printf '%s\n' "$observation" >"$artifacts/profile-created-$expected.json"
      gui_click "$coords"
      return 0
    fi
    sleep .1
  done
  printf 'HARNESS FAIL: new profile terminal did not become a visible row before rename\n' >&2
  return 2
}

create_terminal_from_profile_gui() {
  local label=${1:?Profile title required} observation coords menu_observer
  command 'Terminal: Focus Terminal'
  observation=$("$driver" --port "$port" eval \
    '(()=>{const e=[...document.querySelectorAll(".part.panel [aria-label]")].find(e=>e.offsetParent&&e.getAttribute("aria-label")==="Launch Profile...");if(!e)return null;const r=e.getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2}})()')
  coords=$(jq -r '(.result.result.value // empty) | "\(.x),\(.y)"' <<<"$observation")
  if [[ -z $coords ]]; then
    printf 'HARNESS FAIL: visible terminal profile dropdown not found\n' >&2
    return 2
  fi
  gui_click "$coords"
  menu_observer=$(sed 's/^export //' "$(dirname "${BASH_SOURCE[0]}")/gui_menu_observation.mjs")
  coords=
  for _profile_wait in $(seq 1 50); do
    observation=$("$driver" --port "$port" eval \
      "(()=>{$menu_observer; return visibleMenuItems(document)})()" 2>/dev/null || true)
    coords=$(jq -r --arg label "$label" '[.result.result.value[]? |
      select(.label == $label or .label == ($label + " (Default)"))] |
      if length == 1 then .[0] | "\(.x),\(.y)" else empty end' <<<"$observation" 2>/dev/null || true)
    [[ -z $coords ]] || break
    sleep .1
  done
  "$driver" --port "$port" targets >"$artifacts/profile-menu-$before_command_count-targets.json"
  "$driver" --port "$port" screenshot "$artifacts/profile-menu-$before_command_count.png"
  printf '%s\n' "$observation" >"$artifacts/profile-menu-$before_command_count.json"
  "$driver" --port "$port" text >"$artifacts/profile-menu-$before_command_count.txt"
  if [[ -z $coords ]]; then
    printf 'HARNESS FAIL: exact visible profile menu item %s not found\n' "$label" >&2
    return 2
  fi
  # Real OS mouse input. Never DOM click or an internal VS Code command.
  gui_click "$coords"
}
