#!/usr/bin/env bash
# Sourced by the native GUI harness. Deliberately close a new renderer before
# waiting for terminal restoration, unlike the settled-close acceptance case.
# No Terminal Sessions installation or internal workbench invocation is used.

for name in rapid-close-a rapid-close-b rapid-close-c; do
  create_terminal
  rename_active_terminal "$name"
done
wait_for 'panel=[0-9]*,[0-9]*,[0-9]* editor=none'
layout_pattern='panel=[0-9]*,[0-9]*,[0-9]* editor=none'
if [[ ${VSCODE_RAPID_CLOSE_MIXED_WORKSPACE:-0} == 1 ]]; then
  command 'Terminal: Move Terminal into Editor Area'
  layout_pattern='panel=[0-9]*,[0-9]* editor=[0-9]*'
  wait_for "$layout_pattern"
  workspace_file="$workspace/rapid-close-mixed.code-workspace"
  before_save_generation=$("$driver" --port "$port" eval 'performance.timeOrigin' | jq -r '.result.result.value')
  save_workspace_as_gui "$workspace_file"
  workspace=$workspace_file
  if [[ -n $remote_authority ]]; then
    save_ready=false
    for attempt in $(seq 1 240); do
      generation=$("$driver" --port "$port" eval 'performance.timeOrigin' 2>/dev/null |
        jq -r '.result.result.value // empty') || generation=
      if [[ -n $generation && $generation != "$before_save_generation" ]]; then
        save_ready=true
        break
      fi
      sleep .25
    done
    [[ $save_ready == true ]] || { echo 'HARNESS FAIL: remote Save Workspace As did not reload'; exit 2; }
  fi
  wait_for "$layout_pattern"
fi
phase=rapid-close-before-reload
assert_exact_native_clients 3
"$driver" --port "$port" text >"$artifacts/$phase-ui.txt"
old_generation=$("$driver" --port "$port" eval 'performance.timeOrigin' | jq -r '.result.result.value')
if [[ -n $external_launch ]]; then
  [[ -n ${VSCODE_EXTERNAL_PROCESS_OBSERVER:-} ]] || { echo 'HARNESS FAIL: missing external process observer'; exit 2; }
  original_process_token=$("$VSCODE_EXTERNAL_PROCESS_OBSERVER" capture)
else
  original_client_pid=$(ps -u "$(id -u)" -o pid=,args= |
    awk -v binary="$binary" -v profile="$profile" '$2 == binary && index($0, " --type=") == 0 && index($0, profile) > 0 { print $1 }')
  [[ $original_client_pid =~ ^[0-9]+$ ]] || { echo 'HARNESS FAIL: expected one scoped desktop process'; exit 2; }
fi
command 'Developer: Reload Window' || true
ready=false
for attempt in $(seq 1 120); do
  generation=$("$driver" --port "$port" eval 'performance.timeOrigin' 2>/dev/null |
    jq -r '.result.result.value // empty') || generation=
  if [[ -n $generation && $generation != "$old_generation" ]]; then
    ready=true
    break
  fi
  sleep .1
done
[[ $ready == true ]] || { echo 'HARNESS FAIL: no new renderer generation'; exit 2; }
phase=rapid-close-during-reload
"$driver" --port "$port" text >"$artifacts/$phase-ui.txt" 2>/dev/null || true
# The VS Code keybinding registry may not exist in the new renderer yet.
# Use the native window-manager close action, equivalent to its titlebar X.
gui_shortcut alt+f4
closed=false
for attempt in $(seq 1 120); do
  if ! curl --max-time 1 -fsS "http://127.0.0.1:$port/json/version" >/dev/null 2>&1; then
    closed=true
    break
  fi
  sleep .25
done
[[ $closed == true ]] || { echo 'HARNESS FAIL: GUI close did not close the window'; exit 2; }
if [[ -n $external_launch ]]; then
  "$VSCODE_EXTERNAL_PROCESS_OBSERVER" wait "$original_process_token"
else
  exited=false
  for attempt in $(seq 1 240); do
    if ! kill -0 "$original_client_pid" 2>/dev/null; then
      exited=true
      break
    fi
    sleep .25
  done
  [[ $exited == true ]] || { echo 'HARNESS FAIL: original desktop did not finish normal shutdown'; exit 2; }
fi
# No forced cleanup between GUI close and reopen: do not introduce a crash
# while normal shutdown is still saving state.
phase=rapid-close-after-reopen
launch
wait_for "$layout_pattern"
assert_exact_native_clients 3
"$driver" --port "$port" text >"$artifacts/$phase-ui.txt"
printf 'PASS: three native terminals survived reload followed by immediate GUI close/reopen (mixed-workspace=%s)\n' "${VSCODE_RAPID_CLOSE_MIXED_WORKSPACE:-0}" |
  tee -a "$artifacts/results.log"
