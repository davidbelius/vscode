#!/usr/bin/env bash
# Sourced by GUI harnesses. No process signal or Browser.close is a graceful
# test stimulus: use native input and prove the original desktop exited.
close_test_window_gracefully() {
  local token observer
  if [[ -n $external_launch ]]; then
    observer=${VSCODE_EXTERNAL_PROCESS_OBSERVER:?Missing external process observer}
    token=$("$observer" capture) || return 2
  else
    observer="$(dirname "${BASH_SOURCE[0]}")/desktop-process-observer.py"
    token=$(python3 "$observer" capture --executable "$binary" --profile "$profile") || return 2
  fi
  gui_shortcut alt+f4 || return 2
  if [[ -n $external_launch ]]; then
    "$observer" wait "$token" || return 2
  else
    python3 "$observer" wait "$token" || return 2
  fi
  printf 'PASS: normal GUI close completed (%s)\n' "$phase" >>"$artifacts/results.log"
}

restart_test_build() {
  if [[ ${VSCODE_RESTART_MODE:-hard} == graceful ]]; then
    close_test_window_gracefully
  else
    kill_build
  fi
}
