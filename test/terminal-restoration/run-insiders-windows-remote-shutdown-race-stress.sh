#!/usr/bin/env bash
# Compatibility entry point: all wiring is owned by the common runner.
# Pass MANIFEST --run-root FRESH_PATH [--mode preflight|smoke|full].
set -euo pipefail
script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
exec python3 "$script_dir/run-restoration-matrix.py" "$@" --lane windows-remote --require-release insider
