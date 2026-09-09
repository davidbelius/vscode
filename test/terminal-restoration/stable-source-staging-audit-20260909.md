# Retained Stable source staging failure and recovery

September9, approximately09:10:52UTC (before the old-core rename timestamp
09:10:53; the first explicit clock observation was09:11:41): a read-only source
audit failed because the canonical Arch build mirror did not yet contain50fa.
That historical branch had been built using a different mirror. The next
separately issued command incorrectly continued into a recoverable core/out
rotation instead of stopping on the audit error. No package build was started
at that point, and no old source/output was deleted or overwritten.

This counts as one actual setup/orchestration failure, taking September9 to
14 failed harness attempts/3 formal repair activations. It is isolated within
30minutes; the known Stable pseudoterminal product failures are separate.
The original failure was a missing tree object, not the old mismatched-index
comparison mechanism. Future dependent mutations must share a guarded command
with their prerequisite, or explicitly stop when its returned exit code is
nonzero. A later passing check does not erase the failed attempt.

Recovery: pushed the canonical50fa branch into the actual build mirror, then
verified every tracked file in the preserved `core-backups/50fa-src` against
50fa's src tree using a separate temporary index. The only extra file was the
generated `vs/base/browser/ui/codicons/codicon/codicon.ttf`, retained with the
backup. This is not a whole-tree pristine assertion. The old compiled output
is retained as `core-backups/50fa-out`.

The replacement core was copied from the separately source-tested84b23ed
archive tree. The ordinary validator then passed for src, root metadata and
lockfiles, build package inputs and Electron checksum. The canonical diff
also confirms no build/extension/dependency changes between50fa and84b23ed.
Only after these recovery checks passed was the guarded package runner started
at09:12:11UTC, with an explicit4096MiB heap and adequate planning headroom.
The desktop package completed09:15:38 and passed output identity checks.

Exact source root:
`~/src/vscode-stable-complete-current-server/src`.
Recovery parent:
`~/src/vscode-stable-complete-current-server/core-backups`.
No personal installation, profile, server installation or source branch was
replaced by this staging operation. Existing server packaging output remains50fa.
