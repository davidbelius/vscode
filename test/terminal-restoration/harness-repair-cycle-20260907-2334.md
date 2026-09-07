# Vibe coded harness repair cycle — 2026-09-07 23:34 UTC

The automatic outer loop triggered on the third actual failure within a
rolling 30-minute window:

1. 23:12:09 UTC: Stable source fixture failures, run
   `~/master-source-stable-20260907-r1`.
2. 23:26:55 UTC: the source runner used web Chromium for desktop shutdown
   regressions, run `~/master-source-insiders-20260907-r1`.
3. Approximately 23:34 UTC: extension setup assumed `bin/code-server` in the
   Insiders package; its declared CLI is `bin/code-server-insiders` (an internal
   symlink to `code-server-oss`). The command failed before installing 0.22.2.
   Previous 0.22.1 was already moved to the recoverable directory
   `~/.vscode-server-oss-paired-revival-current/extension-backups-20260907-2334`.

The Windows full run `~/master-complete-windows-20260907-r1` was deliberately
interrupted and scoped cleanup completed. Its controller and scenario are
gone; `acceptance_passed=false`. Eleven cases passed before interruption;
`native-hard-evolving` was in progress. This is not an acceptance pass or a
product regression. The Stable source retry completed before its stop request,
which correctly refused to signal a dead/reused PID.

## Repairs and evidence

- Desktop Electron source validation now passes on Insiders 08c61b7 at
  `~/master-source-insiders-20260907-r2`: 1,244 tests, 15 pending, plus the
  explicit storage gate. The source-runtime boundary check was red before the
  runner correction and green afterward.
- Test-only Stable branch `test/stable-complete-fixture-compatibility`
  (ce33698d5649d1679d20d6b042fe6c0e89fe645a) backports existing Insiders fixture
  fields and adjusts the separate Stable layout-publication assertion without
  weakening it. At `~/master-source-stable-20260907-r2`, compilation, layers,
  transpilation, 1,213 Electron tests (15 pending) and 11 storage tests pass.
  A diff audit confirms only tests/documentation differ from package 5c2e8e2.
- The shared server CLI resolver reads `serverApplicationName` from product
  metadata, checks executability and rejects traversal/external symlinks.
  Preflight and build-output verification use it; a small reusable CLI permits
  checking this boundary before any installation mutation. The exact Insiders
  fixture failed against the old hard-coded build check. All 46 shared-runtime
  tests pass after repair in the workspace; ArchSurface and GUI smoke
  qualification follow.

Retain the timestamps after qualification; do not wait to age out or erase the
trigger. Resume automatically after repair qualification, and rerun the
interrupted Windows matrix. Local full 27/27 at
`~/master-complete-local-20260907-r1` remains evidence for the unchanged 5c2e8e2
runtime and VSIX; source/CLI validation changes do not alter its frozen GUI
inputs. Insiders package requalification and fresh Windows freestyle remain.

