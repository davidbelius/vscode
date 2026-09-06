#!/usr/bin/env bash
# Vibe-coded GUI regression for an apparent VS Code Save Workspace As / early-close bug.
set -euo pipefail
script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
: "${VSCODE_WINDOWS_APP:?Choose the exact Windows client executable}"
: "${VSCODE_REMOTE_SERVER_INSTALL_PATH:?Choose its matching remote server root}"
: "${VSCODE_REMOTE_SERVER_COMMIT:?Set the matching server commit}"
: "${VSCODE_NATIVE_HANDOFF_BASE:?Choose a new isolated evidence directory}"
[[ ! -e $VSCODE_NATIVE_HANDOFF_BASE ]] || { echo 'Refusing to overwrite an existing evidence directory' >&2; exit 2; }
exec 9>"${XDG_RUNTIME_DIR:-/tmp}/vscode-restoration-matrix-$(id -u).lock"
flock -n 9 || { echo 'Another GUI matrix is running; refusing overlap' >&2; exit 2; }
export VSCODE_HARNESS_DIR="$script_dir"
export VSCODE_RESTART_MODE=graceful
export VSCODE_WINDOWS_FOCUSED_NATIVE_MODE=save-workspace-panel-layout
export VSCODE_WINDOWS_FOCUSED_PORT=${1:-19513}
bash "$script_dir/run-insiders-windows-remote-shutdown-race-stress.sh" 9>&-
