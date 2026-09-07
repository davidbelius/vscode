#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/graceful-test-window-close.sh"
artifacts=$(mktemp -d)
events="$artifacts/events"
trap 'rm -f -- "$events" "$artifacts/results.log"; rmdir -- "$artifacts"' EXIT
external_launch=mock
VSCODE_EXTERNAL_PROCESS_OBSERVER=observe_process
phase=unit
failure=
observe_process() {
  printf '%s\n' "$1" >>"$events"
  [[ $failure != "$1" ]] || return 1
  [[ $1 != capture ]] || printf 'process-token\n'
}
gui_shortcut() {
  printf 'input:%s\n' "$1" >>"$events"
  [[ $failure != input ]]
}
kill_build() { echo 'Unexpected forced cleanup' >&2; return 99; }
for failure in none capture input wait; do
  : >"$events"
  if close_test_window_gracefully >/dev/null; then
    [[ $failure == none ]] || exit 1
  else
    status=$?
    [[ $failure != none && $status == 2 ]] || exit 1
  fi
  actual=$(paste -sd, "$events")
  case $failure in
    none|wait) expected='capture,input:alt+f4,wait' ;;
    capture) expected=capture ;;
    input) expected='capture,input:alt+f4' ;;
  esac
  [[ $actual == "$expected" ]] || { printf 'Expected %s, got %s\n' "$expected" "$actual"; exit 1; }
done
printf 'PASS: GUI close input ordering and failure propagation (4 cases)\n'
