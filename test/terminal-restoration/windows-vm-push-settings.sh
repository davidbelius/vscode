#!/usr/bin/env bash
set -euo pipefail

settings=$1
vm=${VSCODE_WINDOWS_VM:-agent@10.73.42.212}
key=${VSCODE_WINDOWS_KEY:-$HOME/.ssh/vscode-test}
win_root=${VSCODE_WINDOWS_SCRIPTS:-C:/Users/agent/Downloads}

scp -q -i "$key" -o IdentitiesOnly=yes -o StrictHostKeyChecking=no \
  "$settings" "${vm}:$win_root/matrix-test-settings.json"
