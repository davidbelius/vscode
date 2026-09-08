#!/usr/bin/env bash
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root for license information.
# Sourced by the native GUI harness. One explicitly selected tmux profile,
# ordinary bash as default, no Terminal Sessions and no storage mutation.
# Mirrors the Windows operator's observed normal-close round trip exactly.

source "$(dirname "${BASH_SOURCE[0]}")/native-restored-terminal-observation.sh"

phase=roundtrip-created-panel
create_terminal
wait_for 'panel=[0-9]* editor=none'
rename_active_terminal a
assert_exact_native_clients 1
roundtrip_snapshot
roundtrip_assert_title

close_test_window_gracefully
phase=roundtrip-restored-panel
launch
reveal_panel_if_hidden
wait_for 'panel=[0-9]* editor=none'
assert_exact_native_clients 1
roundtrip_snapshot
roundtrip_assert_title

command 'Terminal: Move Terminal into Editor Area'
phase=roundtrip-moved-editor
wait_for 'panel=none editor=[0-9]*'
roundtrip_snapshot
roundtrip_assert_title

close_test_window_gracefully
# Preserve the completed shutdown snapshot before revival consumes it. It can
# show contradictory buffer/editor launch metadata even when the label is right.
db=$(workspace_db)
sqlite3 -cmd '.timeout 5000' "$db" ".backup '$artifacts/roundtrip-before-editor-reopen-state.vscdb'"
phase=roundtrip-restored-editor
launch
wait_for 'panel=none editor=[0-9]*'
roundtrip_snapshot
roundtrip_assert_title
assert_exact_native_clients 1

printf 'PASS: native terminal a retained its tmux identity through panel restore, move to editor, and second GUI close/reopen\n' |
  tee -a "$artifacts/results.log"
