#!/usr/bin/env bash
set -euo pipefail

# Run on ArchSurface after the strengthened local matrix. A failed or partial
# local run never unlocks remote acceptance. This does not build/backport or
# replace the user's installation.
local_pid=${1:?Usage: $0 LOCAL_MATRIX_PID}
[[ $local_pid =~ ^[0-9]+$ ]] || exit 2
commit=2e6e8d3254163d76dc06ec1b2e00c3c2143cc6b2
local_root=${VSCODE_LOCAL_MATRIX_ROOT:-$HOME/vscode-matrix-insiders-local-live-process-20260906-r3}
build_root="$HOME/src/vscode-hidden-client-integration-work"
harness="$HOME/vscode-source-terminal-restore-test"
remote_root="$HOME/.vscode-server-oss-live-process-current"

exec 9>"$HOME/.cache/vscode-live-process-remote-matrices.lock"
flock -n 9 || { echo 'Another remote-matrix coordinator is running.'; exit 2; }
while kill -0 "$local_pid" 2>/dev/null; do
  args=$(ps -p "$local_pid" -o args= || true)
  [[ $args == *comprehensive-restoration-stress.sh* ]] || break
  printf '%s Waiting for local matrix PID %s; latest result: ' "$(date -Is)" "$local_pid"
  tail -n 1 "$local_root/results.log"
  sleep 30
done
grep -Fxq 'PASS: all comprehensive restoration stress cases passed' "$local_root/results.log" || {
  echo 'Local matrix did not pass; leaving all evidence in place.'; exit 1;
}
(cd / && sha256sum --check "$local_root/harness-sha256.txt")
[[ $(git -C "$build_root/src" rev-parse HEAD) == "$commit" ]] || exit 2
[[ $(jq -r .commit "$build_root/VSCode-linux-x64/resources/app/product.json") == "$commit" ]] || exit 2
[[ $(jq -r .commit "$build_root/vscode-reh-linux-x64/product.json") == "$commit" ]] || exit 2
cmp "$build_root/vscode-reh-linux-x64/out/vs/platform/terminal/node/ptyHostMain.js" \
  "$remote_root/.vscode-server-oss/bin/$commit/out/vs/platform/terminal/node/ptyHostMain.js"

export PATH="$HOME/.local/toolchains/node-v24.18.0-linux-x64/bin:$PATH"
export DISPLAY=:2 XAUTHORITY="$HOME/.Xauthority"
export VSCODE_BINARY="$build_root/VSCode-linux-x64/code-oss"
export VSCODE_LAUNCHER="$build_root/VSCode-linux-x64/bin/code-oss"
export VSCODE_SOURCE_REPO="$build_root/src"
export VSCODE_PACKAGED_SERVER_ROOT="$build_root/vscode-reh-linux-x64"
export VSCODE_REMOTE_AUTHORITY=ssh-remote+vscode-patch-agent-self
export VSCODE_REMOTE_SSH_CONFIG="$harness/archsurface-self-remote-ssh.config"
export VSCODE_REMOTE_SERVER_INSTALL_PATH="$remote_root"
export VSCODE_REMOTE_SERVER_DATA_DIR="$remote_root/.vscode-server-oss"
export VSCODE_REMOTE_SERVER_COMMIT="$commit"
export VSCODE_REMOTE_SSH_EXTENSIONS_SOURCE="$HOME/vscode-insiders-remote-probe21/extensions"
export VSCODE_TEST_EXTENSION_VSIX="$HOME/vscode-stable-terminal-fix-test/packages/terminal-sessions-native-first-0.22.1.vsix"
export VSCODE_COMPREHENSIVE_STRESS_BASE="$HOME/vscode-matrix-insiders-linux-remote-live-process-20260906-r1"
[[ ! -e $VSCODE_COMPREHENSIVE_STRESS_BASE ]] || { echo 'Linux evidence root already exists.'; exit 2; }
bash "$harness/comprehensive-restoration-stress.sh"

# The Windows wrapper supplies native GUI input and isolated VM profile hooks.
unset VSCODE_REMOTE_SSH_CONFIG
export VSCODE_WINDOWS_APP='C:/Users/agentuser.DESKTOP-V977O7C/AppData/Local/vscode-hidden-client-current/VSCode-win32-x64/Code - OSS.exe'
export VSCODE_COMPREHENSIVE_STRESS_BASE="$HOME/vscode-matrix-insiders-windows-remote-live-process-20260906-r1"
[[ ! -e $VSCODE_COMPREHENSIVE_STRESS_BASE ]] || { echo 'Windows evidence root already exists.'; exit 2; }
bash "$harness/run-insiders-windows-remote-shutdown-race-stress.sh"
printf '%s Both remote matrices passed; Stable workflow remains required.\n' "$(date -Is)"
