#!/usr/bin/env bash
set -euo pipefail
repo=/home/vscode-patch-agent/src/vscode-terminal-editor-fix
cache=/home/vscode-patch-agent/src/vscode-restored-terminal-relaunch-test/src
target=${1:-/home/vscode-patch-agent/src/vscode-contributed-default-fixed-build/src}
reference=${2:-/home/vscode-patch-agent/src/vscode-contributed-default-restoration-test/src}
commit=${3:-77f331e9d7afeb4fef04111d096603fbf490f3bd}
[[ $target =~ ^/home/vscode-patch-agent/src/vscode-[a-z0-9-]+/src$ ]]
[[ $reference =~ ^/home/vscode-patch-agent/src/vscode-[a-z0-9-]+/src$ ]]
[[ $commit =~ ^[a-f0-9]{40}$ ]]
test ! -e "$target"
test ! -L "$target"
test "$(git -C "$reference" rev-parse HEAD)" = "$commit"
for input in .nvmrc .npmrc package.json package-lock.json build/package.json build/package-lock.json remote/package.json remote/package-lock.json; do
  cmp "$reference/$input" "$cache/$input"
done
available=$(df -B1 --output=avail "$cache" | tail -1)
# 25GiB peak staging/build budget plus10GiB margin above100GB floor.
test "$available" -ge 137580963840
for directory in /proc/[0-9]*/cwd; do
  current=$(readlink "$directory" 2>/dev/null || true)
  case "$current" in "$cache"|"$cache"/*)
    printf 'Refusing active dependency cache: %s -> %s\n' "$directory" "$current" >&2
    exit 2 ;;
  esac
done
mkdir -p "$target/build" "$target/remote"
cp -a "$cache/node_modules" "$target/node_modules"
cp -a "$cache/build/node_modules" "$target/build/node_modules"
cp -a "$cache/remote/node_modules" "$target/remote/node_modules"
cp -a "$cache/extensions" "$target/extensions"
cp -a "$cache/.build" "$target/.build"
git -C "$repo" archive "$commit" | tar -x -C "$target"
printf 'Staged %s; source/package validators must still pass.\n' "$commit"
df -B1 "$target"
