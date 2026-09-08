# Source-test checkout repair — 2026-09-08 14:30 UTC

An actual source-worktree preparation command failed at approximately14:30:
`git sparse-checkout add --no-cone ...` rejected the set-only option. The
new test branch/index and four copied untracked GUI-control files were unchanged.
The constructor had already initialized the correct non-cone sparse mode.
This is a harness/source-fixture invocation failure, not a product failure.

Retained failures around14:04,14:12 and14:30 are inside30minutes. The14:04
repair qualified14:23:16, but its timestamps were not erased. This new failure
therefore enters the automatic frequency-triggered repair loop. The failed
Stable GUI control had already been preserved and finished14:29:58; no matrix,
operator or heavy build was running when repair began.

`create_test_worktree.py::add_test_sources` now provides the checked operation:
it requires a test branch in initialized non-cone mode, accepts explicit
source-test paths, inherits the existing mode with `add --stdin`, and verifies
that the index and existing tracked/untracked changes are unchanged. It does
not reset a reused worktree. Five real temporary-Git tests pass here and on
ArchSurface, including reproduction of the unsupported option and preservation
of an already-copied untracked control. Broad/traversing paths are refused.

The actual canonical test worktree was then materialized successfully with
the helper, retaining the exact source tree and existing control files. This
source-only repair qualifies; Windows GUI input/lifecycle code did not change
and requires no new adapter qualification. Subsequent GUI runs retain their
normal fresh smoke gate. Preserve all prior history and resume automatically
with the Stable native regression/diagnosis work. No product source, personal
installation, original worktree or GitHub branch was changed.
