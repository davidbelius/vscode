#!/usr/bin/env bash
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root for license information.
# Build a pinned upstream dependency in a fresh private prefix; never install globally.
set -euo pipefail
if [[ $# != 4 ]]; then
  echo "usage: $0 ARCHIVE SHA256 COMMIT NEW_ROOT" >&2
  exit 2
fi
archive=$(realpath -e -- "$1")
expected_sha=$2
commit=$3
root=$4
[[ $root = /* && ! -e $root && ! -L $root ]]
[[ $commit =~ ^[0-9a-f]{40}$ && $expected_sha =~ ^[0-9a-f]{64}$ ]]
[[ $(sha256sum "$archive" | cut -d' ' -f1) = "$expected_sha" ]]
mkdir -- "$root"
exec > >(tee "$root/build.log") 2>&1
trap 'result=$?; printf "exit_code=%s\nfinished_at=%s\n" "$result" "$(date -u --iso-8601=seconds)" > "$root/build-result.txt"' EXIT
printf 'upstream_commit=%s\narchive_sha256=%s\nstarted_at=%s\n' "$commit" "$expected_sha" "$(date -u --iso-8601=seconds)"
# Two small C compiler jobs, each capped at1GiB virtual memory. No VS Code build.
ulimit -v 1048576
mkdir -- "$root/src" "$root/build"
tar -xzf "$archive" -C "$root/src"
cd "$root/build"
"$root/src/configure" --enable-option-checking=fatal --prefix="$root/prefix" --with-curses --with-shared-termcap-library --enable-shared --disable-static
make -j2 shared
make install-shared
test -f "$root/prefix/lib/libreadline.so.8"
sha256sum "$root/prefix/lib/libreadline.so.8"
# Readline otherwise leaves termcap symbols to its caller. Arch's Bash expects
# its shared Readline to declare that dependency, as the packaged library does.
readelf -d "$root/prefix/lib/libreadline.so.8" | grep -E 'NEEDED.*lib(ncursesw|tinfo)'
LD_LIBRARY_PATH="$root/prefix/lib" ldd /usr/bin/bash
LD_LIBRARY_PATH="$root/prefix/lib" /usr/bin/bash --noprofile --norc --version | head -n 1
