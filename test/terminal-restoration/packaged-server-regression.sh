#!/usr/bin/env bash
set -euo pipefail

server_root=${1:?usage: packaged-server-regression.sh SERVER_ROOT VSCODE_SOURCE_REPO}
source_repo=${2:?usage: packaged-server-regression.sh SERVER_ROOT VSCODE_SOURCE_REPO}
node=${VSCODE_SERVER_NODE:-$server_root/node}

test -x "$node"
test -f "$server_root/out/bootstrap-fork.js"
test -f "$server_root/out/vs/platform/terminal/node/ptyHostMain.js"
test -f "$source_repo/out/vs/base/parts/ipc/node/ipc.cp.js"

script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
printf 'Testing packaged pty host: %s\n' "$server_root"
printf 'Calling ptyHost.createProcess and validating its recovery payload (30s outer timeout)\n'
timeout 30s "$node" "$script_dir/packaged-ptyhost-create-process.mjs" "$server_root" "$source_repo/out"
timeout 30s "$node" "$script_dir/packaged-ptyhost-create-process.mjs" "$server_root" "$source_repo/out" --require-profile
