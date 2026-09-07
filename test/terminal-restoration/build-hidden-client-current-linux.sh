#!/usr/bin/env bash
set -euo pipefail
root=$HOME/src/vscode-hidden-client-current-work
repo=$root/src
mkdir -p "$root/logs"
exec > >(tee -a "$root/logs/build.log") 2>&1
trap 'result=$?; printf "%s\n" "$result" >"$root/logs/build.exit"' EXIT
cd "$repo"
git rev-parse HEAD
git status --short
export PATH="$HOME/.local/toolchains/node-v24.18.0-linux-x64/bin:$PATH"
export VSCODE_QUALITY=insider
export BUILD_SOURCEVERSION=$(git rev-parse HEAD)
export NODE_OPTIONS=--max-old-space-size=6144
printf 'Memory cgroup at start:\n'
cat /proc/self/cgroup
cat /sys/fs/cgroup/user.slice/user-$(id -u).slice/memory.max 2>/dev/null || true
free -m
npm ci >"$root/logs/npm-ci.log" 2>&1
npm run gulp vscode-linux-x64 >"$root/logs/client-build.log" 2>&1
npm run gulp vscode-reh-linux-x64 >"$root/logs/server-build.log" 2>&1
printf 'Packaged identities:\n'
jq '{commit,quality}' "$root/VSCode-linux-x64/resources/app/product.json"
jq '{commit,quality}' "$root/vscode-reh-linux-x64/product.json"
