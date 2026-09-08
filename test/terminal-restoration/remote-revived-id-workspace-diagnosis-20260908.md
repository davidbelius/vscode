# Remote revival workspace identity — diagnosis in progress

Vibe coded diagnosis for an apparent VS Code bug. Not a fix or release claim.

Canonical branch: `diagnose/remote-revived-id-workspace-current`, based on
current Insiders integration `08c61b7872fd56d98df0270a41294b6c0eea22a4`.
Linked worktree: `/home/dev/vscode-remote-revived-id-workspace-diagnose`.
It contains the independent regression and first research note, plus
diagnosis-only logging of the expected workspace ID and the actual wire
argument array. The array remains `[id]`; this branch does not fix the defect.
This instrumentation has not yet been built or GUI-tested.

## Established boundary

`RemoteTerminalChannelClient.getRevivedPtyNewId(id)` sends one RPC argument.
`RemoteTerminalChannel` forwards that array with `apply` to a service taking
`(workspaceId, id)`. Thus the old number is used as workspaceId, id is
undefined, and PtyService cannot find the workspace-scoped revival key.
The local backend supplies both arguments and does not have this mismatch.
The independent upstream-based source test is RED at exactly this boundary.

The original failed Windows GUI run recorded the one-argument calls, attempts
to attach to the obsolete IDs, and fallback process creation. Its lost terminal
had already serialized bash instead of its earlier tmux launch configuration.

## Relationship still requiring GUI reduction

The current panel restorer creates a shell launch configuration containing an
`attachPersistentProcess` target. Failed-attachment recovery copies the target's
launch metadata, but successful attachment does not take that recovery path.
TerminalEditorSerializer later serializes the instance's outer launch config.
This suggests a separate metadata-continuity question when an already restored
panel terminal is moved to an editor. Do not yet claim the missing RPC argument
fully explains or fixes every fallback-metadata case.

The native GUI reduction will use an explicit tmux profile with ordinary bash
as default, normal close/reopen, moving the restored panel terminal into an
editor, and a second normal close/reopen. Compare visible identity, tmux clients
and serialized launch metadata at each boundary, without Terminal Sessions.
The running r3 operator uses unchanged integration08c61, not this instrumented
branch. After diagnosis, repeat upstream issue/PR research and test any credible
candidate before creating an independent Insiders fix. Stable remains later.

## Native reduction result

R3 reproduced the failure with one native tmux profile terminal, renamed `a`,
first restored successfully in the panel, then moved to an editor and normally
closed/reopened again. See the companion failure note for exact actions and
receipts. Terminal Sessions was disabled and no extension commands were invoked.
Before the second reopen, one SQLite snapshot contains contradictory launch
metadata for PTY970: the process buffer preserves tmux, while the editor
memento stores bash. The server then logs the missing-workspace lookup for970;
the resulting editor's focused GUI shell check prints TMUX=unset.

This confirms both observed boundaries without relying on extension behavior.
It does not yet establish whether correcting the remote lookup alone provides
sufficient recovery when the original remote PTY really is unavailable. Keep
that fallback-metadata invariant separate during diagnosis and fix evaluation.
