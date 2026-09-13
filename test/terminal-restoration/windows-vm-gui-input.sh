#!/usr/bin/env bash
set -euo pipefail

action=${1:?Pass shortcut or type}
value=${2:?Pass the input value}
title=${3:-Visual Studio Code}
vm=${VSCODE_WINDOWS_VM:-agentuser@10.73.42.138}
key=${VSCODE_WINDOWS_KEY:-$HOME/.ssh/vscode-windows-current}
win_python=${VSCODE_WINDOWS_PYTHON:-C:/Users/agentuser.DESKTOP-V977O7C/AppData/Local/vscode-terminal-restoration-insiders-test/tools/python-3.13.7-embed-amd64/python.exe}
win_scripts=${VSCODE_WINDOWS_SCRIPTS:-C:/Users/agentuser.DESKTOP-V977O7C/Downloads}
transport=$(dirname "${BASH_SOURCE[0]}")/windows_transport.py
export VSCODE_WINDOWS_VM=$vm VSCODE_WINDOWS_KEY=$key

payload=$(jq -cn --arg action "$action" --arg value "$value" --arg title "$title" \
  '{action: $action, value: $value, title: $title}' | base64 -w0)
request_id=$(python3 "$transport" \
  "$win_python" "$win_scripts/windows-vm-gui-input.py" --request-b64 "$payload")
# Windows OpenSSH transports the helper's newline as CRLF. Keep the UUID
# byte-for-byte comparable with the JSON result written by Python.
request_id=${request_id//$'\r'/}
python3 "$transport" \
  schtasks.exe /Run /TN "${VSCODE_WINDOWS_INPUT_TASK:-VSCodeGuiInputV1}" >/dev/null 2>&1

for _ in $(seq 1 100); do
  result=$(python3 "$transport" \
    "$win_python" "$win_scripts/windows-vm-gui-input.py" --read-result 2>/dev/null || true)
  if [[ -n $result ]] && jq -e --arg id "$request_id" '.id == $id' <<<"$result" >/dev/null 2>&1; then
    jq -e '.ok == true' <<<"$result" >/dev/null || {
      printf 'Windows GUI input failed: %s\n' "$result" >&2
      exit 1
    }
    if [[ $action == capture_os || $action == inspect_window ]]; then printf '%s\n' "$result"; fi
    exit 0
  fi
  sleep .05
done
printf 'Windows GUI input task timed out for %s %q\n' "$action" "$value" >&2
exit 1
