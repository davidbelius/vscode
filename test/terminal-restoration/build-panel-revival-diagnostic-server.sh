#!/usr/bin/env bash
set -euo pipefail
ulimit -c 0
root=$HOME/src/vscode-hidden-client-integration-work
repo=$root/src
commit=3c8330bd096a23b853e26b151d5b4645582ff444
backup=$root/vscode-reh-linux-x64-pending-editor-control-5c600f8a6f
logs=$HOME/vscode-panel-revival-diagnostic-server-build
[[ $(git -C "$repo" rev-parse HEAD) == "$commit" ]]
[[ -z $(git -C "$repo" status --porcelain) ]]
git -C "$repo" diff --exit-code 1512d0c4bf14ee644cf3e8617930beae20999e00 HEAD -- \
  package.json package-lock.json .npmrc .nvmrc build extensions
[[ ! -e $backup && ! -e $logs ]] || { echo 'Existing diagnostic build artifacts; inspect before resuming' >&2; exit 2; }
jq -e '.commit == "5c600f8a6f101337444d519286c0e064b7c68422"' "$root/vscode-reh-linux-x64/product.json"
mkdir -p "$logs"
mv "$root/vscode-reh-linux-x64" "$backup"
cd "$repo"
export PATH="$HOME/.local/toolchains/node-v24.18.0-linux-x64/bin:$PATH"
export BUILD_SOURCEVERSION="$commit" VSCODE_QUALITY=insider VSCODE_PUBLISH_COUNTER=1
export NODE_OPTIONS=--max-old-space-size=6144
trap 'result=$?; printf "%s\n" "$result" >"$logs/exit-code"' EXIT
cat /sys/fs/cgroup/user.slice/user-$(id -u).slice/memory.current
node build/next/index.ts bundle --minify --mangle-privates --nls --target server --out out-vscode-reh-min >"$logs/bundle.log" 2>&1
node node_modules/gulp/bin/gulp.js vscode-reh-linux-x64-min-ci >"$logs/package.log" 2>&1
jq -e --arg commit "$commit" '.commit == $commit' "$root/vscode-reh-linux-x64/product.json"
[[ ! -e $HOME/.vscode-server-oss-panel-revival-diagnosis ]] || { echo 'Diagnostic server root exists; inspect before installation' >&2; exit 2; }
bash "$HOME/vscode-source-terminal-restore-test/install-insiders-matrix-server.sh" \
  "$root/vscode-reh-linux-x64" "$commit" "$HOME/.vscode-server-oss-panel-revival-diagnosis"
