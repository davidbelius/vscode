#!/usr/bin/env bash
set -euo pipefail
script_dir=${VSCODE_HARNESS_DIR:-$HOME/vscode-source-terminal-restore-test}
export VSCODE_WINDOWS_VM=agentuser@10.73.42.138
export VSCODE_WINDOWS_KEY=$HOME/.ssh/vscode-windows-current
export VSCODE_WINDOWS_PYTHON=C:/Users/agentuser.DESKTOP-V977O7C/AppData/Local/vscode-terminal-restoration-insiders-test/tools/python-3.13.7-embed-amd64/python.exe
export VSCODE_WINDOWS_SCRIPTS=C:/Users/agentuser.DESKTOP-V977O7C/Downloads
export VSCODE_WINDOWS_USE_SCHEDULED_TASK=1
export VSCODE_BINARY=/bin/false VSCODE_LAUNCHER=/bin/false
export VSCODE_EXTERNAL_LAUNCH=$script_dir/windows-vm-native-launch.sh
export VSCODE_EXTERNAL_KILL=$script_dir/windows-vm-stop.sh
export VSCODE_EXTERNAL_PULL_STATE=$script_dir/windows-vm-pull-state.sh
export VSCODE_EXTERNAL_PUSH_STATE=$script_dir/windows-vm-push-state.sh
export VSCODE_EXTERNAL_PUSH_SETTINGS=$script_dir/windows-vm-push-settings.sh
export VSCODE_EXTERNAL_GUI_INPUT=$script_dir/windows-vm-gui-input.sh
export VSCODE_REMOTE_AUTHORITY=ssh-remote+archsurface-test
# This default is the observed Stable integration, NOT an unmodified Insiders
# gate. Override with a verified matching client/server pair for that gate.
export VSCODE_REMOTE_SERVER_INSTALL_PATH=${VSCODE_REMOTE_SERVER_INSTALL_PATH:-$HOME/.vscode-server-oss-stable-matrix}
export VSCODE_NATIVE_HANDOFF_BASE=${VSCODE_NATIVE_HANDOFF_BASE:?Choose a fresh evidence directory}
export VSCODE_TEST_MODE=hidden-tmux-client
exec bash "$script_dir/native-tmux-bidirectional-restart.sh" "${1:-19813}"
