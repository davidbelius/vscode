#!/usr/bin/env bash
# Sourced diagnostic reduction: interrupt process revival, without Save As.
# All state changes use native GUI input. No extension or storage injection.
for name in reopen-close-a reopen-close-b reopen-close-c; do
  create_terminal
  rename_active_terminal "$name"
done
pattern='panel=[0-9]*,[0-9]*,[0-9]* editor=none'
wait_for "$pattern"
assert_exact_native_clients 3
"$driver" --port "$port" screenshot "$artifacts/before-first-close.png"
phase=first-normal-close
close_test_window_gracefully
phase=interrupt-revival
VSCODE_LAUNCH_RETURN_AT_RENDERER=1 launch
if [[ ${VSCODE_REOPEN_WAIT_FOR_TERMINALS:-0} == 1 ]]; then
  wait_for "$pattern"
  assert_exact_native_clients 3
  "$driver" --port "$port" screenshot "$artifacts/settled-before-second-close.png"
  printf 'Settled control: all three terminals attached before second close\n' | tee -a "$artifacts/results.log"
fi
delay=${VSCODE_REOPEN_CLOSE_DELAY_SECONDS:-4}
[[ $delay =~ ^([0-9]|[12][0-9]|30)$ ]] || {
  echo 'HARNESS FAIL: reopen-close delay must be an integer from 0 through 30'; exit 2;
}
sleep "$delay"
"$driver" --port "$port" text >"$artifacts/before-second-close-ui.txt" 2>/dev/null || true
printf 'Reopen timing probe: close after %ss from DevTools readiness\n' "$delay" | tee -a "$artifacts/results.log"
close_test_window_gracefully
phase=after-second-close
launch
command 'Terminal: Focus Terminal'
wait_for "$pattern"
assert_exact_native_clients 3
if ! "$driver" --port "$port" eval \
  '["reopen-close-a","reopen-close-b","reopen-close-c"].every(name=>[...document.querySelectorAll(".terminal-tabs-entry,.single-terminal-tab")].filter(e=>e.offsetParent).some(e=>e.textContent.includes(name)))' \
  | jq -e '.result.result.value == true' >/dev/null; then
  printf 'FAIL: original panel terminal names were not all restored\n' | tee -a "$artifacts/results.log"
  exit 1
fi
"$driver" --port "$port" screenshot "$artifacts/after-second-close.png"
printf 'PASS: three named native terminals survived close during process revival\n' | tee -a "$artifacts/results.log"
