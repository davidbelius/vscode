#!/usr/bin/env bash
set -euo pipefail
script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
scratch=$(mktemp -d)
export STOP_EVENTS="$scratch/events"
trap 'rm -f -- "$STOP_EVENTS"; rmdir -- "$scratch"' EXIT
export XDG_RUNTIME_DIR="$scratch"

observe() {
  printf 'observe %s\n' "$*" >> "$STOP_EVENTS"
  if [[ $1 == capture ]]; then
    [[ $STOP_MODE != capture-error ]] || return 7
    if [[ $STOP_MODE == absent ]]; then echo none
    elif [[ $STOP_MODE == still-running ]]; then echo token
    elif [[ $(rg -c '^observe capture' "$STOP_EVENTS") == 1 ]]; then echo token
    else echo none; fi
  else
    [[ $STOP_MODE != wait-error ]] || return 9
  fi
}
gui_input() {
  printf 'input %s\n' "$*" >> "$STOP_EVENTS"
  [[ $STOP_MODE != input-error ]] || return 8
}
export -f observe gui_input
export VSCODE_EXTERNAL_PROCESS_OBSERVER=observe
export VSCODE_EXTERNAL_GUI_INPUT=gui_input

check() {
  local mode=$1 expected_status=$2 expected_events=$3 status=0
  : > "$STOP_EVENTS"
  STOP_MODE=$mode bash "$script_dir/windows-vm-stop-scoped.sh" >/dev/null 2>&1 || status=$?
  [[ $status == "$expected_status" && $(<"$STOP_EVENTS") == "$expected_events" ]] || {
    printf 'FAIL: %s returned %s, events:\n' "$mode" "$status"
    sed -n '1,12p' "$STOP_EVENTS"
    return 1
  }
}
capture='observe capture --allow-missing'
check absent 0 "$capture"
check success 0 "$capture"$'\ninput crash token\nobserve wait token\n'"$capture"
check capture-error 7 "$capture"
check input-error 8 "$capture"$'\ninput crash token'
check wait-error 9 "$capture"$'\ninput crash token\nobserve wait token'
check still-running 2 "$capture"$'\ninput crash token\nobserve wait token\n'"$capture"
printf 'PASS: scoped stop ordering and failure propagation (6 cases)\n'
