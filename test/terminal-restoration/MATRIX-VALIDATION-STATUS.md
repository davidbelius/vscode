# Terminal restoration matrix validation status

## Current checkpoint — 2026-09-13

Insiders runtime `e2db3a2bc771fab9264e42e8dac669369c65b6fb` passed the
expanded35-check local and Windows→RemoteSSH matrices on September13. See
`insiders-expanded-matrix-acceptance-20260913.md` for reviewed original evidence.

Current Stable runtime `63bb58a8cd6ee2fe607d3b282a523fb296f7390d` combines the
accepted independent backports. Its source gate, Linux client/server packages,
Windows package/compatibility qualification and local focused3 GUI checks pass.
Its full35 local matrix passed17:57:19UTC (2207.4seconds), including smoke,
34 dispatcher cases, the separate cursor case and cleanup. Parent reviewed
original logs/identities and final GUI frames; complete evidence is in
`evidence/integration-disposal-stable-local-full-20260913-r1`. Windows
focused/full35, a fresh Windows freestyle round and exact personal-upgrade,
launcher and rollback checks remain mandatory. Linux→SSH remains user-disabled.
See `stable-disposal-integration-20260913.md` and `master-workflow-progress.md`.
Neither this checkpoint nor a build receipt authorizes a personal handoff.

## Historical candidate qualification — 2026-09-08

Stable50faeb0d141850041688e5fc8f8f97bc05938517 and Terminal Sessions0.22.2
now pass both complete32-case GUI matrices, each with its own4-cycle GUI
smoke and scoped cleanup:

- Local:`~/stable-verified-backports-full-local-20260908-r1`, PASS18:22:19UTC,
  1951.0seconds, controller1918710 and matrixchild1920810 gone.
- Windows11→RemoteSSH:`~/stable-verified-backports-full-windows-20260908-r1`,
  PASS19:46:21UTC,4685.5seconds, controller1990585 and matrixchild1992893 gone.

Both exact candidates, matching server, VSIX and required source ancestry
were verified by preflight. Complete evidence is copied to the corresponding
workspace `evidence/` directories; original profiles remain on the test hosts.
Neither run recorded a harness failure; command-log audits found no harness
failure, traceback or timeout markers. Source/focused/neighbor gates also
passed; see `current-candidate-release-checklist-20260908.md` for exact scope,
screenshots inspected and the corrected downstream backport provenance.

The Insiders full passes below remain valid. A fresh Windows freestyle round
on unchanged50fa+0.22.2 is starting next, followed by the exact personal
installer/permanent-command/rollback gates. Those are still pending: this is
not a completed release or personal installation. Linux→SSH is skipped by
user request. The later dated checkpoints supersede historical pending items.

Insiders candidate `f884968bbeeffc1c7bc850ff14c5b2d1a0393ce7`, with matching
desktop/server packages and Terminal Sessions 0.22.2, passed the complete
**32-case Windows 11 → Remote SSH matrix** at **12:50:07 UTC**.
Run: `~/launch-metadata-full-windows-20260908-r1`; elapsed4768.2seconds.
Both controller1548694 and matrix child1551158 exited; final status is passed,
including cleanup. The run recorded no harness failures, and an additional
scan of retained command logs found no harness-failure/timeout markers.

Evidence is in `evidence/launch-metadata-full-windows-20260908-r1`, including
preflight client/server/VSIX identities, status/controller logs, all32 case
results and case artifacts. Full profiles remain on the test hosts. Native
cases do not use Terminal Sessions; extension integration cases explicitly do.
The strengthened causal missing-PTY regression and separate ordinary-revival
control both passed. Restored screenshots were inspected, including those
cases, the profile-created panel terminals and final editor early-close case.

The expanded **local 32-case matrix also passed**, at **13:37:35 UTC**,
under `~/launch-metadata-full-local-20260908-r2`, elapsed2783.5seconds.
Controller1637599 and matrix child1640193 exited; cleanup passed. No harness
failure was recorded, and the command-log scan found no failure/timeout
markers. Complete case evidence/status is copied to the matching workspace
evidence directory. The causal fallback image and identity/warning evidence
were inspected; this full run supersedes the earlier31-case-only local gate.

Both enabled Insiders matrices now pass, but this is **not final release or
handoff acceptance**. The Stable readiness-composition
audit, independent Stable RPC/metadata backports and their gates, terminal
warning-tooltip follow-up, fresh final Windows freestyle and exact personal
installation checks remain pending. Linux → Remote SSH remains user-disabled.
Use the live status journal rather than this dated entry to assess liveness.

## Historical candidate qualification — 2026-09-07

The historical twenty-fix passes below do **not** accept the newer candidates.
Current runtime candidates are Insiders 08c61b7872fd56d98df0270a41294b6c0eea22a4
and Stable 5c2e8e2eb17082abeae7f45c689eb36ee9c9b8f1, with integrated Terminal
Sessions 0.22.2 (d126675ff9cf2093199006855fc3106a842f9638).

- Current source gates pass on both release lines. Stable's test-only fixture
  revision is ce33698d5649d1679d20d6b042fe6c0e89fe645a; an audited diff confirms
  unchanged production code relative to the packaged 5c2e8e2 candidate.
  Source evidence: `evidence/source-validation-20260907`.
- Stable local full matrix passed all 27 cases at
  `~/master-complete-local-20260907-r1`.
- Insiders local full `~/master-complete-insiders-local-20260907-r1` stopped
  at 00:07:34 UTC on September 8: an interrupted older Windows test's tmux
  client contaminated the reused port-only session namespace. It is not a
  pass. See `harness-session-isolation-20260908.md`; repair qualification
  and a fresh full run remain required.
- Full Windows matrices on both release lines remain outstanding after
  deliberate interruptions under the harness-improvement loop. Interrupted
  runs and successful smoke checks are not matrix acceptance.
- Linux → Remote SSH is **SKIPPED (user-disabled)** for current qualification.
- Fresh Windows freestyle acceptance and final personal handoff remain pending.

September 8 update: harness repair qualification passed locally and on
Windows → Remote SSH, including the new explicit profile-dropdown/panel-name
case with reload and GUI close/reopen. The expanded suite has 28 cases.
Fresh Insiders local full PASSED all 28 cases at 01:46:57 UTC under
`~/master-complete-insiders-local-20260908-r2` (2035.8 seconds, no harness
failures; controller and child exited). Receipts/artifacts are copied to
`evidence/master-complete-insiders-local-20260908-r2`.
Fresh full Insiders Windows `~/master-complete-insiders-windows-20260908-r2`
FAILED at 02:31:58 UTC, after 16 cases passed. The second graceful Terminal
Sessions restart retained three visible terminal names but relaunched one as
bash instead of its original tmux process. Controller and child are terminal;
this is not an accepted run. See `remote-revived-id-workspace-failure-20260908.md`
for captured GUI/process evidence and the native reduction in progress.
Insiders Windows and both Stable expanded matrices still require full passes.
Repair details: `harness-workspace-lookup-20260908.md`.

Use `master-workflow-progress.md` and identity-checked run status for current
jobs; this file does not prove a process remains live. No newer personal
installation has been accepted by these partial results.

## Historical twenty-fix release gate — 2026-09-06

- Insiders integration: `integration/terminal-restoration-fixes-remote-layout-rewrite`
  at `84c146ee9630700601b2601f93623dac092172a5`.
- Stable integration: `stable/integration-terminal-restoration-fixes-remote-layout-rewrite`
  at `6129346e66b019488298d302166b9c32ed292259`.
- Installed Stable Linux executable SHA-256:
  `51ea8d7fb3795a03754b6518fb738d202fbb13185336de6719c4fd8b4ba984aa`.
- Installed Stable product metadata SHA-256:
  `95bc3f286dcc106c055dcc50fc5772cb57ff2a870560e5ca57652b4200f0063b`.
- Modified Terminal Sessions package: `terminal-sessions-native-first-0.22.1.vsix`
  (`6f880431a25978eb86550e7d8395ef7ef4c4323bc626388a6e8359e561627179`).

### Current Insiders matrix: PASS

- Local Linux: `~/vscode-matrix-insiders-local-remote-layout-rewrite-r3`.
- Linux GUI to Remote SSH: `~/vscode-matrix-insiders-linux-remote-layout-rewrite-r3`.
- Windows 11 GUI to Remote SSH: `~/vscode-matrix-insiders-windows-remote-layout-rewrite-r3`.

### Current Stable matrix: PASS

- Local Linux: `~/vscode-matrix-stable-local-remote-layout-rewrite-r1`.
- Linux GUI to Remote SSH: `~/vscode-matrix-stable-linux-remote-layout-rewrite-r2`.
- Windows 11 GUI to Remote SSH:
  `~/vscode-matrix-stable-windows-remote-layout-rewrite-r6`.

Each current Stable matrix passed all 17 GUI cases. The Windows run uses real
Windows mouse/keyboard input and includes the exact user workflow: create
persistent terminals, rename and place them in panel/editor areas, save or
reload/restart the workspace, and verify names, placement, process identity,
tmux attachment, and one-to-one restoration.

The permanent `code-stable-terminal-fix` installation now contains the exact
accepted Stable package. The prior installation is recoverable at
`~/.local/opt/vscode-stable-terminal-fix-1.135.0.previous-20260906T011352Z`.
Its persistent profile remains in `~/vscode-stable-terminal-fix-test`, with
Dark Modern, a large editor-title scrollbar, and Terminal Sessions 0.22.1.

The older validation records below are retained as historical evidence.

## Final thirteen-fix release gate

- Insiders integration commit:
  `1fc3d124b6fc026f422c03b71bdd36e3552e6836`
- Stable integration commit:
  `98915a270571915f6981c0dc6fd806d158e2f48e`
- Stable packaged workbench SHA-256:
  `49f1fba95f06711c5f14e1597c5dae9b452c29a80b31247786198f78e4b1fc5f`
- Terminal Sessions package: `terminal-sessions-native-first-0.22.1.vsix`

The comprehensive suite includes the packaged-server gate, all native focused
regressions, hard and graceful evolving layouts, three repeated mixed-ID
iterations, and hard and graceful modified-Terminal-Sessions cases.

### Insiders matrix: PASS

- Local Linux:
  `/home/vscode-patch-agent/vscode-matrix-insiders-local-thirteen-r3-20260903-205718`
- Linux client to Remote SSH on ArchSurface:
  `/home/vscode-patch-agent/vscode-matrix-insiders-linux-remote-thirteen-r13-20260903-220809`
- Windows 11 client to Remote SSH on ArchSurface:
  `/home/vscode-patch-agent/vscode-matrix-insiders-windows-remote-thirteen-r4-20260904-070211`

### Stable matrix: PASS

- Local Linux:
  `/home/vscode-patch-agent/vscode-matrix-stable-local-thirteen-r1-20260904`
- Linux client to Remote SSH on ArchSurface:
  `/home/vscode-patch-agent/vscode-matrix-stable-linux-remote-thirteen-r3-20260904`
- Windows 11 client to Remote SSH on ArchSurface:
  `/home/vscode-patch-agent/vscode-matrix-stable-windows-remote-thirteen-r1-20260904`

The permanent personal installation now points at the exact tested Stable
package. Its previous installation is preserved at
`/home/vscode-patch-agent/.local/opt/vscode-stable-terminal-fix-1.135.0.previous-20260904T-release-thirteen`.

## Current thirteen-fix Insiders candidate

- Integration commit: `1fc3d124b6fc026f422c03b71bdd36e3552e6836`
- Added regression branch: `test/terminal-topology-immediate-persistence`
- Added diagnosis branch: `diagnose/terminal-topology-immediate-persistence`
- Added independent fix branch: `fix/terminal-topology-immediate-persistence`
- Local Linux comprehensive matrix: PASS
  - `/home/vscode-patch-agent/vscode-matrix-insiders-local-thirteen-r3-20260903-205718`
- Linux client to Remote SSH comprehensive matrix: PASS
  - `/home/vscode-patch-agent/vscode-matrix-insiders-linux-remote-thirteen-r13-20260903-220809`
- Windows 11 client to Remote SSH comprehensive matrix: PASS
  - `/home/vscode-patch-agent/vscode-matrix-insiders-windows-remote-thirteen-r4-20260904-070211`

The Remote-SSH harness now puts its terminal-profile fixture in workspace
settings, because terminal profiles are machine-scoped and local user settings
do not configure the remote terminal backend. It also chooses the fixture
profile explicitly through the command palette. These changes eliminated
false failures where the harness created a plain remote login shell or missed
terminal creation entirely.

## Current twelve-fix Insiders candidate

- Integration commit: `be5a6c06753a4dbdc0e5dd17cb2c788a5f9768b3`
- Added regression branch: `test/terminal-dnd-panel-handoff`
- Added diagnosis branch: `diagnose/terminal-dnd-panel-handoff`
- Added independent fix branch: `fix/terminal-dnd-panel-handoff`
- Local Linux comprehensive matrix: PASS
  - `/home/vscode-patch-agent/vscode-matrix-insiders-local-twelve-20260903-111216`
- Linux client to Remote SSH comprehensive matrix: PASS
  - `/home/vscode-patch-agent/vscode-matrix-insiders-linux-remote-twelve-r3-20260903-114338`
- Windows 11 client to Remote SSH: pending because `10.73.42.212` is currently
  unreachable at the network layer (`No route to host`).

The harness now distinguishes rendered remote panel topology from the lagging
client-side copy of remote pty IDs, and separately verifies the expected number
of live tmux attachments. Three focused mixed-location Remote-SSH repetitions
also passed before the full matrix.

## Exact candidates

- Insiders integration commit: `4a8b268f563d8afdd9daf53686e54664a0e48603`
- Insiders source tree: `d5b094bcaf9fe705dea3c23b38a194f96918f7f5`
- Stable integration commit: `1c20d522ab6ea46b766ff232ce3684b6ad1b047f`
- Stable source tree: `de32e4a2108e0fbdc1ef7aebb60eb30cbf545888`
- Terminal Sessions integration commit: `ef8f4cd`
- Terminal Sessions VSIX: `terminal-sessions-native-first-0.22.1.vsix`
- VSIX SHA-256: `6f880431a25978eb86550e7d8395ef7ef4c4323bc626388a6e8359e561627179`

## Passing comprehensive runs

Each run includes the packaged-server gate, native process/title reattach,
missing-PTY editor fallback, seeded overlap arbitration, post-revival moves,
drag-and-drop movement, hard and graceful evolving layouts, three mixed-ID
iterations, and hard and graceful modified-Terminal-Sessions cases.

### Insiders

- Local Linux:
  - `/home/vscode-patch-agent/vscode-matrix-insiders-local-final4-20260903-041528`
  - `/home/vscode-patch-agent/vscode-matrix-insiders-local-soak2-20260903-061356`
- Linux client to Remote SSH on ArchSurface:
  - `/home/vscode-patch-agent/vscode-matrix-insiders-linux-remote-final3-20260903-042953`
  - `/home/vscode-patch-agent/vscode-matrix-insiders-linux-remote-soak2-20260903-062330`

### Stable

- Local Linux:
  - `/home/vscode-patch-agent/vscode-matrix-stable-local-ultimate-20260903-044336`
  - `/home/vscode-patch-agent/vscode-matrix-stable-local-soak2-20260903-054955`
- Linux client to Remote SSH on ArchSurface:
  - `/home/vscode-patch-agent/vscode-matrix-stable-linux-remote-final-atomic-20260903-050309`
  - `/home/vscode-patch-agent/vscode-matrix-stable-linux-remote-soak2-20260903-060027`

The Terminal Sessions source suite also passes 7/7 at `ef8f4cd`.

## Historical pending-gate note

The Windows gate was temporarily blocked by an unreachable earlier VM. A new
Windows test environment was configured, its SSH service stabilized, and both
the Insiders and Stable Windows matrices subsequently passed as recorded at
the top of this file.

The stress harness defect that accumulated one unmanaged SSH forwarding
connection per phase has been corrected. Windows phases now register the stop
hook, use explicit control sockets, reuse the controlled connection for launch
and state transfer, and close all forwarding masters even when cleanup partly
fails. These harness changes are syntax-checked and ShellCheck-clean and are
installed in `~/vscode-source-terminal-restore-test` on ArchSurface.

This historical blocker is resolved.
