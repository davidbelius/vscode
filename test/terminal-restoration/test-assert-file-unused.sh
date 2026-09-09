#!/usr/bin/env bash
set -euo pipefail
guard=$(dirname "${BASH_SOURCE[0]}")/assert-file-unused.sh
fixture=$(mktemp /tmp/vscode-file-use-fixture-XXXXXXXX)
trap 'exec 9<&-; rm -f -- "$fixture"' EXIT
bash "$guard" "$fixture"
exec 9<"$fixture"
if bash "$guard" "$fixture"; then
  printf 'Open-file control unexpectedly passed.\n' >&2
  exit 1
fi
exec 9<&-
bash "$guard" "$fixture"
fuser() { printf 'simulated usage error\n' >&2; return 1; }
export -f fuser
if bash "$guard" "$fixture"; then
  printf 'Diagnostic-error control unexpectedly passed.\n' >&2
  exit 1
fi
unset -f fuser
printf 'PASS: unused, live reader, closed reader, and diagnostic-error controls.\n'
