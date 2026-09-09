#!/usr/bin/env bash
# Read-only guard: an inspection error must never mean that a file is unused.
set -euo pipefail
if (( $# == 0 )); then
  printf 'Pass explicit absolute regular-file paths.\n' >&2
  exit 2
fi
command -v fuser >/dev/null
for target in "$@"; do
  if [[ $target != /* || ! -f $target || -L $target ]]; then
    printf 'Refusing nonphysical regular file: %s\n' "$target" >&2
    exit 2
  fi
  result=0
  # Some fuser implementations reject --. The absolute-path guard prevents
  # option injection without it. Capture stderr as well as the exit status:
  # both an unused file and a usage/permission error can return status 1.
  diagnostic=$(fuser "$target" 2>&1) || result=$?
  if [[ $result != 1 || -n $diagnostic ]]; then
    printf 'Cannot establish unused file (%s, status %s): %s\n' "$target" "$result" "$diagnostic" >&2
    exit 1
  fi
done
