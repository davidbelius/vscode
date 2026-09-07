#!/usr/bin/env bash
set -euo pipefail
build_root=${1:?Build root required}
install_root=${2:?Isolated server root required}
evidence_root=${3:?Fresh evidence root required}
script_dir=$HOME/vscode-source-terminal-restore-test
client=$build_root/VSCode-linux-x64
server=$build_root/vscode-reh-linux-x64
source_commit=$(git -C "$build_root/src" rev-parse HEAD)
jq -e --arg commit "$source_commit" '.commit == $commit' "$client/resources/app/product.json"
jq -e --arg commit "$source_commit" '.commit == $commit' "$server/product.json"
export PATH="$HOME/.local/toolchains/node-v24.18.0-linux-x64/bin:$PATH"
bash "$script_dir/install-insiders-matrix-server.sh" "$server" "$source_commit" "$install_root" \
  "$HOME/src/VSCode-linux-x64/resources/app/product.json" "$HOME/src/VSCode-linux-x64/resources/app/node_modules/vsda"
if [[ ! -e "$build_root/logs/client-product-before-remote-$source_commit.json" ]]; then
  cp "$client/resources/app/product.json" "$build_root/logs/client-product-before-remote-$source_commit.json"
fi
cp "$install_root/.vscode-server-oss/bin/$source_commit/product.json" "$client/resources/app/product.json"
cp -a "$HOME/src/VSCode-linux-x64/resources/app/node_modules/vsda" "$client/resources/app/node_modules/"
export VSCODE_HIDDEN_CLIENT_ROOT=$client
export VSCODE_REMOTE_SERVER_INSTALL_PATH=$install_root
export VSCODE_NATIVE_HANDOFF_BASE=$evidence_root
exec bash "$script_dir/run-hidden-client-current-linux-remote.sh" 19812
