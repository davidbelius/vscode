#!/usr/bin/env bash
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
# Public-API fixture; native GUI commands and trash clicks, read-only DOM.

validate_disposal_report() {
  local count=$1 closed=$2 text=$3 index expected='' record
  for index in $(seq 1 "$count"); do
    if [[ $index -lt $count || $closed == true ]]; then
      record="disposal-probe-$index opened=1 closeCalls=1 terminalClosed=true liveTerminal=false subscriptions write=0 close=0 dimensions=0 name=0"
    else
      record="disposal-probe-$index opened=1 closeCalls=0 terminalClosed=false liveTerminal=true subscriptions write=1 close=1 dimensions=1 name=1"
    fi
    expected+="${expected:+ }$record"
  done
  text=$(printf '%s' "$text" | tr '\n\r\t' '   ' | tr -s ' ' | sed 's/^ //;s/ $//')
  [[ $text == "$expected" ]]
}

disposal_report() {
  local count=$1 closed=$2 observation text expected index
  command 'Regression: Show Disposal Report'
  local deadline=$((SECONDS + 20))
  while (( SECONDS < deadline )); do
    observation=$("$driver" --port "$port" eval '(()=>[...document.querySelectorAll(".monaco-editor .view-lines")].filter(e=>e.offsetParent).map(e=>e.innerText).join("\n").replace(/\u00a0/g," "))()') || return 2
    text=$(jq -r '.result.result.value // ""' <<<"$observation")
    [[ $text == *"disposal-probe-$count"* ]] && break
    sleep .1
  done
  printf '%s\n' "$observation" >"$artifacts/$phase-report.json"
  "$driver" --port "$port" screenshot "$artifacts/$phase.png"
  if ! validate_disposal_report "$count" "$closed" "$text"; then
    printf 'FAIL: visible disposal report differs (count=%s closed=%s)\n' "$count" "$closed" | tee -a "$artifacts/results.log"
    return 1
  fi
}

run_pseudoterminal_disposal_regression() {
  local number observation coords
  for number in 1 2; do
    command 'Regression: Create Disposal Terminal'
    phase="disposal-$number-open"
    disposal_report "$number" false
    command 'Terminal: Focus Terminal'
    # The active terminal is the one just created; locate only its visible
    # panel toolbar trash action. Do not execute commands through DevTools.
    observation=$("$driver" --port "$port" eval '(()=>{const a=[...document.querySelectorAll(".part.panel [aria-label]")].filter(e=>e.offsetParent&&/^Kill Terminal(?:\s|$)/.test(e.getAttribute("aria-label")));if(a.length!==1)return null;const r=a[0].getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2}})()') || return 2
    printf '%s\n' "$observation" >"$artifacts/disposal-$number-trash.json"
    coords=$(jq -r '(.result.result.value // empty) | "\(.x),\(.y)"' <<<"$observation")
    if [[ -z $coords ]]; then
      printf 'HARNESS FAIL: exactly one visible active-terminal trash button required\n' >&2
      return 2
    fi
    gui_click "$coords"
    phase="disposal-$number-closed"
    disposal_report "$number" true
  done
  printf 'PASS: two GUI-closed custom terminals released every public event subscription\n' | tee -a "$artifacts/results.log"
}
