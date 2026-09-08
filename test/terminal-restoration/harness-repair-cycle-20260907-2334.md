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

## Qualification and automatic resumption

The 46 runtime tests passed on ArchSurface. The resolver identified both real
server CLIs, the Insiders server installed VSIX 0.22.2 successfully, and fresh
Windows Insiders GUI smoke passed at 23:41:17 UTC:
`~/harness-cli-insiders-windows-20260907-r1` (134.9 seconds, four reloads,
four normal closes and three reopens). This handled the trigger without
erasing its history. The full Insiders Windows matrix and the matching Linux
package build then started automatically.

## Next trigger — 23:42:29 UTC

The package build `~/master-package-insiders-20260907-r1` exited at 23:42:29
because the clean build environment omitted `VSCODE_PUBLISH_COUNTER`.
The pinned Copilot build requires a decimal counter in 0–99 only for
prerelease quality. Stable therefore did not exercise this requirement.
The retained 23:26:55 and approximately 23:34 failures plus this attempt
triggered another repair. Full Insiders Windows r1 was stopped, with scoped
cleanup complete at 23:44:34; it is interrupted, not accepted.

The build environment now reserves counter zero for private, unpublished
Insiders packages, removes inherited release/Electron settings and records
allowlisted build metadata. Stable does not receive a prerelease counter.
All 47 runtime tests pass on both hosts, including the new release-environment
check. The other environment requirements in the pinned Copilot build and
its SDK/ripgrep source directories were inspected. Package r2 is the actual
repair qualification; remain in repair until it succeeds. Preserve the old
Linux package backup and all failed runs. Do not reset the rolling history.

Package r2 subsequently passed at 23:52:23 UTC (342.2 seconds). Its receipt
under `evidence/source-validation-20260907/insiders-build-output.json` verifies
the rebuilt Linux desktop at 08c61b7872fd56d98df0270a41294b6c0eea22a4.
The workflow resumed automatically with a fresh Insiders local matrix.
That run later stopped at 00:07:34 UTC on a separate, proven cross-run tmux
namespace contamination. See `harness-session-isolation-20260908.md` for
original failure accounting and repair qualification; it does not invalidate
the successful package build or erase this cycle's failure history.
