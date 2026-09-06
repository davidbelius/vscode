# Vibe-coded regression for an apparent VS Code Save Workspace As / early-close bug

## Observed failure (not yet an upstream diagnosis)

The Windows → ArchSurface GUI matrix on Insiders candidate
`5c600f8a6f101337444d519286c0e064b7c68422` stopped in
`native-save-workspace-panel-layout`: three panel terminals before Save
Workspace As, one after a normal close/reopen. Terminal Sessions was disabled.

Evidence: workspace `evidence/windows-native-save-panel-failure-r2/`, including
client logs, workspace storage, remote-server logs, GUI text and failed
screenshot. The new-renderer capture immediately before close contains no
visible terminals. That suggests an early-close boundary, but does not prove
whether this is a remaining workspace-transfer bug, a startup-restoration bug,
or a test-observation problem. The newly visible single terminal may have been
created by the post-reopen Focus Terminal command; do not assume it is a
survivor of the original three.

## Isolated test

Branch `test/terminal-save-workspace-early-close-current` inherits only the
existing test harness over unmodified Insiders1512. It adds current safe
process-lifecycle helpers and strict topology matching, but no production fixes.

Run `save-workspace-early-close-windows.sh` on ArchSurface, explicitly setting
`VSCODE_WINDOWS_APP`, `VSCODE_REMOTE_SERVER_INSTALL_PATH`,
`VSCODE_REMOTE_SERVER_COMMIT`, and a fresh `VSCODE_NATIVE_HANDOFF_BASE`.
The wrapper holds the shared matrix lock and selects the existing minimal
native Save Workspace As case with graceful close/reopen.

Default: create three native tmux terminals through the GUI, save the workspace,
wait for the new renderer/remote label, then close normally and reopen.
Control: additionally set `VSCODE_SAVE_CLOSE_WAIT_FOR_TERMINALS=1` to wait
for all three panel terminals before closing. This is an explicit comparison,
not a silent change that makes the original failure disappear.

The wrapper records the pre-close topology and normal desktop exit. Both
variants require exactly three panel terminals after reopen. All acceptance
actions use native GUI input; read-only inspection checks the result.
Source-level and GUI upstream RED gates remain outstanding.

## Runtime identities available for the next checks

- Candidate Windows client and server:5c600 (focused repeat currently running).
- Unmodified-production Insiders Windows control:
  `VSCode-win32-x64-upstream-control-ade8b90918`.
- Matching server:
  `~/.vscode-server-oss-hidden-current/.vscode-server-oss/bin/ade8b90918bbe1738b94fbb60e84509208da567b`.
- ade8 differs from upstream1512 only under `test/terminal-restoration/`.
  Do not count an upstream Save Workspace As failure as the same mechanism
  merely because its terminal count is wrong: compare the settled control.

No new defect number or production fix is claimed. After a discriminating RED
regression, do the upstream issue/PR search, then diagnosis and the second
research gate. Stable work and release remain paused.

Focused candidate repeats r1 (94273) and r2 (49015) both passed. The first
recorded an empty pre-close panel; that alone is not sufficient to trigger the
failure. Removed its extra CDP pre-close topology query in d6e3b7d73a1 to keep
the default path's timing closer to the failed matrix. The preserved failure's
renderer log reports missing PTY348 in an `updateTitle` call, not directly in
an attachment call; it may be a consequence rather than a cause.

Upstream GUI run28383 is active at
`~/vscode-save-workspace-early-close-windows-upstream-20260906-r1` using ade8
on both ends. Its result and the settled control remain pending. Do not infer
a RED result or same-mechanism match before inspecting them.
