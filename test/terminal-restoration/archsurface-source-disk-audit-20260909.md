# ArchSurface source/build disk audit — September 9, 2026

Read-only audit completed at approximately 11:53 UTC, prompted by the user's
189 GiB source-directory inventory. **Nothing was deleted by this audit.**

`du -x -B1 --max-depth=1 /home/vscode-patch-agent/src` reports
202,938,531,840 bytes (189.0 GiB). The filesystem has roughly 9.7 GiB free.
Directory sizes include generated files, dependencies, packages and archives;
they are not measurements of unique source-code history.

Largest examined roots, with measured allocated bytes:

- `vscode-hidden-client-integration-work`: 23,736,856,576 bytes (22.1 GiB).
  Its source/build subtree is about 9.2 GiB; multiple old desktop packages
  account for much of the remainder. Its linked Git worktree is at 08553e67;
  that commit exists in the canonical workspace repository. A generated
  Copilot package manifest is modified. Current manifests reference this root
  only for older scenarios; check actual links/processes before removing caches.
- `vscode-stable-paired-revival-current-r2`: 22,559,498,240 bytes (21.0 GiB).
  About 10 GiB is beneath `src`, plus several historical desktop/server outputs.
  Its `.git` has no HEAD; this is not proof that its archive-source files are
  disposable. Preserve source provenance before removing a whole tree.
- `vscode-full-integration-current`: 14,529,830,912 bytes (13.5 GiB).
  About 8.7 GiB is beneath `src`, plus a 2.8 GiB desktop and 2.2 GiB server.
  **Preservation prerequisite:** its Git HEAD is
  `a20fd0e84f6fc460a87f81df57163ca98ae24c6a`, which the canonical repository's
  object lookup did not find. It also has a modified `src/vs/platform/terminal/node/ptyService.ts`.
  Preserve/import that history and diff before any whole-tree removal.
- `vscode-restored-terminal-relaunch-test`: 15,555,776,512 bytes (14.5 GiB).
  **Keep for now:** supplies the current e2db Insiders desktop/server and the
  explicit shared dependencies/typings used by current acknowledgement source
  checks. A past experiment's directory name does not establish obsolescence.

The first three roots total 60,826,185,728 bytes (56.6 GiB), not all immediately
deletable. Their generated root dependencies alone are about 2.2/2.8/2.2 GiB,
and each has about 3.9 GiB under `extensions`. The latter includes real source
as well as dependencies: **never delete the entire `extensions` directory on
the assumption that it is all generated.** Their `out`, `out-vscode`, `.build`
and obsolete packaged outputs add substantial further reclaimable candidates.

The mirror's `git worktree list` reports its main checkout and three linked
worktrees, not 90 linked worktrees. Other `src` entries include independent
clones, archive-based source trees and package roots; inspect their provenance
individually instead of equating directory count with branch count.

## Proposed cleanup scope

There should be **tens of GiB** reclaimable. This is a supported estimate,
not a verified deletion manifest or a claim that every byte of the three roots
can be removed immediately.

1. Keep canonical Git branches, unique/uncommitted source, logs, failed-case
   evidence and the user's installations/profiles. Preserve the unknown old
   commit and its source diff before whole-tree deletion.
2. Keep current Insiders/Stable dependency donors, matching Electron/typings,
   IPC transport donors, current candidate packages, and required rollback or
   unresolved failing controls. Check manifests, actual symlinks and scoped
   processes; historical script references are not current ownership by themselves.
3. Remove unused generated caches/dependencies and obsolete build outputs
   first. Retain required historical packages as verified recovery archives;
   do not accumulate a full runnable copy of every completed experiment.
4. Record exact targets and recovery/reinstallation requirements. No broad
   recursive `src` or whole-`extensions` removal. Repeat resource checks before
   continuing builds; this audit did not change the 10 GiB memory limit.

TERRA-004 source checks completed successfully at 11:50:21 before the audit's
process check. No test/build controller was live in the checked process list;
the read-only `du` jobs were subsequently observed complete. An inactive
dependency donor can still be required for the very next gate.
