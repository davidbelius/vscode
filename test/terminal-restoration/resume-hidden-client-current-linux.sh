#!/usr/bin/env bash
set -euo pipefail
root=$HOME/src/vscode-hidden-client-current-work
cd "$root/src"
export PATH="$HOME/.local/toolchains/node-v24.18.0-linux-x64/bin:$PATH"
export VSCODE_QUALITY=insider
export BUILD_SOURCEVERSION=$(git rev-parse HEAD)
export NODE_OPTIONS=--max-old-space-size=6144
trap 'result=$?; printf "%s\n" "$result" >"$root/logs/resume-build.exit"' EXIT
# Previous server attempt regenerated stale upstream monaco.d.ts, then stopped.
# Retain that generated declaration as a documented build artifact, not a fix.
git diff -- src/vs/monaco.d.ts >"$root/logs/generated-monaco.patch"
node --max-old-space-size=6144 node_modules/gulp/bin/gulp.js vscode-linux-x64-ci >"$root/logs/client-repackage.log" 2>&1
node --max-old-space-size=6144 node_modules/gulp/bin/gulp.js vscode-reh-linux-x64 >"$root/logs/server-rebuild.log" 2>&1
jq -e --arg commit "$BUILD_SOURCEVERSION" '.commit == $commit' "$root/VSCode-linux-x64/resources/app/product.json"
jq -e --arg commit "$BUILD_SOURCEVERSION" '.commit == $commit' "$root/vscode-reh-linux-x64/product.json"
