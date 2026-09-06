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
      # Preserve duration and process evidence: a late detach/reconnect may
      # produce a transient mismatch. A persistent extra client must not be
      # inferred from a single sample immediately after renderer readiness.
      for followup in $(seq 1 30); do
        sleep 1
        timeout 10 tmux list-clients -t "=$session" \
          -F '#{session_name}|#{client_pid}|#{client_tty}' \
          >"$artifacts/$phase-extra-client-followup-$followup.txt"
      done
      count=$(wc -l <"$artifacts/$phase-extra-client-followup-30.txt")
      ps -u "$(id -u)" -o pid,ppid,lstart,args >"$artifacts/$phase-processes.txt"
      if [[ $count == 1 ]]; then
        printf 'Transient client-count mismatch resolved: %s\n' "$phase" >>"$artifacts/results.log"
        continue
      fi
      "$driver" --port "$port" text >"$artifacts/$phase-failure-ui.txt"
      "$driver" --port "$port" screenshot "$artifacts/$phase-failure.png"
      printf 'FAIL: %s: one expected terminal, %s attached tmux clients; GUI %s\n' \
        "$phase" "$count" "$ui" | tee -a "$artifacts/results.log"
      return 1
    fi
    sleep 1
  done
}

rename_active_terminal hidden-client-marker
check_single_client
for cycle in $(seq 1 "${VSCODE_HIDDEN_CLIENT_CYCLES:-3}"); do
  # Exercise both native placements; do not deliberately attach a second client.
  if [[ ${VSCODE_HIDDEN_CLIENT_MOVE:-1} == 1 ]]; then
    command 'Terminal: Move Terminal into Editor Area'
    wait_for 'panel=none editor=[0-9]*'
    command 'Terminal: Move Terminal into Panel'
    wait_for 'panel=[0-9]* editor=none'
  fi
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

  # Native Close Window shortcut avoids fuzzy palette results. Verify the
  # client actually exits below; sending the keystroke alone is not success.
  gui_shortcut ctrl+shift+w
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
printf 'PASS: native terminal has exactly one tmux client through %s reload and GUI close/reopen cycles (move=%s)\n' "${VSCODE_HIDDEN_CLIENT_CYCLES:-3}" "${VSCODE_HIDDEN_CLIENT_MOVE:-1}" | tee -a "$artifacts/results.log"
