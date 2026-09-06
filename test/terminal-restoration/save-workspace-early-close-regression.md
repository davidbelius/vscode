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

- Candidate Windows client and server:5c600.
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

Upstream GUI run28383 finished at
`~/vscode-save-workspace-early-close-windows-upstream-20260906-r1` using ade8
on both ends. Save Workspace As disconnected the remote before the close step
(exit2), so it is not a discriminating RED for the observed post-close loss.
The reduced upstream reload/early-close case without Save As passed (25044).
The candidate settled-close control also passed (55848). The third candidate
early-close repeat (38233) FAILED with two panel terminals rather than three:
`~/vscode-save-workspace-early-close-windows-candidate-20260906-r3`.
Screenshot inspection confirmed two entries, including warning badges. The
filename `observed-one-panel.png` reflects an initial text-only misreading,
not the actual screenshot count. Full GUI artifacts, client logs and workspace
storage are preserved in `evidence/windows-save-early-close-candidate-r3/`.
This establishes a focused candidate recurrence, not yet an upstream RED.

A further upstream reduction uses `reload-close-during-startup` with
`VSCODE_RAPID_CLOSE_INITIAL_WORKSPACE_FILE=1` and a new explicit
`VSCODE_RAPID_CLOSE_DELAY_SECONDS=2` timing probe. It does not invoke Save As,
thus avoiding the earlier upstream remote-disconnection failure. The delay
does not alter the default regression or mask its original failure.

That two-second upstream reload delay passed (45333). The candidate control
which explicitly renames all three terminals FAILED (53432): after Save As
and normal close/reopen, only one fresh unnamed terminal was visible.
Artifacts and trace logs are in `evidence/windows-save-early-close-renamed-r1/`.
This rules out the simple explanation that only untouched terminals are
intentionally excluded from persistence; it does not yet isolate the cause.

The next upstream reduction uses `reopen-close-during-startup.sh`: create and
rename three terminals, close normally, start the same workspace again, close
that new window four seconds after DevTools becomes available, then reopen
and assert three terminals. Unlike ordinary Reload Window, the first full
close requires process revival rather than just attachment to live processes.
This test uses native GUI input and no Save As or Terminal Sessions. The new
early-return launch option applies only to this explicit timing probe; normal
launch readiness checks remain unchanged.

### Preliminary trace observations (not yet a completed diagnosis)

Named candidate run, 2026-09-06:

- 20:19:42.023: the server receives three empty terminal groups for the saved
  workspace while restoration is still pending.
- 20:19:42.633: attachment requests for the original three PTYs (438–440) arrive.
- 20:19:42.671: the client receives normal window-close notification.
- 20:19:43.326: normal shutdown proceeds; PTYs438–440 are subsequently disposed.
- 20:19:49.801: the next startup revives background `Check remote` processes;
  the expected named panel terminals do not return.

These observations direct the reduction toward incomplete restoration state
at shutdown. They do not yet prove which write caused the loss, whether our
integration introduced it, or whether an existing upstream bug covers it.
Do not number a new fix or implement a production change on this evidence alone.

## Preliminary upstream search — 2026-09-06

Searched GitHub issues and PRs in `microsoft/vscode` for `"save workspace"
terminal`, `terminal shutdown`, and `terminal "closing" "restoration"`, plus
web searches for Save Workspace As terminal restoration and closing during
startup. This is preliminary symptom research, not completion of the required
post-RED or post-diagnosis research gates.

### [#47746](https://github.com/microsoft/vscode/issues/47746)

problem: Saving and reopening a workspace changed two panel terminals into one.
similarity: This is the closest visible sequence and count-loss symptom.
difference: The 2018 report predates terminal persistence and was closed as a duplicate of the original [persistence feature request #20013](https://github.com/microsoft/vscode/issues/20013), not a diagnosed early-close race.
verdict: not same bug (historical missing functionality; matching symptom does not establish matching cause).

### [PR #307472](https://github.com/microsoft/vscode/pull/307472)

problem: Closing one of several windows can kill PTYs another window is using.
similarity: It changes terminal shutdown from disposal to detachment.
difference: Our sequence closes its single isolated window after workspace migration, rather than preserving terminals in another open window.
verdict: not same bug (no demonstrated cross-window process ownership in this failure).

No reviewed PR currently claims to solve the demonstrated Save As/early-close
sequence. PR #312482 proposes a separate opt-in daemon terminal architecture,
not a correction of this native workspace-transfer path; it is not an exact
candidate fix. Wrong-directory and task-terminal reports were excluded as
merely topical. Repeat research after a discriminating regression and after
diagnosis; if a credible matching PR emerges, test its exact head first.
