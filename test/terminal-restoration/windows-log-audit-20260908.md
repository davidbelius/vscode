# Windows Insiders log audit — 2026-09-08

Scope: the running full matrix `~/master-complete-insiders-windows-20260908-r2`,
client/server `08c61b7872fd56d98df0270a41294b6c0eea22a4`. This is a bounded
read-only inspection, not a full-matrix or freestyle pass.

The inspected Windows user data is under
`%LOCALAPPDATA%/vscode-terminal-restoration-insiders-test/runs/master-complete-insiders-windows-20260908-r2/user-data`.
Main logs in `20260908T034947`, `20260908T035147` and `20260908T035321`
contain no `[error]`, `Failed to set path`, `appUpdate` or `focusWhenReady`
matches at the inspection time (~01:54 UTC). This supports the updater-flag
repair for these starts, not a claim that all logs are error-free.

## Renderer compatibility messages

The renderer logs contain `PendingMigrationError` about Node's `navigator`
global. Captured stacks identify built-in `github-authentication` and
`ms-vscode-remote.remote-ssh-0.129.2026082615`. The pinned source at
`src/vs/workbench/api/node/extensionHostProcess.ts:141` installs a compatibility
getter when global-navigator support is disabled. It reports this diagnostic
through `onUnexpectedExternalError` and returns `undefined`; this is not a
throw that aborts extension activation. The same source file is unchanged by
our terminal-restoration patches. Remote connection and the native hidden-client
GUI case completed successfully. Do not change the compatibility setting just
to silence the log.

The sampled logs also contain Node `[DEP0169]` warnings about `url.parse()`;
these are deprecation diagnostics, not an observed terminal-restoration failure.
Any corresponding visible warning badge still needs explicit inspection in the
fresh freestyle round. These observations do not establish that arbitrary
future extension errors are harmless.

## One missing-PTY reply is not the tmux restoration failure

Renderer log `20260908T034947/window1/renderer.log` records a missing PTY433
at 03:49:53.947 (Windows/Arch local time, UTC+02). Its stack is
`PtyService.orphanQuestionReply`, not process creation or restored attachment.
The matching server evidence is in
`~/.vscode-server-oss-paired-revival-current/.vscode-server-oss/data/logs/20260908T013924/ptyhost.1.log`
as inspected at 01:56 UTC (rotating filenames must not be assumed permanent):

- 03:49:53.353: process433 created.
- 03:49:53.629: PID1104280 ready in `/`.
- 03:49:53.719: title is `Check remote`; executable title is `/bin/sh`.
- 03:49:53.880: orphan question sent.
- 03:49:53.891: process exits with status0.
- 03:49:53.934: its delayed orphan reply arrives, 43ms after exit, and
  `_throwIfNoPty` reports that the already-exited process is absent.

The actual hidden-client case uses PTY439 and run-scoped tmux session
`native-handoff-19518-de89459ec1fec5098efddc84`. Its three complete reload/
GUI-close cycles passed the exact visible-terminal and tmux-client checks.
The captured PTY433 error is thus an explained late reply for a short-lived
remote-check shell, not evidence that this test lost its tmux terminal or
created an extra client. No new numbered restoration defect is assigned from
this log entry alone; a future visible failure or unexplained identity mismatch
must still enter the regression-first workflow.

