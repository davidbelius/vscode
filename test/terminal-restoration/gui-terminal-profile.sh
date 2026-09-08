#!/usr/bin/env bash
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
# Requires the scenario's read-only driver and native gui_click adapter.
create_terminal_from_profile_gui() {
  local label=${1:?Profile title required} observation coords menu_label
  command 'Terminal: Focus Terminal'
  observation=$("$driver" --port "$port" eval \
    '(()=>{const e=[...document.querySelectorAll(".part.panel [aria-label]")].find(e=>e.offsetParent&&e.getAttribute("aria-label")==="Launch Profile...");if(!e)return null;const r=e.getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2}})()')
  coords=$(jq -r '(.result.result.value // empty) | "\(.x),\(.y)"' <<<"$observation")
  if [[ -z $coords ]]; then
    printf 'HARNESS FAIL: visible terminal profile dropdown not found\n' >&2
    return 2
  fi
  gui_click "$coords"
  menu_label=$(jq -Rn --arg value "$label" '$value')
  coords=
  for _profile_wait in $(seq 1 50); do
    observation=$("$driver" --port "$port" eval \
      "(()=>{const e=[...document.querySelectorAll('.monaco-menu .action-label')].find(e=>e.offsetParent&&[ $menu_label, $menu_label+' (Default)' ].includes(e.textContent.trim()));if(!e)return null;const r=e.getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2}})()" 2>/dev/null || true)
    coords=$(jq -r '(.result.result.value // empty) | "\(.x),\(.y)"' <<<"$observation" 2>/dev/null || true)
    [[ -z $coords ]] || break
    sleep .1
  done
  "$driver" --port "$port" screenshot "$artifacts/profile-menu-$before_command_count.png"
  "$driver" --port "$port" text >"$artifacts/profile-menu-$before_command_count.txt"
  if [[ -z $coords ]]; then
    printf 'HARNESS FAIL: exact visible profile menu item %s not found\n' "$label" >&2
    return 2
  fi
  # Real OS mouse input. Never DOM click or an internal VS Code command.
  gui_click "$coords"
}

