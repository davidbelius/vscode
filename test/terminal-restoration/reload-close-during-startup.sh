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
  if [[ ${VSCODE_RAPID_CLOSE_INITIAL_WORKSPACE_FILE:-0} != 1 ]]; then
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
fi
phase=rapid-close-before-reload
assert_exact_native_clients 3
"$driver" --port "$port" text >"$artifacts/$phase-ui.txt"
"$driver" --port "$port" screenshot "$artifacts/$phase-ui.png"
old_generation=$("$driver" --port "$port" eval 'performance.timeOrigin' | jq -r '.result.result.value')
if [[ -n $external_launch ]]; then
  [[ -n ${VSCODE_EXTERNAL_PROCESS_OBSERVER:-} ]] || { echo 'HARNESS FAIL: missing external process observer'; exit 2; }
  original_process_token=$("$VSCODE_EXTERNAL_PROCESS_OBSERVER" capture)
else
  process_observer="$(dirname "${BASH_SOURCE[0]}")/desktop-process-observer.py"
  original_process_token=$(python3 "$process_observer" capture --executable "$binary" --profile "$profile")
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
# An explicit timing probe distinguishes closing before the remote backend is
# available from closing while it is consuming restoration state. The default
# keeps the original immediate-close stimulus; this is not an acceptance wait.
if [[ ${VSCODE_RAPID_CLOSE_DELAY_SECONDS:-0} != 0 ]]; then
  delay=${VSCODE_RAPID_CLOSE_DELAY_SECONDS}
  [[ $delay =~ ^(([0-9]|[12][0-9])(\.[0-9]+)?|30(\.0+)?)$ ]] || {
    echo 'HARNESS FAIL: close delay must be a number from 0 through 30 seconds'; exit 2;
  }
  printf 'Timing probe: closing %s seconds after new renderer\n' "$delay" | tee -a "$artifacts/results.log"
  sleep "$delay"
fi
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
  python3 "$process_observer" wait "$original_process_token"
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
"$driver" --port "$port" screenshot "$artifacts/$phase-ui.png"
# Observe initial painting without sending input or changing the close race.
# Keep the first frame above: a later prompt must not erase a blank first frame.
sleep 5
"$driver" --port "$port" text >"$artifacts/$phase-no-input-5s-ui.txt"
"$driver" --port "$port" screenshot "$artifacts/$phase-no-input-5s-ui.png"
