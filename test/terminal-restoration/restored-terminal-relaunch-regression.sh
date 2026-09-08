#!/usr/bin/env bash
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root for license information.
# Native GUI-only reduction: do not assume a PTY remains alive after closing
# the local desktop. Relaunch is the explicit native command under test.

source "$(dirname "${BASH_SOURCE[0]}")/native-restored-terminal-observation.sh"

if [[ ${VSCODE_TEST_MODE:-} == restored-editor-relaunch ]]; then
  source "$(dirname "${BASH_SOURCE[0]}")/restored-panel-to-editor-regression.sh"
  phase=relaunch-relaunched-editor
  topology='panel=none editor=[0-9]*'
else
  phase=relaunch-created-panel
  create_terminal
  wait_for 'panel=[0-9]* editor=none'
  rename_active_terminal a
  assert_exact_native_clients 1
  roundtrip_snapshot
  roundtrip_assert_title

  command 'Developer: Reload Window'
  wait_for_workbench
  reveal_panel_if_hidden
  phase=relaunch-restored-panel
  wait_for 'panel=[0-9]* editor=none'
  assert_exact_native_clients 1
  roundtrip_snapshot
  roundtrip_assert_title

  phase=relaunch-relaunched-panel
  topology='panel=[0-9]* editor=none'
fi
command 'Terminal: Relaunch Active Terminal'
wait_for "$topology"
roundtrip_snapshot
roundtrip_assert_title
assert_exact_native_clients 1

printf 'PASS: native Relaunch Active Terminal retained the restored terminal original tmux profile\n' |
  tee -a "$artifacts/results.log"
