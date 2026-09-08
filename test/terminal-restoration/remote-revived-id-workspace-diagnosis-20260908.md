# Remote revival workspace identity — RPC diagnosis established

Vibe coded diagnosis for an apparent VS Code bug. Not a fix or release claim.

Canonical branch: `diagnose/remote-revived-id-workspace-current`, based on
current Insiders integration `08c61b7872fd56d98df0270a41294b6c0eea22a4`.
Linked worktree: `/home/dev/vscode-remote-revived-id-workspace-diagnose`.
It contains the independent regression and first research note, plus
diagnosis-only logging of the expected workspace ID and the actual wire
argument array. The array remains `[id]`; this branch does not fix the defect.
This instrumentation has not been built or GUI-tested. The RPC diagnosis is
established by the independent failing contract test, the unchanged server's
actual one-argument trace, and inspection of both forwarding layers; it does
not depend on claiming that the optional new log was executed.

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

## Second upstream research gate — 2026-09-08, after RPC diagnosis

Repeated GitHub issue/PR searches for `getRevivedPtyNewId`, the symbol with
`workspaceId`, terminal/revived/workspace PRs, terminal/workspace/revival PRs,
and shellLaunchConfig/attach, plus a web search for the diagnosed code paths.
The symbol-only search again returns only
[PR151852](https://github.com/microsoft/vscode/pull/151852); the symbol plus
workspaceId and terminal/workspace/revival PR searches return zero results.
Broader hits concern agent sessions, initial profile selection or unrelated
extension failures, so are not added as purported matches.

PR151852 was already inspected at its exact head in the first gate: both ends
then had the intentional one-argument contract. Its problem/similarity/
difference/verdict entry remains in the companion note (not same bug).
No credible PR claims to repair this demonstrated two-argument mismatch, so
there is no candidate PR test to run before the independent RPC fix. This
limited search is not a claim that no unpublished/unindexed fix exists.

The minimal proposed correction is to send the current workspace ID followed
by the old PTY ID, matching the service contract and existing neighboring
workspace-scoped methods. Implement it on a fresh upstream-based fix branch,
not this diagnosis branch; retain the source regression. GUI and full
integration acceptance, and the separate metadata continuity question, remain
open. Stable must not be changed before the Insiders gates pass.

## Local control and remaining launch metadata boundary

Automated local control `native-panel-roundtrip-automated-local-20260908-r2`
passed the same one-terminal GUI round trip at04:31:42 UTC on unchanged08c61.
Its final screenshot was visually inspected: one terminal editor `a` and the
original tmux session with exactly one client. Nevertheless its shutdown SQLite
snapshot stores `/bin/bash`/noargs in the editor record for PTY1, while the
process buffer and processDetails retain the original `/usr/bin/tmux` command
and fixed session arguments. Thus the metadata inconsistency occurs locally
too, without the remote RPC mismatch. It is not proven resolved by fixing RPC.

Inspection identifies why the outer launch config acquires the default:
TerminalService recreates a panel instance with `{attachPersistentProcess}`;
TerminalInstance's shell-integration initialization fills missing executable/
args from the default profile before creating/attaching the process. Successful
attachment does not call the failed-attachment metadata-restoration helper.
The editor serializer later reads that outer config. This matches both SQLite
observations; it does not yet substitute for a dedicated metadata/fallback
regression and the appropriate independent-fix workflow.
