#!/usr/bin/env bash
# Sourced by the native GUI harness. Deliberately close a new renderer before
# waiting for terminal restoration, unlike the settled-close acceptance case.
# No Terminal Sessions installation or internal workbench invocation is used.

for name in rapid-close-a rapid-close-b rapid-close-c; do
  create_terminal
  rename_active_terminal "$name"
done
wait_for 'panel=[0-9]*,[0-9]*,[0-9]* editor=none'
phase=rapid-close-before-reload
assert_exact_native_clients 3
"$driver" --port "$port" text >"$artifacts/$phase-ui.txt"
old_generation=$("$driver" --port "$port" eval 'performance.timeOrigin' | jq -r '.result.result.value')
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
# No forced cleanup between GUI close and reopen: do not introduce a crash
# while normal shutdown is still saving state.
phase=rapid-close-after-reopen
launch
reveal_panel_if_hidden
wait_for 'panel=[0-9]*,[0-9]*,[0-9]* editor=none'
assert_exact_native_clients 3
"$driver" --port "$port" text >"$artifacts/$phase-ui.txt"
printf 'PASS: three native panel terminals survived reload followed by immediate GUI close/reopen\n' |
  tee -a "$artifacts/results.log"
