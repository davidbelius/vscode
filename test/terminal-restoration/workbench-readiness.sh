#!/usr/bin/env bash
# Shared by native and extension GUI cases. Call only at settled checkpoints;
# early-close race stimuli deliberately bypass this gate.
wait_for_workbench() {
  local -a args=(--driver "$driver" --port "$port"
    --host "${remote_authority#ssh-remote+}"
    --output "$artifacts/$phase-readiness.jsonl")
  if [[ -n ${1:-} ]]; then args+=(--previous-generation "$1"); fi
  python3 "$(dirname "${BASH_SOURCE[0]}")/workbench_readiness.py" "${args[@]}"
}
