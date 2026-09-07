#!/usr/bin/env bash
set -euo pipefail
port=$1
remote_folder=$3
vm=${VSCODE_WINDOWS_VM:-agent@10.73.42.212}
key=${VSCODE_WINDOWS_KEY:-$HOME/.ssh/vscode-test}
win_python=${VSCODE_WINDOWS_PYTHON:-C:/Users/agent/AppData/Local/Programs/Python/Python313/python.exe}
win_scripts=${VSCODE_WINDOWS_SCRIPTS:-C:/Users/agent/Downloads}
control_dir=${XDG_RUNTIME_DIR:-/tmp}/vscode-windows-vm-tunnels
control_path=$control_dir/port-$port.sock
mkdir -p "$control_dir"

# A stop/relaunch can overlap the forwarding master's final teardown. Always
# replace this dedicated port/socket pair instead of treating a momentarily
# occupied port as proof that a usable tunnel exists.
if [[ -S $control_path ]]; then
  ssh -o ControlPath="$control_path" -O exit "$vm" >/dev/null 2>&1 || true
fi
fuser -k "${port}/tcp" >/dev/null 2>&1 || true
rm -f -- "$control_path"
ssh -i "$key" -o StrictHostKeyChecking=no -o ControlMaster=yes \
  -o ControlPersist=no -o ControlPath="$control_path" \
  -fNT -L "$port:127.0.0.1:$port" "$vm"
launch_args=(--debug-port "$port" --remote-folder "$remote_folder" --native-profile)
if [[ -n ${VSCODE_WINDOWS_APP:-} ]]; then
  # ssh joins argv into a remote command line; preserve spaces for cmd.exe.
  launch_args+=(--app "\"$VSCODE_WINDOWS_APP\"")
fi
if [[ ${VSCODE_WINDOWS_USE_SCHEDULED_TASK:-0} != 1 ]]; then
  launch_args+=(--prepare-only)
fi
ssh -i "$key" -o IdentitiesOnly=yes -o StrictHostKeyChecking=no "$vm" \
  "$win_python" "$win_scripts/launch-windows-vm-matrix.py" "${launch_args[@]}"
if [[ ${VSCODE_WINDOWS_USE_SCHEDULED_TASK:-0} != 1 ]]; then
  setsid -f ssh -i "$key" -o IdentitiesOnly=yes -o StrictHostKeyChecking=no "$vm" \
    "$win_python" "$win_scripts/run-windows-vm-code.py" --wait \
    >"$control_dir/client-$port.log" 2>&1
fi
