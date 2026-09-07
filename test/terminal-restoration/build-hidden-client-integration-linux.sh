#!/usr/bin/env bash
set -euo pipefail
ulimit -c 0
root=$HOME/src/vscode-hidden-client-integration-work
baseline=$HOME/src/vscode-hidden-client-current-work/src
repo=$root/src
mkdir -p "$root/logs"
trap 'result=$?; printf "%s\n" "$result" >"$root/logs/build.exit"' EXIT
# This comparison stays on the identical upstream/dependency release line.
# Refuse dependency reuse if any dependency manifest differs.
git -C "$repo" diff --exit-code 1512d0c4bf14ee644cf3e8617930beae20999e00 HEAD -- \
  package.json package-lock.json .npmrc .nvmrc '**/package.json' '**/package-lock.json'
if [[ ${VSCODE_REUSE_STAGED_DEPS:-0} != 1 ]]; then
cd "$baseline"
while IFS= read -r -d '' dependency; do
  cp -a --reflink=auto --parents "$dependency" "$repo/"
done < <(find . -type d -name node_modules -prune -print0)
mkdir -p "$repo/.build"
cp -a --reflink=auto .build/extensions "$repo/.build/"
fi
cd "$repo"
export PATH="$HOME/.local/toolchains/node-v24.18.0-linux-x64/bin:$PATH"
export BUILD_SOURCEVERSION=$(git rev-parse HEAD)
export VSCODE_QUALITY=insider VSCODE_PUBLISH_COUNTER=1 NODE_OPTIONS=--max-old-space-size=6144
node --max-old-space-size=6144 node_modules/gulp/bin/gulp.js copy-codicons >"$root/logs/codicons.log" 2>&1
node build/next/index.ts bundle --nls --target desktop --out out-vscode >"$root/logs/client-bundle.log" 2>&1
node --max-old-space-size=6144 node_modules/gulp/bin/gulp.js vscode-linux-x64-ci >"$root/logs/client-package.log" 2>&1
node build/next/index.ts bundle --minify --mangle-privates --nls --target server --out out-vscode-reh-min >"$root/logs/server-bundle.log" 2>&1
node --max-old-space-size=6144 node_modules/gulp/bin/gulp.js vscode-reh-linux-x64-min-ci >"$root/logs/server-package.log" 2>&1
jq -e --arg commit "$BUILD_SOURCEVERSION" '.commit == $commit' "$root/VSCode-linux-x64/resources/app/product.json"
jq -e --arg commit "$BUILD_SOURCEVERSION" '.commit == $commit' "$root/vscode-reh-linux-x64/product.json"
