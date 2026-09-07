# Vibe coded harness lifecycle hardening — 2026-09-07

This repair cycle follows the three failures preserved in
`harness-stop-window-20260907-2146.md`. The current outer loop authorizes
automatic qualification and resumption; the failure history is not reset.

## Cause and repair

- Missing pinned desktop: preflight now reports the exact missing package
  paths and the supported build task. The build runner verifies actual core
  inputs against the pinned repository commit and validates expected package
  entry points and product identity after gulp succeeds. Its receipt records
  the scope and output hashes, not a claim of whole-tree reproducibility.
- Optional Stable quality: both local and Windows identity checks accept
  absent/null quality only for Stable, while preserving raw quality evidence
  and exact commit checks. Insiders and malformed quality values still fail.
- Launch/PID-file race: `--detach` owns a sibling controller log and waits for
  the child runner's identity-checked preflight receipt. It never races the
  child by creating an external PID file in the child's not-yet-created root.
- SIGTERM orphaning: controller signals enter scoped cleanup and record a
  terminal interrupted outcome. Per-stage ownership markers plus pidfds find
  descendants across process-group changes. Generic cleanup excludes shared
  tmux servers and their descendants; existing exact-session scenario cleanup
  remains responsible for tmux. Windows attempts its scoped stop and both
  task cleanups, retaining errors instead of allowing a failed stop to skip
  the other cleanup steps.

## Verification checkpoint

- 38 shared-runtime tests passed in the workspace and canonical tooling tree.
- 6 real-process lifecycle tests passed in the workspace, with ResourceWarning
  promoted to errors. These exercise initial setup failure, duplicate run
  roots, verified detach/stop, stale PID refusal, startup timeout, repeated
  SIGTERM with a TERM-ignoring detached descendant, preservation of unrelated
  processes, and the shared-daemon exclusion boundary. The daemon exclusion
  fixture uses a Linux process named like tmux; it is not a real tmux test.
- The original SIGTERM regression was red before lifecycle handling: the
  controller exited by signal with no final interruption/descendant cleanup.
  The new implementation exits 143 after recording interruption and retiring
  its owned descendant.
- Intentional injected failures do not enter the rolling reliability count.
- ArchSurface checks, local and Windows GUI smoke qualification, full product
  matrices and the fresh freestyle gate remain pending. No personal build or
  profile has been changed by this repair.

## Qualification and acceptance-input audit — 22:33 UTC

The 38 runtime and 6 lifecycle checks also passed on ArchSurface. Native GUI
smoke passed first attempt on both lanes with matching 5c2e8e2 packages:

- `~/harness-lifecycle-local-20260907-r1` (69.8 seconds).
- `~/harness-lifecycle-windows-20260907-r1` (134.0 seconds).

Each completed four reloads, four normal GUI closes and three reopens;
screenshots were inspected and copied under `evidence/harness-lifecycle-20260907`.
Both controllers were verified terminal with no live scenario child. These
qualify the lifecycle repair, not the product's full restoration acceptance.

The acceptance-input audit found two omissions before resuming a full matrix:

- The marker-only VSIX had dropped the accepted allocation and live-tracking
  fixes. Extension integration `d126675ff9cf2093199006855fc3106a842f9638`
  combines both accepted branches, passes compilation and nine unit tests,
  and produces candidate 0.22.2. Its VSIX SHA-256 is
  `9e3cdfe008350a9b8c3e00243016a3fa7382a2cfb815ba01aeb5a576e0883b0c`.
- The shared runner did not configure the packaged-server gate, and the old
  probe never selected its persistent-profile payload assertion. Full mode
  now requires the explicit probe; both ordinary and persistent creation run.

The newly enabled two-request profile probe first failed with an unhandled
idle-disposal cancellation in its raw Node IPC caller (observed about 22:27
UTC; one real harness failure, not an expected injected failure). The caller
had no process-data subscription, unlike a real terminal consumer. Retaining
that subscription for the transaction fixes the cancellation without changing
VS Code, disabling rejection handling, or changing any payload assertion.
Both packaged-server checks then passed against the installed 5c2e8e2 server.
The compiled IPC caller comes from the earlier same-Stable-base build;
`git diff 6129346..5c2e8e2 -- src/vs/base/parts/ipc` is empty. Its code is
transport, not candidate production behavior. Full-mode preflight records its
module hashes separately. The shared-runtime suite now has 39 passing tests.

The prior three-failure trigger is handled, with original timestamps retained.
The additional probe failure remains in the rolling history. No new product
defect is established. Full matrices on the complete extension candidate and
fresh freestyle are still required; no personal installation was replaced.

## Cross-release preflight audit — 22:47 UTC

The Stable local full matrix is now running from its immutable snapshot with
0.22.2; its first ten gates passed. While it ran, read-only audit of the
existing Insiders artifacts found two assumptions to correct before the next
build/test launch:

- Upstream `build/gulpfile.vscode.ts::packageTask` copies `quality` from the
  OSS source product JSON, not `VSCODE_QUALITY`. Thus absence does not uniquely
  mean Stable: the known 08553 Insiders Linux package also omits it. Preflight
  now additionally requires the exact version from the pinned commit's
  package JSON, allowing missing branding only with that provenance on
  Insiders. Explicitly wrong quality, wrong commit or wrong version still
  fails. No product metadata or source is rewritten to satisfy the check.
- Archive validation borrowed the mirror's current Git index. An isolated
  real-Git regression was red when the archive's pinned commit tracked a file
  missing from the mirror's checked-out branch. Validation now uses a temporary
  index loaded from the pinned commit, leaving the mirror/index unchanged.
  The same regression and the complete 41-case runtime suite pass.

These are audit findings and intentional regression injections, not failed
matrix attempts. The live Stable snapshot remains unchanged. Before another
lane starts, stage the new preflight and independently revalidate the Stable
artifact identity. The new Insiders manifest pins 08c61 client/server and
the complete VSIX; its Windows package/server exist, but its Linux package
still identifies 08553 and needs rebuilding at the exact pinned commit.
The production inputs of 08553 and 08c61 are identical; only tests/harness
changed, so the existing Insiders dependency lockfiles remain appropriate.
