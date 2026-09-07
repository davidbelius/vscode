#!/usr/bin/env bash
set -euo pipefail
db=$1
hash=$(basename "$(dirname "$db")")
vm=${VSCODE_WINDOWS_VM:-agent@10.73.42.212}
key=${VSCODE_WINDOWS_KEY:-$HOME/.ssh/vscode-test}
win_user_data=${VSCODE_WINDOWS_USER_DATA:-C:/Users/agent/AppData/Local/vscode-terminal-restoration-insiders-test/profile/user-data}
scp_options=(-i "$key" -o IdentitiesOnly=yes -o StrictHostKeyChecking=no)
scp -q "${scp_options[@]}" "$db" \
  "${vm}:$win_user_data/User/workspaceStorage/$hash/state.vscdb"
