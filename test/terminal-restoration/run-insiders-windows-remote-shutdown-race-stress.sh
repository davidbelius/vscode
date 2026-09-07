#!/usr/bin/env bash
set -euo pipefail

# Comprehensive visible-GUI matrix for the current Insiders integration on
# Windows 11 -> Remote SSH -> ArchSurface. Run this on ArchSurface.

script_dir=${VSCODE_HARNESS_DIR:-$HOME/vscode-source-terminal-restore-test}
root=${VSCODE_COMPREHENSIVE_STRESS_BASE:-$HOME/vscode-shutdown-race-insiders-windows-remote-stress}

export VSCODE_WINDOWS_VM=${VSCODE_WINDOWS_VM:-agentuser@10.73.42.138}
export VSCODE_WINDOWS_KEY=${VSCODE_WINDOWS_KEY:-$HOME/.ssh/vscode-windows-current}
export VSCODE_WINDOWS_PYTHON=${VSCODE_WINDOWS_PYTHON:-C:/Users/agentuser.DESKTOP-V977O7C/AppData/Local/vscode-terminal-restoration-insiders-test/tools/python-3.13.7-embed-amd64/python.exe}
export VSCODE_WINDOWS_SCRIPTS=${VSCODE_WINDOWS_SCRIPTS:-C:/Users/agentuser.DESKTOP-V977O7C/Downloads}
export VSCODE_WINDOWS_USER_DATA=${VSCODE_WINDOWS_USER_DATA:-C:/Users/agentuser.DESKTOP-V977O7C/AppData/Local/vscode-terminal-restoration-insiders-test/profile/user-data}
# The VM-side launcher discovers `Code - OSS.exe`; avoid transporting that
# space-containing path through SSH's command-string boundary.
export VSCODE_WINDOWS_USE_SCHEDULED_TASK=1
# The comprehensive dispatcher requires these variables even though every
# actual launch/stop operation is delegated to the Windows GUI hooks below.
export VSCODE_BINARY=${VSCODE_BINARY:-/bin/false}
export VSCODE_LAUNCHER=${VSCODE_LAUNCHER:-/bin/false}
export VSCODE_EXTERNAL_LAUNCH="$script_dir/windows-vm-launch.sh"
export VSCODE_EXTERNAL_KILL="$script_dir/windows-vm-stop.sh"
export VSCODE_EXTERNAL_PULL_STATE="$script_dir/windows-vm-pull-state.sh"
export VSCODE_EXTERNAL_PUSH_STATE="$script_dir/windows-vm-push-state.sh"
export VSCODE_EXTERNAL_PUSH_SETTINGS="$script_dir/windows-vm-push-settings.sh"
export VSCODE_EXTERNAL_GUI_INPUT="$script_dir/windows-vm-gui-input.sh"
export VSCODE_EXTERNAL_PROCESS_OBSERVER="$script_dir/windows-vm-process-observer.sh"
export VSCODE_REMOTE_AUTHORITY=ssh-remote+archsurface-test
export VSCODE_REMOTE_SERVER_INSTALL_PATH=${VSCODE_REMOTE_SERVER_INSTALL_PATH:-$HOME/.vscode-server-oss-insiders-revival-identity}
export VSCODE_REMOTE_SERVER_DATA_DIR=${VSCODE_REMOTE_SERVER_DATA_DIR:-$VSCODE_REMOTE_SERVER_INSTALL_PATH/.vscode-server-oss}
export VSCODE_REMOTE_SSH_EXTENSIONS_SOURCE=${VSCODE_REMOTE_SSH_EXTENSIONS_SOURCE:-$HOME/vscode-insiders-remote-probe21/extensions}
export VSCODE_TEST_EXTENSION_VSIX=${VSCODE_TEST_EXTENSION_VSIX:-$HOME/vscode-stable-terminal-fix-test/packages/terminal-sessions-native-first-0.22.1.vsix}
export VSCODE_COMPREHENSIVE_STRESS_BASE="$root"

if [[ -n ${VSCODE_WINDOWS_FOCUSED_NATIVE_MODE:-} ]]; then
  export VSCODE_TEST_MODE="$VSCODE_WINDOWS_FOCUSED_NATIVE_MODE"
  : "${VSCODE_NATIVE_HANDOFF_BASE:?Choose a fresh focused-native evidence root}"
  exec "${VSCODE_NATIVE_STRESS_SCRIPT:-$script_dir/native-tmux-bidirectional-restart.sh}" "${VSCODE_WINDOWS_FOCUSED_PORT:-19522}"
fi

exec "$script_dir/comprehensive-restoration-stress.sh"
