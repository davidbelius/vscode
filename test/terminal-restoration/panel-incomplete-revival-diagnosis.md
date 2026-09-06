# Vibe-coded diagnosis of an apparent VS Code incomplete terminal revival bug

Diagnosis branch: `diagnose/terminal-panel-incomplete-revival-current`, based
on Insiders integration5c600. No production fix has been implemented.
Regression branch: `test/terminal-save-workspace-early-close-current` over
unmodified Insiders1512. The branch contains test infrastructure and a source
regression, not other production fixes.

## Discriminating Windows GUI evidence

Native mouse/keyboard, unmodified-production Insiders client/server ade8:

1. Create three tmux terminals and rename them.
2. Close the window normally.
3. Reopen the same file workspace, without using Save Workspace As.
4. Close normally four seconds after DevTools readiness, during restoration.
5. Reopen: expected three original terminals, observed one fresh terminal.

RED: `~/vscode-native-panel-reopen-close-windows-upstream-20260906-delay4`.
Local evidence: `evidence/windows-reopen-early-close-upstream-delay4/`.

CONTROL: waiting for all three terminals and tmux clients before step4 passes:
`~/vscode-native-panel-reopen-close-windows-upstream-20260906-settled-r1`.
Evidence: `evidence/windows-reopen-early-close-upstream-settled/`.

This removes the unrelated upstream Save As disconnection and distinguishes
early-close loss from an unconditional second-restart failure. No Terminal
Sessions extension is enabled in either case. The local GUI zero-delay probe
passed on unmodified source b68fc530ce8 (tool3332):
`~/vscode-native-panel-reopen-close-local-upstream-20260906-delay0`.
This is a platform/timing difference, not evidence that the Windows failure
is a harness failure. Candidate acceptance still requires both enabled lanes.

## Trace boundary and source regression

Upstream trace on 2026-09-06:

- 20:25:12.647: first normal close serializes PTYs38,39,40.
- 20:25:19.781: next startup asks for the revived layout.
- 20:25:21.778: early shutdown serializes an empty list of attached PTYs.
- 20:25:22.118: attachment requests for revived PTYs41 and43 arrive afterward.
- On the next reopen, only the newly created terminal remains visible.

The source test models this observed order through the real TerminalService
shutdown event: three restoring instances exist, but backend attachment is
pending; shutdown must not replace their complete revival snapshot with an
empty snapshot. Its first execution reached the expected failing assertion
but also exposed an incomplete fixture event. That harness error was corrected
in b68fc530ce8. The rerun99935 is clean RED: one failing assertion, actual
snapshot `[]`, expected `[41,42,43]`, without an after-each/harness failure.
Command: `./scripts/test.sh --grep "closing during panel attachment retains all revivable processes"`
after `npm run transpile-client` in Arch's source test mirror at b68fc530ce8.
No production diff relative to upstream1512 was present.

Diagnosis-only logging commit3c8330bd096 records snapshot request sequence,
requested/returned IDs, buffer consumption, and layout writes versus shutdown.
It changes only two client terminal files. The Windows staging script preserves
the5c600 application as `VSCode-win32-x64-pending-editor-control-5c600f8a6f`;
this diagnostic build is not an accepted fix or a personal installation update.

The exact durable-write ordering and recovery strategy still require diagnosis.
In particular, preserving layout alone may not preserve a process snapshot;
in-flight persistence operations and the shutdown deadline must be considered.

## Post-GUI-RED upstream research — 2026-09-06

GitHub queries in `microsoft/vscode`: `terminal "revival" "shutdown"`,
`is:pr terminal "restoration" "pending"`, `terminal restore startup shutdown`,
plus the Save As searches recorded in `save-workspace-early-close-regression.md`.
No reviewed PR claims to fix loss caused by closing while restored panel PTYs
are still attaching. PR307472 concerns closing another window; PR312482 adds
an opt-in daemon architecture. They are not exact candidate fixes.

Inspected PR271806's patch: it removes a chat-terminal shutdown veto and does
not coordinate panel attachment with snapshotting. PR276420 concerns clearing
an attachment configuration on explicit relaunch, not this normal shutdown
sequence. Keep the earlier concise comparisons rather than expanding a list
of superficially related issues. Repeat the search after the actual mechanism
is established; test any credible matching PR head before our own fix.
