#!/usr/bin/env bash
# Sourced by native and extension GUI harnesses. CDP only locates the input;
# replacement uses native mouse/keyboard events, with no internal UI invocation.
gui_replace_palette_query() {
  local text=$1 input payload coords
  input=$("$driver" --port "$port" eval \
    '(()=>{const e=[...document.querySelectorAll(".quick-input-widget input")].find(e=>e.offsetParent&&(e.value||"").startsWith(">"));if(!e)return null;const r=e.getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2}})()' \
    2>/dev/null) || return 2
  payload=$(jq -ce --arg text "$text" '.result.result.value | select(. != null) | . + {text:$text}' <<<"$input") || return 2
  if [[ -n $external_gui_input ]]; then
    "$external_gui_input" replace_input "$payload"
  else
    coords=$(jq -r '"\(.x),\(.y)"' <<<"$payload")
    gui_click "$coords"
    gui_shortcut ctrl+a
    gui_type "$text"
  fi
}
