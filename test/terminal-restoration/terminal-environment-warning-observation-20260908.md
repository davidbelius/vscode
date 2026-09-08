# Restored terminal warning tooltip — 2026-09-08

Result: the reproduced yellow terminal-tab decoration is VS Code's extension
environment-change warning, not evidence of lost tmux attachment. No new
VS Code or Terminal Sessions defect is established by this observation.

Controlled Windows → Remote SSH run:
`~/terminal-warning-windows-20260908-r1`, Insiders f884968bbeeffc1c7bc850ff14c5b2d1a0393ce7,
matching server, Terminal Sessions 0.22.2. Fresh isolated profile; this is not
the final freestyle acceptance round.

1. Create one persistent terminal and move it into an editor using native GUI
   commands. The complete shell prompt and normal white tab icon are visible.
2. Force-close the scoped client, then reopen the same profile. Capture
   `ddf8943428b0419081355518dd0ff8e8` still shows the prompt and white icon.
3. Create another persistent terminal in the panel (13:55:00 UTC). Capture
   `441370b92d314464bb3b2cd26b49cf4b` shows the first editor's yellow icon/text
   and triangle; both terminal prompts remain visible.
4. Locate that visible editor tab read-only, then hover it using native Windows
   mouse input. Capture `161c53f1b4f94d7db434b163a24bd5de` at 13:57:02 shows
   the tooltip: Git wants to relaunch this terminal to add its git-auth-provider
   environment contribution. The tab's accessible label independently records
   the same message. No Relaunch button was pressed to dismiss the warning.

The first terminal retains exactly one client, PID1742933/start33857516, of
`handofftest-43a3a92d-1` before and after. Its pane %1771, shell1742935/start33857517,
and workspace cwd are unchanged. The remote process survived the client crash;
this is reattachment, not a replacement shell. Native `EnvironmentVariableInfoStale`
in `terminal/browser/environmentVariableInfo.ts` supplies this warning and its
optional relaunch action.

This explains the same reproduced decoration seen in the comprehensive run;
do not treat every future yellow warning as necessarily having this cause.
The original matrix frame alone did not identify its tooltip. The earlier
extension-view registration badge is a different observation.

Evidence is in `evidence/terminal-warning-windows-20260908-r1/`: captures,
operator receipts, `warning-tab-dom.json`, native hover receipt, and before/after
tmux snapshots. Operator finished 13:57:45; cleanup passed 13:57:46, controller
and child gone, acceptance_passed false as appropriate for operator mode.

## Retained harness invocation failure

At approximately 13:56 UTC, a supplementary read-only inspection invocation
incorrectly treated `harness_runtime.command()`'s string return value as a
CompletedProcess and accessed `.stdout`. It failed before native hover/input.
This is one actual agent/harness-invocation failure, not a product failure.
The corrected invocation follows the existing helper contract and completed
the native hover and capture. No reusable helper needed a source change.
Retain the failed attempt in rolling history; it is one new failure since the
11:09 repair, not a third-in-30-minute trigger. No recurrence of the previously
repaired mechanisms has been established.
