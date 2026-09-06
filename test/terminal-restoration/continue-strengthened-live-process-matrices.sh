#!/usr/bin/env bash
set -euo pipefail
# Preserve the in-flight r2 run, then install the stronger TS oracle and run
# complete fresh matrices. Run only once on ArchSurface.
previous_pid=${1:?Pass the current r2 matrix PID}
[[ $previous_pid =~ ^[0-9]+$ ]] || exit 2
harness="$HOME/vscode-source-terminal-restore-test"
previous_root="$HOME/vscode-matrix-insiders-local-live-process-20260906-r2"
while kill -0 "$previous_pid" 2>/dev/null; do
  args=$(ps -p "$previous_pid" -o args= || true)
  [[ $args == *comprehensive-restoration-stress.sh* ]] || break
  printf '%s r2 still running: ' "$(date -Is)"
  tail -n 1 "$previous_root/results.log"
  sleep 30
done
grep -Fxq 'PASS: all comprehensive restoration stress cases passed' "$previous_root/results.log" || {
  echo 'r2 failed or incomplete; preserve evidence and investigate.'; exit 1;
}
sha256sum --check "$previous_root/harness-sha256.txt"
cp "$harness/terminal-sessions-bidirectional-restart.next.sh" "$harness/terminal-sessions-bidirectional-restart.sh"
chmod +x "$harness/terminal-sessions-bidirectional-restart.sh"
bash -n "$harness/terminal-sessions-bidirectional-restart.sh"
python3 "$harness/test-tmux-client-counts.py"
build_root="$HOME/src/vscode-hidden-client-integration-work"
export PATH="$HOME/.local/toolchains/node-v24.18.0-linux-x64/bin:$PATH"
export DISPLAY=:2 XAUTHORITY="$HOME/.Xauthority"
export VSCODE_BINARY="$build_root/VSCode-linux-x64/code-oss"
export VSCODE_LAUNCHER="$build_root/VSCode-linux-x64/bin/code-oss"
export VSCODE_SOURCE_REPO="$build_root/src"
export VSCODE_PACKAGED_SERVER_ROOT="$build_root/vscode-reh-linux-x64"
export VSCODE_TEST_EXTENSION_VSIX="$HOME/vscode-stable-terminal-fix-test/packages/terminal-sessions-native-first-0.22.1.vsix"
export VSCODE_COMPREHENSIVE_STRESS_BASE="$HOME/vscode-matrix-insiders-local-live-process-20260906-r3"
[[ ! -e $VSCODE_COMPREHENSIVE_STRESS_BASE ]] || { echo 'r3 root exists; refusing overwrite.'; exit 2; }
bash "$harness/comprehensive-restoration-stress.sh"
export VSCODE_LOCAL_MATRIX_ROOT="$VSCODE_COMPREHENSIVE_STRESS_BASE"
exec bash "$harness/run-live-process-current-remote-matrices.sh" "$previous_pid"
