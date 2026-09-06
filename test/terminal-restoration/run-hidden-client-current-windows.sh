#!/usr/bin/env bash
set -euo pipefail
export VSCODE_WINDOWS_APP='C:/Users/agentuser.DESKTOP-V977O7C/AppData/Local/vscode-hidden-client-current/VSCode-win32-x64/Code - OSS.exe'
export VSCODE_REMOTE_SERVER_INSTALL_PATH=$HOME/.vscode-server-oss-hidden-current
exec bash "$HOME/vscode-source-terminal-restore-test/run-hidden-client-windows.sh" "${1:-19813}"
