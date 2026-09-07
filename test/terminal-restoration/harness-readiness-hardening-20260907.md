# Vibe coded robustness improvements for the terminal-restoration harness

Tooling branch: `tooling/terminal-restoration-harness` in the canonical
`/workspace/vscode_repo`, worktree `/home/dev/vscode-harness-runtime`.
The user explicitly requested these improvements after the reliability stop.

## Evidence and scope

The full Windows r2 run reconnected successfully at 22:16:30 and verified one
panel terminal through the first close/reopen. Its next reload began at
22:17:35 and stalled before the SSH extension logged its connection command.
The generic terminal assertion failed about 95 seconds later. We have not
established the cause of that resolver stall. The previous report's causal
claim and five-minute duration were incorrect and are corrected in the stop
report.

Identified harness weaknesses were independent readiness implementations,
renderer-generation-only checks after reload, repeated focus changes from
read-only probes, and missing automatic Windows logs at the failure boundary.

## Changes

- Native and Terminal Sessions launch paths share a bounded GUI readiness gate.
  It requires the actual `status.host` indicator to show the expected connected
  SSH host, plus a visible workbench. A title containing the host name or a
  README in a stale editor cannot pass the gate. Local checks use the same
  mechanism without requiring an SSH indicator.
- The hidden-client reload checkpoint additionally requires a new renderer
  generation and two consecutive ready observations in that generation.
  Terminal counts are not readiness prerequisites: losing a terminal must
  still fail the subsequent product assertion. Hidden Explorer/README controls
  do not prevent a connected workbench from becoming ready.
- A single monotonic 240-second deadline bounds readiness, with each observer
  subprocess bounded to ten seconds or the remaining deadline. No relaunch
  retry occurs. Intentional early-close test stimuli retain their bypass.
- Each gate records observations and transitions, reports progress every
  thirty seconds, and captures GUI text/screenshots on timeout. Disconnected
  remote state remains an unresolved connection failure; it is not automatically
  blamed on the harness or counted as terminal loss. Unavailable DevTools is
  reported separately as infrastructure failure.
- Read-only DevTools probes no longer issue `Page.bringToFront`. Windows test
  actions still use native mouse and keyboard input.
- Failed Windows runs collect bounded recent Remote SSH, renderer, extension
  host, and main-process log tails before cleaning up the test tasks. Credential
  lines are omitted. A failed collection preserves the original failure and
  writes its own error artifact.
- GUI smoke now covers four real reloads, four normal GUI closes and three
  reopens, with keyboard, mouse, file-opening and screenshot checks each cycle.

## Validation

Unit checks passed: 13 readiness cases, 32 runner cases, seven
Windows input cases, three local helper-cleanup cases, six Windows process-scope
cases, plus graceful-close (4), scoped-stop (6), and layout matching (9) checks.
Both GUI smoke runs passed all four reloads, four normal closes and three
reopens on their first attempt:

- Windows: `~/harness-readiness-windows-20260907-r1` (5c2e8e2 client/server).
- Local: `~/harness-readiness-local-20260907-r1` (explicit 6129346 baseline
  package, validating the local harness rather than the newer product).

Screenshots were inspected and copied into
`evidence/harness-readiness-20260907/` in the workspace.
The full Windows rerun at `~/harness-readiness-windows-full-20260907-r1`
passed smoke and eight scenarios, including all three reload/close/reopen
cycles of the previously failing hidden-client scenario. It then stopped in
`native-drag-location-race`: the tab-focus helper queried tab geometry once
immediately after remote connection. It found no target. The run remains a
failure, and its automatic Windows client-log capture succeeded.

The removed fixed startup sleep had also served as an implicit delay before
that helper. The correction is an explicit thirty-second input-target wait,
separate from connection readiness. It captures screenshots and observations
if the expected tab never appears. It cannot create a replacement terminal or
turn a missing tab into a passing product assertion.

A focused mode now runs named cases through the same frozen runner and smoke
gate; unknown cases fail and partial coverage never receives full acceptance.
Both focused runs passed drag-location restoration and the Terminal Sessions
exact GUI workflow (Save Workspace As, Reload Window, normal close/reopen):

- Windows: `~/harness-readiness-windows-focused-20260907-r1` (5c2e8e2).
- Local: `~/harness-readiness-local-focused-20260907-r1` (6129346 baseline).

The Windows panel-focus trace establishes the timing gap directly: SSH was
connected and `panelTab` was null at 0.09s and 1.18s; the actual tab appeared
at 2.27s, remained visible at 3.37s, and native mouse input plus the unchanged
topology/client-identity assertions passed. No terminal was created by the
readiness helper. Both runs report `mode=focused, acceptance_passed=false`.

Implementation commits: `9c799f47093`, `8e64ae933ac`, `7e064479626`.
Workspace evidence: `evidence/harness-readiness-20260907/`.
Canonical tests pass from the tooling worktree too, and live Windows log
collection was verified separately and on the real failed full run.

This hardening round had three Windows attempts: smoke pass, full interruption
after eight passing cases, and focused pass. Its full/focused cases comprise
ten successful executions and one failed execution. Local smoke and focused
qualification both passed. Earlier qualification and rerun failures remain
counted in the stop report; these numbers do not reset them.

The implementation and focused harness qualification are complete. No runner
is left active. A complete matrix on the final harness has not been rerun, and
the newer local 5c2e8e2 package remains unbuilt. Full product acceptance and a
significant reduction in overall harness failure frequency are not proven.

The original resolver stall did not recur in these successful checkpoints,
but its underlying cause is still unproven. The full run's later interruption
is additional evidence that general harness reliability is not established.
Smoke passes alone do not establish a lower harness failure rate or product
acceptance. Historical attempts remain counted in the reliability record.
