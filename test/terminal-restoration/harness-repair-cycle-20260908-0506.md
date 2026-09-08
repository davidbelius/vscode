# Harness repair cycle — third failure at 2026-09-08 05:06:56 UTC

The requested outermost loop entered automatic repair again. No product pass
or release gate follows from repairing this infrastructure.

| UTC | Failed attempt | Classification / evidence |
| --- | --- | --- |
| 04:53:24 | build-revival-workspace-linux-20260908-r1 | File-cache pressure after dependency staging; memory guard refused compilation. |
| Approximately 05:05 | Windows source-preparation registration | OpenSSH/cmd.exe rejected the oversized encoded command before execution: `The command line is too long.` |
| 05:06:56 | build-revival-workspace-linux-20260908-r2 | ASAR packaging failed after receiving dependency paths outside the new source tree. Third-failure trigger. |
| Approximately 05:11 | Long-command stdin transport qualification | Unexpected 30-second timeout; rejected implementation, not a successful qualification. |
| Approximately 05:15 | Full source-preparation registration with compressed transport | Payload still exceeded the explicit safe bound; rejected before SSH, no task created. |

Minute-only timestamps come from the tool transcript; those attempts did not
write remote receipts. These uncertainties cannot change the threshold here:
all three triggering attempts fall well within the same rolling 30 minutes.
The original historical ledger remains in `harness-repair-cycle-20260908-0420.md`.
Intentional failing unit fixtures and the successful deliberate remote throw
check are not additional failures. Qualification failures remain counted;
the cycle is not qualified merely because a new implementation exists.

## Diagnosis and changes

- Linux source checks had legitimately reused a symlinked root `node_modules`.
  Packaging cannot reuse that layout: the actual dependency enumerator returned
  1373 paths, 376 outside the new source tree. ASAR then failed in
  `Filesystem.searchNodeFromPath`/`insertDirectoryRecursive`. Source compilation
  succeeded before the packaging failure. Do not patch VS Code's ASAR code to
  accommodate this test setup.
- Preserve the source-check cache link as
  `src/node_modules.source-check-cache-link-20260908` and materialize the copied
  dependencies in the new source tree. The repaired live enumerator returned
  232 contained dependencies. The new package preflight checks physical roots
  and actual production-path containment; source-only checks still permit the
  shared cache. Record `package-dependencies.json` before compilation.
- Release cached pages only for explicitly identified inactive dependency
  files after staging. No files were deleted and the 10 GB cgroup limit was
  unchanged. Root-dependency staging fell to about 1.47 GB cgroup usage after
  this scoped cache release.
- PowerShell keeps its existing inline encoded-command path for small scripts.
  Larger scripts are compressed within that same encoding/quoting boundary;
  if still too large, reject locally with instructions to stage a `.ps1` file.
  Do not rely on stdin/EOF: that attempted design timed out in live Windows
  qualification and was discarded. Its sole remaining process, PID17224,
  creation2026-09-08T05:10:43.094Z, was identified by exact loader signature and
  creation time and then stopped; no other process was killed.
- The larger source-preparation operation now uses the reusable
  `prepare-cached-windows-source.ps1` and a checksummed input manifest, rather
  than embedding the whole script in a task-registration command. The helper
  stages source only; it does not launch VS Code, modify profiles or silently
  replace a running build. Existing baseline code/packages remain untouched.

## Qualification checkpoint

- 67 shared harness unit cases pass locally and on ArchSurface. The new
  long-command size fixture was red with the original implementation.
- Seven real-process lifecycle fixtures pass on ArchSurface.
- Live Windows long-command check passes with Unicode codepoint8721 preserved;
  a deliberate throw is propagated. Evidence:
  `~/harness-transport-qualification-20260908/result.json`.
- Live dependency containment passes in the materialized source; evidence:
  `~/harness-package-dependencies-qualification-20260908/result.json`.
- Local four-cycle GUI smoke passes05:15:41 on unchanged08c61. Evidence:
  `~/harness-package-repair-local-smoke-20260908-r1`.
- Windows source copy completed normally (Robocopy1, zero failed files).
  Its separate file-based preparation task has been started; verify its final
  receipt before building. Windows GUI smoke and the fresh Linux package
  qualification are still pending.

Linux r1/r2 logs and status receipts are copied to workspace `evidence/`.
Do not resume full product matrices or declare this cycle qualified until the
remaining affected checks complete. After qualification, resume automatically
with the same cd2813 Insiders candidate; preserve all retained failure history.

## Qualified and automatically resumed — 05:24:02 UTC

The Windows file-based preparation succeeded05:18:25.534Z with task result0
and matching canonical archive/changed-source hashes. Windows GUI smoke on
unchanged08c61 then passed05:24:02 (four reloads, native keyboard/mouse, four
normal closes and three reopens), `~/harness-package-repair-windows-smoke-20260908-r1`.
The new cd2813 Linux package passed05:24:00, including payload/commit validation,
`~/build-revival-workspace-linux-20260908-r3`. Both controllers and children
were verified gone. Materializing dependencies reduced final packaging from
the earlier failing six-minute phase to about26 seconds; full build4.72 minutes.

This qualifies the repair cycle and handles its trigger. Automatically resume
at matching server/Windows packaging and the new candidate's focused/full GUI
gates. Retain all timestamps, including qualification failures; any new failed
attempt is assessed against retained history. Neither the old08c61 GUI smoke
nor the new Linux package alone accepts cd2813 as a product fix. Metadata,
Stable composition, full matrices, fresh freestyle and personal handoff remain.
