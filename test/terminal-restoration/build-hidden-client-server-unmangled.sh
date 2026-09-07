#!/usr/bin/env bash
set -euo pipefail
root=$HOME/src/vscode-hidden-client-current-work
cd "$root/src"
export PATH="$HOME/.local/toolchains/node-v24.18.0-linux-x64/bin:$PATH"
export BUILD_SOURCEVERSION=$(git rev-parse HEAD)
export VSCODE_QUALITY=insider NODE_OPTIONS=--max-old-space-size=6144
trap 'result=$?; printf "%s\n" "$result" >"$root/logs/server-unmangled.exit"' EXIT
# Upstream offers this local/PR build path. It avoids the unrelated protected
# property mangler assertion without changing application source visibility.
node --max-old-space-size=6144 node_modules/gulp/bin/gulp.js compile-build-without-mangling >"$root/logs/server-unmangled-compile.log" 2>&1
node --max-old-space-size=6144 node_modules/gulp/bin/gulp.js minify-vscode-reh >"$root/logs/server-unmangled-bundle.log" 2>&1
node --max-old-space-size=6144 node_modules/gulp/bin/gulp.js vscode-reh-linux-x64-min-ci >"$root/logs/server-unmangled-package.log" 2>&1
jq -e --arg commit "$BUILD_SOURCEVERSION" '.commit == $commit' "$root/vscode-reh-linux-x64/product.json"
