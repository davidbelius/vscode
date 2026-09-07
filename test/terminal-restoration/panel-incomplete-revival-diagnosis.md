# Vibe-coded diagnosis of an apparent VS Code incomplete terminal revival bug

Diagnosis branch: `diagnose/terminal-panel-incomplete-revival-current`, based
on Insiders integration5c600. A partial independent implementation is now
in progress; it has not passed GUI acceptance.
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

## Instrumented GUI RED — 20:55–21:00 UTC+02

Client and server3c8330bd096, native Windows GUI test43002, exited1:
`~/vscode-native-panel-reopen-close-windows-diagnosis-20260906-r1`.
Full Windows logs, workspace storage, and GUI artifacts are preserved in
`evidence/windows-panel-incomplete-revival-diagnosis-r1/`. The failed screenshot
was visually inspected: one fresh `tmux - workspace` terminal, not the three
named originals. The server payload was rebuilt and installed in a fresh root;
its previous5c600 payload and Windows application were preserved separately.

The terminal logs establish the destructive ordering for workspace
`cd18d940c4215819caeb465e7a020ba7`:

- 20:56:45.550: first normal close writes the complete snapshot IDs5,6,7.
- 20:56:51.382: reopening reads those same three IDs.
- 20:56:52.960: backend consumes/removes the saved buffer after revival.
- 20:56:54.647: service writes three panel groups with empty terminal lists.
- 20:56:54.921: shutdown sees three instances with attach IDs8,9,10 but no
  persistent process IDs; its connection state is still Connecting.
- 20:56:54.931: shutdown snapshots only background IDs11,12.
- 20:56:55.170: that incomplete snapshot is written and shutdown proceeds.
- 20:56:55.184: will-shutdown still has no persistent IDs for the three panels.
- 20:57:00.403: next launch reads only11,12, proving which snapshot survived.

`RemoteTerminalBackend` adds PTYs to its map only after the attach RPC returns.
`TerminalService` serializes that map without coordinating with pending
restoration. `TerminalGroup.getLayoutInfo` excludes terminals without a
persistent ID. Finishing instance creation is therefore not sufficient to
publish a complete restorable layout or process snapshot.

The recovery design must cover both records, not merely add an arbitrary sleep:
coordinate completion before publishing, retain recoverable state if the
bounded shutdown deadline expires, and prevent a late pending write from
replacing the final state. Include deadline/late-completion source tests before
claiming that a wait-for-processReady change is sufficient. No production fix
has yet been implemented.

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

## Post-diagnosis research — 2026-09-06

Repeated GitHub issue/PR searches for `terminal persistTerminalState`,
`terminal attachToProcess shutdown`, and `is:pr terminal revival shutdown`
inside microsoft/vscode, plus web searches for processReady/shutdown and
restoration/closing. The first two GitHub queries returned no issues. The PR
query returned276420 (already inspected) and271983. Reviewed271983's patch:
it introduces forcePersist background-terminal persistence and does not wait
for panel attachment or preserve a complete snapshot during early close.
No credible PR claiming to solve this demonstrated race was found, so there
is no matching candidate head to test before our implementation.

- [PR271983](https://github.com/microsoft/vscode/pull/271983)
  - problem: Hidden forcePersist terminals were not restored across sessions.
  - similarity: It changes terminal layout and process persistence paths.
  - difference: It adds background-terminal support rather than coordinating
    incomplete panel attachment with shutdown.
  - verdict: not same bug (merged feature; not a candidate fix for this race).

## Independent implementation checkpoint — 21:16 UTC+02

`fix/terminal-panel-incomplete-revival-current`, based directly on upstream1512,
HEAD2bc43408e27: waits for restored process attachment within2000ms, rejects
late persistence initiation after that deadline, and skips empty pending-panel
layout writes. Three focused source tests pass, and all11TerminalService tests
pass. An initial missing timeout import was caught and corrected before these
passes. No GUI acceptance or Stable backport has been run for this code.

This is intentionally not described as complete: source service tests used a
fake backend that retained its original snapshot. The actual backend removes
both recovery records earlier, as the diagnostic trace showed. New regression
3da09bd36e2 constructs the actual RemoteTerminalBackend through test DI and
stubs only its transport. It fails cleanly on upstream behavior: both saved
buffer and layout become undefined immediately after getTerminalLayoutInfo,
before any process attaches. The only production-file difference on that test
branch is exporting the existing class so the test can instantiate it.

Remaining implementation must retain coherent recovery state through a
timeout and publish a fresh complete snapshot after successful attachment;
merely leaving stale records forever would risk repeated/duplicate revival.
Both the success and timeout paths need backend coverage and GUI verification.
