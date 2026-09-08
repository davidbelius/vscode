#!/usr/bin/env bash
set -euo pipefail
port=$1
remote_folder=$3
vm=${VSCODE_WINDOWS_VM:-agent@10.73.42.212}
key=${VSCODE_WINDOWS_KEY:-$HOME/.ssh/vscode-test}
win_python=${VSCODE_WINDOWS_PYTHON:-C:/Users/agent/AppData/Local/Programs/Python/Python313/python.exe}
win_scripts=${VSCODE_WINDOWS_SCRIPTS:-C:/Users/agent/Downloads}
transport=$(dirname "${BASH_SOURCE[0]}")/windows_transport.py
export VSCODE_WINDOWS_VM=$vm VSCODE_WINDOWS_KEY=$key
control_dir=${XDG_RUNTIME_DIR:-/tmp}/vscode-windows-vm-tunnels
control_path=$control_dir/port-$port.sock
mkdir -p "$control_dir"

if [[ -S $control_path ]]; then
  ssh -o ControlPath="$control_path" -O exit "$vm" >/dev/null 2>&1 || true
fi
fuser -k "${port}/tcp" >/dev/null 2>&1 || true
rm -f -- "$control_path"
ssh -i "$key" -o StrictHostKeyChecking=no -o ControlMaster=yes \
  -o ControlPersist=no -o ControlPath="$control_path" \
  -fNT -L "$port:127.0.0.1:$port" "$vm"
launch_args=(--debug-port "$port" --remote-folder "$remote_folder")
if [[ -n ${VSCODE_WINDOWS_USER_DATA:-} ]]; then
  launch_args+=(--user-data "$VSCODE_WINDOWS_USER_DATA")
fi
if [[ -n ${VSCODE_WINDOWS_LAUNCH_TASK:-} ]]; then
  launch_args+=(--launch-task "$VSCODE_WINDOWS_LAUNCH_TASK")
fi
if [[ -n ${VSCODE_NATIVE_HANDOFF_BASE:-} ]]; then
  launch_args+=(--disable-terminal-sessions)
fi
if [[ -n ${VSCODE_WINDOWS_APP:-} ]]; then
  launch_args+=(--app "$VSCODE_WINDOWS_APP")
fi
if [[ ${VSCODE_WINDOWS_USE_SCHEDULED_TASK:-0} != 1 ]]; then
  launch_args+=(--prepare-only)
fi
python3 "$transport" \
  "$win_python" "$win_scripts/launch-windows-vm-matrix.py" "${launch_args[@]}"
if [[ ${VSCODE_WINDOWS_USE_SCHEDULED_TASK:-0} != 1 ]]; then
  setsid -f python3 "$transport" \
    "$win_python" "$win_scripts/run-windows-vm-code.py" --wait \
    >"$control_dir/client-$port.log" 2>&1
fi
