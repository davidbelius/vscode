#!/usr/bin/env bash
set -euo pipefail
script_dir=$HOME/vscode-source-terminal-restore-test
client=${VSCODE_HIDDEN_CLIENT_ROOT:-$HOME/src/vscode-hidden-client-current-work/VSCode-linux-x64}
export VSCODE_BINARY=$client/code-oss VSCODE_LAUNCHER=$client/bin/code-oss
export VSCODE_REMOTE_AUTHORITY=ssh-remote+vscode-patch-agent-self
export VSCODE_REMOTE_SSH_CONFIG=$script_dir/archsurface-self-remote-ssh.config
export VSCODE_REMOTE_SERVER_INSTALL_PATH=${VSCODE_REMOTE_SERVER_INSTALL_PATH:-$HOME/.vscode-server-oss-hidden-current}
export VSCODE_REMOTE_SSH_EXTENSIONS_SOURCE=$HOME/vscode-insiders-remote-probe21/extensions
export VSCODE_NATIVE_HANDOFF_BASE=${VSCODE_NATIVE_HANDOFF_BASE:?Choose a fresh evidence directory}
export VSCODE_TEST_MODE=hidden-tmux-client
exec bash "$script_dir/native-tmux-bidirectional-restart.sh" "${1:-19812}"
