#!/usr/bin/env bash
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
# Native GUI reduction: changing persistence prevents backend buffer revival,
# while the already-created editor still serializes its original launch data.
source "$(dirname "${BASH_SOURCE[0]}")/missing-pty-editor-observation.sh"
source "$(dirname "${BASH_SOURCE[0]}")/gui-settings.sh"

create_terminal
wait_for 'panel=[0-9]* editor=none'
rename_active_terminal missing-pty-title-marker
command 'Terminal: Move Terminal into Editor Area'
wait_for 'panel=none editor=[0-9]*'
phase=missing-pty-before-close
set_workspace_boolean_setting terminal.integrated.enablePersistentSessions false
gui_shortcut escape
missing_pty_capture before
close_test_window_gracefully
missing_pty_capture closed
phase=missing-pty-after-reopen
launch
missing_pty_assert_visible
missing_pty_capture reopened
assert_exact_native_clients 1
printf 'PASS: native missing-PTY recovery retained the original command, shell, editor and title; inspect initial-content captures\n' |
  tee -a "$artifacts/results.log"
