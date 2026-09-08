#!/usr/bin/env bash
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root for license information.
# Native GUI-only reduction: do not assume a PTY remains alive after closing
# the local desktop. Relaunch is the explicit native command under test.

source "$(dirname "${BASH_SOURCE[0]}")/restored-panel-to-editor-regression.sh"

phase=roundtrip-relaunched-editor
command 'Terminal: Relaunch Active Terminal'
wait_for 'panel=none editor=[0-9]*'
roundtrip_snapshot
roundtrip_assert_title
assert_exact_native_clients 1

printf 'PASS: native Relaunch Active Terminal retained the restored terminal original tmux profile\n' |
  tee -a "$artifacts/results.log"
