#!/usr/bin/env bash
set -euo pipefail
script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
observer=${VSCODE_EXTERNAL_PROCESS_OBSERVER:-$script_dir/windows-vm-process-observer.sh}
input=${VSCODE_EXTERNAL_GUI_INPUT:-$script_dir/windows-vm-gui-input.sh}
vm=${VSCODE_WINDOWS_VM:-agentuser@10.73.42.138}
control_dir=${XDG_RUNTIME_DIR:-/tmp}/vscode-windows-vm-tunnels

cleanup_forwards() {
  local status=$? control_path
  shopt -s nullglob
  for control_path in "$control_dir"/port-*.sock; do
    ssh -o ControlPath="$control_path" -O exit "$vm" >/dev/null 2>&1 || true
  done
  return "$status"
}
trap cleanup_forwards EXIT

# This hook is only forced cleanup / deliberate crash injection. Normal
# close/reopen uses Alt+F4 and the separate exact-process observer helper.
# Never replace this with Browser.close or broad image-name termination.
token=$("$observer" capture --allow-missing)
if [[ $token != none ]]; then
  "$input" crash "$token"
  "$observer" wait "$token"
  remaining=$("$observer" capture --allow-missing)
  [[ $remaining == none ]] || { echo 'Scoped desktop is still running after force-stop' >&2; exit 2; }
fi
printf 'PASS: scoped Windows hard-stop complete\n'
