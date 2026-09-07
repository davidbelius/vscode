#!/usr/bin/env bash
# Shared by native and extension GUI cases. Call only at settled checkpoints;
# early-close race stimuli deliberately bypass this gate.
wait_for_workbench() {
  local -a args=(--driver "$driver" --port "$port"
    --host "${remote_authority#ssh-remote+}"
    --output "$artifacts/$phase-readiness.jsonl")
  if [[ -n ${1:-} ]]; then args+=(--previous-generation "$1"); fi
  python3 "$(dirname "${BASH_SOURCE[0]}")/workbench_readiness.py" "${args[@]}"
}

focus_visible_panel_terminal() {
  local evidence="$artifacts/$phase-panel-focus.jsonl" coords
  # Remote connection readiness does not imply terminal revival has finished.
  # This is an input prerequisite after restart, never a delay before a crash.
  python3 "$(dirname "${BASH_SOURCE[0]}")/workbench_readiness.py" \
    --driver "$driver" --port "$port" --host "${remote_authority#ssh-remote+}" \
    --panel-tab --timeout 30 --output "$evidence" || return $?
  coords=$(jq -r 'map(tostring) | join(",")' "${evidence%.jsonl}.selected.json") || return 2
  gui_click "$coords"
}
