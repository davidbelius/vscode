#!/usr/bin/env bash
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/contributed-profile-focus-regression.sh"
artifacts=$(mktemp -d)
trap 'rm -f -- "$artifacts/check-selection.jsonl" "$artifacts/check-ui.txt" "$artifacts/check-failed-ui.txt" "$artifacts/results.log"; rmdir -- "$artifacts"' EXIT
phase=check
port=1
driver=mock_driver
sleep() { SECONDS=$((SECONDS + 31)); }
gui_click() { printf 'Unexpected corrective click\n' >&2; exit 9; }
gui_type() { printf 'Unexpected terminal typing\n' >&2; exit 9; }
mock_driver() {
  case "$3" in
    eval)
      [[ $4 == *'return observePanelSelection(document)'* ]] || return 2
      jq -cn --argjson tabs "$tabs" --argjson focused "$focused" \
        '{result:{result:{value:{tabs:$tabs,terminalInputFocused:$focused}}}}' ;;
    screenshot) : ;;
    text) echo 'observed GUI' ;;
    *) return 2 ;;
  esac
}
for scenario in previous wrong-focus extra-row correct; do
  focused=true
  tabs='[{"label":"old","active":false},{"label":"new","active":true}]'
  case $scenario in
    previous) tabs='[{"label":"old","active":true},{"label":"new","active":false}]' ;;
    wrong-focus) focused=false ;;
    extra-row) tabs='[{"label":"old","active":false},{"label":"new","active":true},{"label":"extra","active":false}]' ;;
  esac
  if assert_contributed_profile_focus 2 new; then
    [[ $scenario == correct ]] || exit 1
  else
    status=$?
    [[ $scenario != correct && $status == 1 ]] || exit 1
  fi
done
printf 'PASS: wrong selection, missing keyboard focus and extra row fail; correct state passes without GUI input (4 cases)\n'
