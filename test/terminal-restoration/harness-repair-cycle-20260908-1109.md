# Harness/source-fixture repair — 2026-09-08 11:09 UTC

Status: source-fixture repair qualified locally and on ArchSurface; product
acceptance remains paused for its separate gates. No GUI or build
was running when the trigger was assessed. Windows operatorr4 already finished
11:05:14, with controller and operator both confirmed gone11:05:22.

## Trigger and retained history

- Around10:50UTC: read-only diagnostic invoked nonexistent `cdp-driver.mjs`.
  Exit127 before GUI input. Existing configured driver is `cdp_driver.py`.
- 11:08:57UTC: new sparse test worktree created with `--no-checkout` had an
  empty index. Setting sparse patterns did not populate it. Committing one test
  consequently recorded deletion of upstream files in that new branch's tree.
  Invalid commit52b3eaa819e is retained as
  `evidence/missing-pty-gui-empty-index-20260908`; never merge or build it.
- 11:09UTC: corrective index initialization succeeded, but it removed the now
  empty test directory; the following copy/add failed because the directory
  was not recreated. This failed retry is counted, not erased by correction.

These are three actual harness/source-fixture attempts within30minutes; enter
the automatic repair loop. They are not product failures. Earlier retained
repair0948 history is unchanged. Ordinary missing-file inspection searches and
intentional unit-test REDs are not additional GUI/harness execution failures.

## Scope and correction

Only the newly created linked worktree and new local test branch were affected.
No user's existing source worktree, profile, running session or GitHub branch
was changed. The test source also exists in the workspace. Upstream objects
remain intact. Restoring the new worktree's index from the exact upstream base,
recreating the output directory, and checking the staged diff corrects it.

Qualification must cover creating an initialized sparse linked worktree from a
real temporary repository, preserving its upstream tree in the first test-only
commit, and refusing reused paths/branches. Add a reusable checked constructor
instead of repeating ad-hoc `--no-checkout` commands. Verify locally and on
ArchSurface; Windows GUI input/lifecycle binaries are unchanged by this repair.
Then resume the causal missing-PTY GUI regression automatically. The independent
test branch remains based directly on current Insiders1512d0c4bf14e.

## Qualification and resumption

`create_test_worktree.py` refuses reused paths/branches, initializes the index
and materializes sparse files from a pinned full commit, verifies exact tree
identity and clean status, then creates the empty test directory. Three real
temporary-Git-repository tests pass locally and on ArchSurface: negative
reproduction of the old empty-index mechanism, first-commit preservation of
upstream source objects, and reuse refusal. An intermediate implementation
failed the unit fixture because selected files were not materialized; this is
retained development RED, not an executed matrix or claimed qualification.

The corrected canonical test branch commit isf2a1a609956; its direct parent is
1512d0c4bf14ee644cf3e8617930beae20999e00 and the diff contains exactly one new
test file. The invalid original commit remains on the evidence branch above.
No GUI input/transport/lifecycle helper changed. Windows cannot and does not
create canonical Linux worktrees; affected-environment qualification is the
real Git fixture on this machine and ArchSurface. GUI regression qualification
will additionally run normal fresh smoke gates when resumed. Resume the causal
missing-PTY regression; retain all three failure timestamps across the repair.
