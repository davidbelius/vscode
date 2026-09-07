# Vibe coded source-validation harness corrections — 2026-09-07

This is test infrastructure work, not an additional VS Code product fix.
The automatic harness-improvement outer loop in `AGENT.md` applies. Preserve
the failed runs; neither an exception nor a later retry is an acceptance pass.

## Failed attempts and diagnosis

- **23:12:09 UTC**, Stable source run
  `~/master-source-stable-20260907-r1`: compilation, layers and transpilation
  passed; web Chromium reported 777 passing, 6 pending and 5 failing tests.
  The complete Stable integration omitted existing Insiders test-fixture
  compatibility changes: an editor mock needs `processReady`, three terminal
  group mocks need `instances`, and the shutdown backend needs `whenReady`.
  The shutdown assertion must also account for Stable's intentional layout
  publication immediately before its process snapshot, without accepting
  subsequent disposal-driven layout overwrites. Qualification is pending.
- **23:26:55 UTC**, Insiders source run
  `~/master-source-insiders-20260907-r1`: compilation, layers and transpilation
  passed; web Chromium reported 802 passing, 6 pending and 2 failing tests.
  Both failing tests enter the native shutdown lifecycle. `TerminalService`
  intentionally bypasses revival in `_onBeforeShutdown` when `isWeb` is true.
  The new runner chose the wrong runtime; older qualification used desktop
  Electron. Do not alter product shutdown behavior to satisfy a web-only run
  of these desktop regressions.

These are two failed harness attempts in the rolling window, not seven
failures for individual assertions. The second cause is established; the
Stable fixture diagnosis must still be verified by a corrected run. No third
actual failure has been established at this checkpoint. The expected unit-test
red used to validate the runner correction is deliberate and is not counted.

## Repair and qualification

The shared source runner now uses the repository's desktop Electron unit
runner for the complete terminal/storage/extensions glob. It still verifies
Electron's exact source-target version and still runs compilation, layer
checks, transpilation and the explicit Electron storage regression. No
product assertion is removed or disabled. The harness boundary test fails
before this change and all 42 runtime tests pass afterward, both locally and
on ArchSurface.

Insiders qualification is running at
`~/master-source-insiders-20260907-r2`; use its final receipt, not this prose,
to determine the outcome. Stable test-only backports follow Insiders
qualification. The full Stable Windows GUI matrix remains frozen and is
unaffected by this source-runner correction. The source gate is supplemental
to, and cannot replace, native GUI regression/stress or freestyle acceptance.

