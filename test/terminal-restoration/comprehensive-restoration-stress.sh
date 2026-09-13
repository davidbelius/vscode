#!/usr/bin/env bash
set -euo pipefail

script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
binary=${VSCODE_BINARY:?Set VSCODE_BINARY to the packaged code-oss executable}
launcher=${VSCODE_LAUNCHER:-$binary}
root=${VSCODE_COMPREHENSIVE_STRESS_BASE:-$HOME/vscode-comprehensive-restoration-stress-$(date +%Y%m%d-%H%M%S)}
native=${VSCODE_NATIVE_STRESS_SCRIPT:-$script_dir/native-tmux-bidirectional-restart.sh}
terminal_sessions=${VSCODE_TS_STRESS_SCRIPT:-$script_dir/terminal-sessions-bidirectional-restart.sh}
packaged_server=${VSCODE_PACKAGED_SERVER_ROOT:-}

# All matrices share ArchSurface's loopback ports, even when the GUI is on
# Windows. A Windows forwarding hook reclaims those ports and can terminate
# a simultaneous local test. Refuse overlap before touching any test state.
if [[ -n ${VSCODE_MATRIX_LOCK_FD:-} ]]; then
  # The common runner acquired the lock before provisioning. Retain that same
  # open-file description rather than attempting a second independent lock.
  inherited_lock=$VSCODE_MATRIX_LOCK_FD
  exec 9<&"$inherited_lock"
  if [[ $inherited_lock != 9 ]]; then exec {inherited_lock}<&-; fi
else
  exec 9>"${XDG_RUNTIME_DIR:-/tmp}/vscode-restoration-matrix-$(id -u).lock"
fi
if ! flock -n 9; then
  printf 'HARNESS FAIL: another restoration matrix owns the shared test ports; run matrices sequentially.\n' >&2
  exit 2
fi

mkdir -p "$root"
results="$root/results.log"
: >"$results"
sha256sum "$0" "$native" "$terminal_sessions" \
  "$script_dir/hidden-tmux-client-regression.sh" "$script_dir/assert-tmux-client-counts.py" \
  "$script_dir/reload-close-during-startup.sh" "$script_dir/x11_keys.py" \
  "$script_dir/reopen-close-during-startup.sh" \
  "$script_dir/restored-panel-to-editor-regression.sh" \
  "$script_dir/restored-terminal-relaunch-regression.sh" \
  "$script_dir/native-restored-terminal-observation.sh" \
  "$script_dir/windows-vm-gui-input.py" "$script_dir/windows-vm-process-observer.py" \
  "$script_dir/windows-vm-process-observer.sh" \
  "$script_dir/desktop-process-observer.py" \
  "$script_dir/gui-palette-input.sh" "$script_dir/install-windows-vm-gui-input-task.ps1" \
  "$script_dir/gui-terminal-profile.sh" "$script_dir/native_tmux_namespace.py" \
  "$script_dir/contributed-profile-focus-regression.sh" \
  "$script_dir/contributed-default-restoration-regression.sh" \
  "$script_dir/pseudoterminal-disposal-regression.sh" \
  "$script_dir/graceful-test-window-close.sh" \
  "$script_dir/layout-matches.sh" \
  "$script_dir/windows_matrix_processes.py" "$script_dir/windows-vm-stop-scoped.sh" \
  "$script_dir/windows-vm-stop.sh" "$script_dir/launch-windows-vm-matrix.py" \
  >"$root/harness-sha256.txt"

selected_count=0
run_case() {
  local name=$1
  shift
  if [[ -n ${VSCODE_MATRIX_CASE_FILTER:-} && ,$VSCODE_MATRIX_CASE_FILTER, != *,$name,* ]]; then
    printf 'SKIP  %s (focused run)\n' "$name" >>"$results"
    return 0
  fi
  selected_count=$((selected_count + 1))
  printf 'START %s\n' "$name" | tee -a "$results"
  # Only the dispatcher owns the lock; surviving PTYs/SSH helpers must not
  # inherit it and block the next matrix after this dispatcher exits.
  if "$@" 9>&- >"$root/$name.log" 2>&1; then
    printf 'PASS  %s\n' "$name" | tee -a "$results"
  else
    status=$?
    printf 'FAIL  %s (status %s)\n' "$name" "$status" | tee -a "$results"
    tail -n 100 "$root/$name.log" | tee -a "$results"
    exit "$status"
  fi
}

common=(VSCODE_BINARY="$binary" VSCODE_LAUNCHER="$launcher")

run_case native-contributed-default-restoration env "${common[@]}" \
  VSCODE_TEST_MODE=contributed-default-restoration \
  VSCODE_NATIVE_HANDOFF_BASE="$root/native-contributed-default-restoration-state" \
  "$native" 19531

run_case native-pseudoterminal-disposal env "${common[@]}" \
  VSCODE_TEST_MODE=pseudoterminal-disposal \
  VSCODE_NATIVE_HANDOFF_BASE="$root/native-pseudoterminal-disposal-state" \
  "$native" 19531

if [[ -n $packaged_server ]]; then
  run_case packaged-server-create-process \
    "$script_dir/packaged-server-regression.sh" \
    "$packaged_server" "${VSCODE_PACKAGED_SERVER_SOURCE_REPO:-${VSCODE_SOURCE_REPO:?Set VSCODE_SOURCE_REPO for the packaged server gate}}"
fi

# A visible terminal count alone misses an invisible extra tmux attachment.
# Run the freestyle-derived regression before the broader evolving layouts.
run_case native-contributed-profile-focus env "${common[@]}" \
  VSCODE_TEST_MODE=contributed-profile-focus \
  VSCODE_NATIVE_HANDOFF_BASE="$root/native-contributed-profile-focus-state" \
  "$native" 19531

run_case native-hidden-tmux-client env "${common[@]}" \
  VSCODE_TEST_MODE=hidden-tmux-client \
  VSCODE_NATIVE_HANDOFF_BASE="$root/native-hidden-tmux-client-state" \
  "$native" 19518

# This models the user's actual VS Code close/reopen workflow. A SIGKILL
# bypasses the workbench persistence lifecycle and is covered separately by
# the intentional crash-oriented cases below.
run_case native-title-process-reattach env "${common[@]}" \
  VSCODE_RESTART_MODE=graceful VSCODE_TEST_MODE=process-reattach \
  VSCODE_NATIVE_HANDOFF_BASE="$root/native-title-process-reattach-state" \
  "$native" 19510

# A restored panel terminal must retain the original non-default command when
# moved into an editor and closed/reopened again. Native GUI reduction of the
# Windows evolving-layout failure; no extension-created terminal is involved.
run_case native-restored-panel-to-editor env "${common[@]}" \
  VSCODE_RESTART_MODE=graceful VSCODE_TEST_MODE=restored-panel-to-editor \
  VSCODE_NATIVE_HANDOFF_BASE="$root/native-restored-panel-to-editor-state" \
  "$native" 19528

run_case native-restored-terminal-relaunch env "${common[@]}" \
  VSCODE_RESTART_MODE=graceful VSCODE_TEST_MODE=restored-terminal-relaunch \
  VSCODE_NATIVE_HANDOFF_BASE="$root/native-restored-terminal-relaunch-state" \
  "$native" 19529

# Keep the originally observed editor variant as well as the smaller panel-only
# reproduction, so a fix cannot pass merely by special-casing the panel.
run_case native-restored-editor-relaunch env "${common[@]}" \
  VSCODE_RESTART_MODE=graceful VSCODE_TEST_MODE=restored-editor-relaunch \
  VSCODE_NATIVE_HANDOFF_BASE="$root/native-restored-editor-relaunch-state" \
  "$native" 19530

# Preserve the failing Windows action sequence as a required regression, not
# just a one-off diagnostic. Include early timings and a settled control on
# each enabled platform; the helper asserts all three names and tmux clients.
for timing in 0 4 settled; do
  delay=$timing
  settled=0
  if [[ $timing == settled ]]; then
    delay=0
    settled=1
  fi
  run_case "native-reopen-close-$timing" env "${common[@]}" \
    VSCODE_TEST_MODE=reload-close-during-startup \
    VSCODE_RAPID_CLOSE_INITIAL_WORKSPACE_FILE=1 \
    VSCODE_RAPID_CLOSE_SCRIPT="$script_dir/reopen-close-during-startup.sh" \
    VSCODE_REOPEN_CLOSE_DELAY_SECONDS="$delay" VSCODE_REOPEN_WAIT_FOR_TERMINALS="$settled" \
    VSCODE_NATIVE_HANDOFF_BASE="$root/native-reopen-close-$timing-state" \
    "$native" 19522
done

run_case native-missing-pty-editor-title env "${common[@]}" \
  VSCODE_RESTART_MODE=graceful VSCODE_TEST_MODE=missing-pty-editor-title \
  VSCODE_NATIVE_HANDOFF_BASE="$root/native-missing-pty-editor-title-state" \
  "$native" 19511

run_case native-buffer-revival-editor-title env "${common[@]}" \
  VSCODE_RESTART_MODE=graceful VSCODE_TEST_MODE=buffer-revival-editor-title \
  VSCODE_NATIVE_HANDOFF_BASE="$root/native-buffer-revival-editor-title-state" \
  "$native" 19511

# Supplementary seeded-state diagnosis. The surrounding native GUI cases
# remain required; this synthetic state is not an exact user-workflow replay.
run_case native-overlap-revival env "${common[@]}" \
  VSCODE_RESTART_MODE=hard VSCODE_TEST_MODE=seeded-overlap-revival \
  VSCODE_NATIVE_HANDOFF_BASE="$root/native-overlap-revival-state" \
  "$native" 19500

run_case native-post-revival-move env "${common[@]}" \
  VSCODE_RESTART_MODE=hard VSCODE_TEST_MODE=post-revival-editor-to-panel \
  VSCODE_NATIVE_HANDOFF_BASE="$root/native-post-revival-move-state" \
  "$native" 19509

run_case native-drag-location-race env "${common[@]}" \
  VSCODE_RESTART_MODE=hard VSCODE_TEST_MODE=drag-location-race \
  VSCODE_NATIVE_HANDOFF_BASE="$root/native-drag-location-race-state" \
  "$native" 19508

run_case native-hard-evolving env "${common[@]}" \
  VSCODE_RESTART_MODE=hard VSCODE_STRESS=1 \
  VSCODE_NATIVE_HANDOFF_BASE="$root/native-hard-evolving-state" \
  "$native" 19501

run_case native-graceful-evolving env "${common[@]}" \
  VSCODE_RESTART_MODE=graceful VSCODE_STRESS=1 \
  VSCODE_NATIVE_HANDOFF_BASE="$root/native-graceful-evolving-state" \
  "$native" 19502

for iteration in 1 2 3; do
  run_case "native-hard-mixed-$iteration" env "${common[@]}" \
    VSCODE_RESTART_MODE=hard VSCODE_TEST_MODE=mixed-id-collision \
    VSCODE_NATIVE_HANDOFF_BASE="$root/native-hard-mixed-$iteration-state" \
    "$native" "$((19502 + iteration))"
done

run_case terminal-sessions-hard-evolving env "${common[@]}" \
  VSCODE_RESTART_MODE=hard VSCODE_TS_TEST_MODE=comprehensive \
  VSCODE_TS_HANDOFF_BASE="$root/terminal-sessions-hard-evolving-state" \
  "$terminal_sessions" 19506

run_case terminal-sessions-graceful-evolving env "${common[@]}" \
  VSCODE_RESTART_MODE=graceful VSCODE_TS_TEST_MODE=comprehensive \
  VSCODE_TS_HANDOFF_BASE="$root/terminal-sessions-graceful-evolving-state" \
  "$terminal_sessions" 19507

run_case terminal-sessions-exact-gui-workflow env "${common[@]}" \
  VSCODE_RESTART_MODE=graceful VSCODE_TS_TEST_MODE=exact-gui-workflow \
  VSCODE_TS_HANDOFF_BASE="$root/terminal-sessions-exact-gui-workflow-state" \
  "$terminal_sessions" 19512

# Keep explicit native '+' dropdown coverage separate from palette creation.
# Two profile-created terminals plus the seed retain exact panel names through
# both Reload Window and a real native GUI close/reopen.
run_case terminal-sessions-profile-panel-restarts env "${common[@]}" \
  VSCODE_RESTART_MODE=graceful VSCODE_TS_TEST_MODE=profile-panel-restarts \
  VSCODE_TS_HANDOFF_BASE="$root/terminal-sessions-profile-panel-restarts-state" \
  "$terminal_sessions" 19526

# This is the user's historically flaky workflow: create a persistent session
# in the terminal panel, rename it through VS Code's visible rename prompt,
# leave it in the panel, restart, and require both the tmux session and exact
# visible terminal title to survive. Cover hard and graceful restart paths.
run_case terminal-sessions-panel-name-hard env "${common[@]}" \
  VSCODE_RESTART_MODE=hard VSCODE_TS_TEST_MODE=panel-renamed-restart \
  VSCODE_TS_PANEL_NAME=panel-name-hard \
  VSCODE_TS_HANDOFF_BASE="$root/terminal-sessions-panel-name-hard-state" \
  "$terminal_sessions" 19516

run_case terminal-sessions-panel-name-graceful env "${common[@]}" \
  VSCODE_RESTART_MODE=graceful VSCODE_TS_TEST_MODE=panel-renamed-restart \
  VSCODE_TS_PANEL_NAME=panel-name-graceful \
  VSCODE_TS_HANDOFF_BASE="$root/terminal-sessions-panel-name-graceful-state" \
  "$terminal_sessions" 19517

# Converting an open folder into a saved workspace changes the workspace ID.
# Exercise this separately without and with Terminal Sessions so a missing
# machine-target terminal layout cannot hide inside the general restart cases.
run_case native-save-workspace-panel-layout env "${common[@]}" \
  VSCODE_RESTART_MODE=graceful VSCODE_TEST_MODE=save-workspace-panel-layout \
  VSCODE_NATIVE_HANDOFF_BASE="$root/native-save-workspace-panel-layout-state" \
  "$native" 19513

# Save Workspace As itself reloads a Remote-SSH window. Wait for that new
# renderer to finish reconnecting, verify the mixed panel/editor topology, and
# then issue a second explicit Reload Window. This covers the general
# workspace-storage migration regression independently of Terminal Sessions.
run_case native-save-workspace-mixed-reload env "${common[@]}" \
  VSCODE_RESTART_MODE=graceful VSCODE_TEST_MODE=save-workspace-mixed-reload \
  VSCODE_NATIVE_HANDOFF_BASE="$root/native-save-workspace-mixed-reload-state" \
  "$native" 19515

# Distinct, fixed profile arguments prove the three original tmux identities
# survive both the workspace-identity change and an actual GUI close/reopen.
run_case native-save-workspace-mixed-close-reopen env "${common[@]}" \
  VSCODE_RESTART_MODE=graceful VSCODE_TEST_MODE=save-workspace-mixed-close-reopen \
  VSCODE_NATIVE_HANDOFF_BASE="$root/native-save-workspace-mixed-close-reopen-state" \
  "$native" 19519

run_case terminal-sessions-save-workspace-panel-layout env "${common[@]}" \
  VSCODE_RESTART_MODE=graceful VSCODE_TS_TEST_MODE=save-workspace-panel-layout \
  VSCODE_TS_HANDOFF_BASE="$root/terminal-sessions-save-workspace-panel-layout-state" \
  "$terminal_sessions" 19514

run_case native-reload-close-during-startup env "${common[@]}" \
  VSCODE_TEST_MODE=reload-close-during-startup \
  VSCODE_NATIVE_HANDOFF_BASE="$root/native-reload-close-during-startup-state" \
  "$native" 19520

run_case native-mixed-reload-close-during-startup env "${common[@]}" \
  VSCODE_TEST_MODE=reload-close-during-startup VSCODE_RAPID_CLOSE_MIXED_WORKSPACE=1 \
  VSCODE_NATIVE_HANDOFF_BASE="$root/native-mixed-reload-close-during-startup-state" \
  "$native" 19521

run_case native-editor-reload-close-initial-workspace env "${common[@]}" \
  VSCODE_TEST_MODE=reload-close-during-startup VSCODE_RAPID_CLOSE_MIXED_WORKSPACE=1 \
  VSCODE_RAPID_CLOSE_INITIAL_WORKSPACE_FILE=1 \
  VSCODE_NATIVE_HANDOFF_BASE="$root/native-editor-reload-close-initial-workspace-state" \
  "$native" 19524

if [[ -n ${VSCODE_MATRIX_CASE_FILTER:-} ]]; then
  IFS=, read -r -a requested_cases <<<"$VSCODE_MATRIX_CASE_FILTER"
  if [[ $selected_count != ${#requested_cases[@]} ]]; then
    printf 'HARNESS FAIL: a requested case name was not found; completed %s of %s\n' "$selected_count" "${#requested_cases[@]}" | tee -a "$results"
    exit 2
  fi
  printf 'PASS: %s focused cases passed (not full-matrix acceptance)\n' "$selected_count" | tee -a "$results"
else
  printf 'PASS: all comprehensive restoration stress cases passed\n' | tee -a "$results"
fi
printf 'artifacts=%s\n' "$root" | tee -a "$results"
