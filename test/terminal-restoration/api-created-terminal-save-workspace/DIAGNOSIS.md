# Diagnosis: revived PTY ID collision drops a distinct panel terminal

The full GUI reproducer failed on the diagnosis build at
`0fa5f401f54ce5c9d81c33f8982548a6a12b1b2a`. Its isolated profile and logs
are preserved on ArchSurface at
`~/vscode-diagnose-api-created-local-r1`.

Before **Save Workspace As**, the folder workspace contained panel PTYs 1 and
2 and editor PTY 3. The workspace transition staged panel layout `[1,2]` under
the new workspace identity. On the following reload the pty host expanded
those panel entries to `[4,5]`, and all three distinct tmux processes remained
available.

After the GUI close/reopen, a new pty host generation reassigned IDs. The
panel layout expanded to attach targets `[2,3]`, while the editor memento still
identified its different old attach target as ID 3. Their process IDs,
shell-integration nonces, names, and tmux arguments were different.

The overlap arbitration added by `fix/overlapping-terminal-revival-claims`
treated a bare numeric ID match as sufficient before consulting PID or
`shellIntegrationNonce`. It therefore classified panel attach target 3 as the
editor terminal, skipped its panel creation, and durably rewrote the panel
layout to contain only ID 2. The final visible state was one panel terminal and
one editor terminal although all three tmux sessions survived.

Numeric PTY IDs are scoped to a pty-host generation and are not a stable
logical identity across process revival. When both attach records have a
shell-integration nonce, that nonce must be authoritative: a differing nonce
must reject a match even when numeric IDs collide. PID is a fallback only when
a nonce is unavailable, and numeric ID is the final legacy fallback.

## Post-diagnosis upstream search

Searches on 2026-09-05 covered PTY ID reuse/collision, panel/editor revival
arbitration, `persistentProcessId`, `shellIntegrationNonce`, and terminal
process revival in `microsoft/vscode` issues and pull requests.

- problem: microsoft/vscode#327326 requests an extension-visible stable logical terminal-session ID across reload and process revival.
  similarity: It explicitly notes that process IDs can change during revival and therefore cannot identify a logical terminal across generations.
  difference: It is a public API feature request; this failure is an internal arbitration bug caused by treating a generation-scoped PTY ID as globally stable.
  verdict: not same bug (it independently confirms the identity invariant).
- problem: microsoft/vscode#140429 reported terminal editors not restoring after restart and was fixed and verified in 2022.
  similarity: It concerns mixed panel/editor process revival and a missing editor terminal after restart.
  difference: The old report predates this arbitration code and loses an editor; this regression drops a distinct panel terminal after a numeric-ID collision.
  verdict: not same bug.
- problem: microsoft/vscode#319200 reports an editor terminal intermittently restoring state from another workspace.
  similarity: It suggests terminal revival state can be associated with the wrong logical terminal or workspace.
  difference: It reports a wrong working directory and provides no evidence of panel/editor arbitration or a reused PTY ID.
  verdict: not same bug.

No upstream pull request claims to fix this demonstrated internal ID-collision
mechanism, so there is no candidate patch to test before correcting the
independent overlap-arbitration fix.
