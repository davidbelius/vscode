#!/usr/bin/env bash
set -euo pipefail
target=$1
mkdir -p "$target"
base=$(dirname "$(dirname "$(dirname "$target")")")
workspace=${2:-$base/workspace}
if [[ -n ${VSCODE_REMOTE_AUTHORITY:-} && $workspace == /* ]]; then
  workspace="vscode-remote://$VSCODE_REMOTE_AUTHORITY$workspace"
fi
vm=${VSCODE_WINDOWS_VM:-agent@10.73.42.212}
key=${VSCODE_WINDOWS_KEY:-$HOME/.ssh/vscode-test}
win_python=${VSCODE_WINDOWS_PYTHON:-C:/Users/agent/AppData/Local/Programs/Python/Python313/python.exe}
win_scripts=${VSCODE_WINDOWS_SCRIPTS:-C:/Users/agent/Downloads}
ssh_options=(-i "$key" -o IdentitiesOnly=yes -o StrictHostKeyChecking=no)
scp_options=(-i "$key" -o IdentitiesOnly=yes -o StrictHostKeyChecking=no)
export VSCODE_WINDOWS_VM=$vm VSCODE_WINDOWS_KEY=$key
lookup_args=()
if [[ -n ${VSCODE_WINDOWS_USER_DATA:-} ]]; then
  lookup_args+=(--root "$VSCODE_WINDOWS_USER_DATA/User/workspaceStorage")
fi
remote_info=$(python3 "$(dirname "${BASH_SOURCE[0]}")/windows_transport.py" \
  "$win_python" "$win_scripts/find-windows-workspace-state.py" "$workspace" --snapshot --json "${lookup_args[@]}" |
  tr -d '\r')
remote_db=$(jq -er '.database' <<<"$remote_info")
[[ -n $remote_db ]] || { printf 'No Windows workspace state database was found.\n' >&2; exit 1; }
remote_db=${remote_db//\\//}
hash=$(basename "$(dirname "$remote_db")")
mkdir -p "$target/$hash"
scp -q "${scp_options[@]}" "$vm:$remote_db" "$target/$hash/state.vscdb"
descriptor=$(jq -r '.descriptor // empty' <<<"$remote_info")
if [[ -n $descriptor ]]; then
  descriptor=${descriptor//\\//}
  scp -q "${scp_options[@]}" "$vm:$descriptor" "$target/$hash/workspace.json"
fi
# Keep the diagnostic receipt separate: never manufacture a VS Code descriptor.
printf '%s\n' "$remote_info" >"$target/$hash/matrix-workspace-identity.json"
