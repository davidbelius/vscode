#!/usr/bin/env bash
set -euo pipefail
vm=${VSCODE_WINDOWS_VM:-agentuser@10.73.42.138}
key=${VSCODE_WINDOWS_KEY:-$HOME/.ssh/vscode-windows-current}
win_python=${VSCODE_WINDOWS_PYTHON:-C:/Users/agentuser.DESKTOP-V977O7C/AppData/Local/vscode-terminal-restoration-insiders-test/tools/python-3.13.7-embed-amd64/python.exe}
win_scripts=${VSCODE_WINDOWS_SCRIPTS:-C:/Users/agentuser.DESKTOP-V977O7C/Downloads}
export VSCODE_WINDOWS_VM=$vm VSCODE_WINDOWS_KEY=$key
python3 "$(dirname "${BASH_SOURCE[0]}")/windows_transport.py" \
  "$win_python" "$win_scripts/windows-vm-process-observer.py" "$@" | tr -d '\r'
