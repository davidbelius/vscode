#!/usr/bin/env bash
set -euo pipefail
root=$HOME/src/vscode-hidden-client-current-work
cd "$root/src"
ulimit -c 0
export PATH="$HOME/.local/toolchains/node-v24.18.0-linux-x64/bin:$PATH"
export BUILD_SOURCEVERSION=$(git rev-parse HEAD)
export VSCODE_QUALITY=insider NODE_OPTIONS=--max-old-space-size=6144
trap 'result=$?; printf "%s\n" "$result" >"$root/logs/server-esbuild.exit"' EXIT
# Same server lane/flags as the upstream core-ci esbuild task, run alone to
# respect the account's memory cap. Extensions were built with the client.
node build/next/index.ts bundle --minify --mangle-privates --nls --target server --out out-vscode-reh-min >"$root/logs/server-esbuild-bundle.log" 2>&1
node --max-old-space-size=6144 node_modules/gulp/bin/gulp.js vscode-reh-linux-x64-min-ci >"$root/logs/server-esbuild-package.log" 2>&1
jq -e --arg commit "$BUILD_SOURCEVERSION" '.commit == $commit' "$root/vscode-reh-linux-x64/product.json"
