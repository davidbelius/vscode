#!/usr/bin/env bash
# Sourced by native-tmux-bidirectional-restart.sh after one native terminal opens.
# No Terminal Sessions commands, state or extension are used.

check_single_client() {
  local sample count ui
  wait_for_tmux_attachment 1
  # A single successful sample could hide a late fallback. Observe the whole
  # settling interval, and reject duplicates rather than waiting them away.
  for sample in $(seq 1 25); do
    ui=$("$driver" --port "$port" eval \
      '(()=>{const visible=s=>[...document.querySelectorAll(s)].filter(e=>e.offsetParent);return {panel:visible(".terminal-tabs-entry").length||visible(".single-terminal-tab").length,editor:visible(".editor-group-container .tabs-container .tab").filter(e=>e.querySelector(".terminal-tab")).length}})()')
    printf '%s\n' "$ui" >>"$artifacts/$phase-topology.txt"
    if ! jq -e '.result.result.value | .panel == 1 and .editor == 0' <<<"$ui" >/dev/null; then
      printf 'FAIL: expected exactly one visible panel terminal in %s\n' "$phase" | tee -a "$artifacts/results.log"
      return 1
    fi
    timeout 10 tmux list-clients -t "=$session" \
      -F '#{session_name}|#{client_pid}|#{client_tty}' \
      >"$artifacts/$phase-clients-$sample.txt"
    count=$(wc -l <"$artifacts/$phase-clients-$sample.txt")
    if [[ $count != 1 ]]; then
      "$driver" --port "$port" text >"$artifacts/$phase-failure-ui.txt"
      printf 'FAIL: %s: one expected terminal, %s attached tmux clients; GUI %s\n' \
        "$phase" "$count" "$ui" | tee -a "$artifacts/results.log"
      return 1
    fi
    sleep 1
  done
}

rename_active_terminal hidden-client-marker
check_single_client
for cycle in 1 2 3; do
  # Exercise both native placements; do not deliberately attach a second client.
  command 'Terminal: Move Terminal into Editor Area'
  wait_for 'panel=none editor=[0-9]*'
  command 'Terminal: Move Terminal into Panel'
  wait_for 'panel=[0-9]* editor=none'
  phase="hidden-client-$cycle-reload"
  old_generation=$("$driver" --port "$port" eval 'performance.timeOrigin' | jq -r '.result.result.value')
  command 'Developer: Reload Window' || true
  ready=false
  for attempt in $(seq 1 120); do
    generation=$("$driver" --port "$port" eval 'performance.timeOrigin' 2>/dev/null | jq -r '.result.result.value // empty') || generation=
    if [[ -n $generation && $generation != "$old_generation" ]]; then
      ready=true
      break
    fi
    sleep 1
  done
  [[ $ready == true ]] || { echo 'HARNESS FAIL: renderer did not reload'; exit 2; }
  wait_for 'panel=[0-9]* editor=none'
  check_single_client

  command 'File: Close Window' || true
  closed=false
  for attempt in $(seq 1 60); do
    if ! curl --max-time 1 -fsS "http://127.0.0.1:$port/json/version" >/dev/null; then
      closed=true
      break
    fi
    sleep 1
  done
  [[ $closed == true ]] || { echo 'HARNESS FAIL: GUI close did not close client'; exit 2; }
  phase="hidden-client-$cycle-close-reopen"
  launch
  wait_for 'panel=[0-9]* editor=none'
  check_single_client
done
printf 'PASS: native terminal has exactly one tmux client through three reload and GUI close/reopen cycles\n' | tee -a "$artifacts/results.log"
