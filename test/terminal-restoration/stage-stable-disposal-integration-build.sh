#!/usr/bin/env bash
set -euo pipefail
repo=/home/vscode-patch-agent/src/vscode-terminal-editor-fix
cache=/home/vscode-patch-agent/src/vscode-stable-disposal-fixed-build/src
target=/home/vscode-patch-agent/src/vscode-stable-disposal-integration-build/src
commit=63bb58a8cd6ee2fe607d3b282a523fb296f7390d
donor=c107dba2e6cd7f1204941df141dd28bf0c0b81c7
test -d "$cache/node_modules"
test -d "$cache/build/node_modules"
test ! -e "$target"
test ! -L "$target"
git -C "$repo" cat-file -e "$commit^{commit}"
git -C "$repo" diff --exit-code "$donor" "$commit" -- build extensions remote package.json package-lock.json .npmrc .nvmrc product.json
available=$(df -B1 --output=avail "$cache" | tail -1)
test "$available" -ge 140737418240
for directory in /proc/[0-9]*/cwd; do
  current=$(readlink "$directory" 2>/dev/null || true)
  case "$current" in "$cache"|"$cache"/*)
    printf 'Refusing active dependency cache: %s -> %s\n' "$directory" "$current" >&2
    exit 2 ;;
  esac
done
printf 'Staging combined Stable integration %s; free bytes %s\n' "$commit" "$available"
mkdir -p "$target"
# Keep generated dependency/extension caches, but never the donor core, Git
# index, or compiled core output. The full archive supplies all tracked files.
rsync -a --exclude=/.git --exclude=/src --exclude=/out --exclude=/out-build "$cache/" "$target/"
git -C "$repo" archive "$commit" | tar -x -C "$target"
printf 'Staging complete; source/dependency/package validators must pass before build.\n'
df -B1 "$target"
