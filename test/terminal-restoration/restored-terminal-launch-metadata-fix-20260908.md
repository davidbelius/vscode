# Original launch metadata after successful terminal reattachment

Vibe coded bug fix for an apparent VS Code bug. Insiders-only candidate;
not yet GUI-accepted, backported, or installed for personal use.

Independent branch: `fix/restored-terminal-launch-metadata-current`, direct
upstream base1512d0c4bf14ee644cf3e8617930beae20999e00.
Production fix commit: `48c8f985e1132fd2ab7a42e97052a6ed185a8f05`.
Regression branch: `test/restored-terminal-relaunch-profile-current`.
Diagnosis branch: `diagnose/restored-terminal-relaunch-profile-current`.

See the accompanying regression and diagnosis notes for GUI screenshots,
the complete action sequence and both upstream issue/PR research gates.
Diagnosis notes describe the pre-fix investigation, not current fix status.

## Change

- Native TerminalProcess answers the existing ResolvedShellLaunchConfig
  property with its original launch configuration rather than shellType.
- Successful attachment refreshes that property over the existing local or
  remote channel and publishes it before starting/replaying the attached PTY.
  The healthy process is not recreated. URI-valued cwd is revived across IPC.
- TerminalInstance adopts the command and environment policy without changing
  the user's name, icon or color. Existing process ownership/layout fixes remain
  independent; no new Terminal Sessions dependency is introduced.
- Disposal during the metadata request cannot start/publish the old process.
  Unavailable legacy metadata does not tear down an otherwise valid attachment;
  this compatibility path is not a substitute for matching-server acceptance.

This corrects the successful-attachment path. The previously implemented
missing-PTY fallback fixes remain separate and still require their own tests.

## Source evidence

Unmodified-upstream production code plus tests at8f69ea88c04:
`~/source-restored-terminal-relaunch-red-20260908-r5`, completed07:22:13 UTC.
Compilation/layers/transpilation pass; 1197 Electron tests pass, 15 pending,
four new assertions fail: backend property, local/remote consumer transfer,
and environment-policy adoption without changing a renamed tab.

Independent fix48c8f985e11:
`~/source-restored-terminal-launch-metadata-fix-20260908-r1`, completed07:27:06.
Compilation, layers, transpilation, 1208 Electron tests (15 pending) and
10 desktop-storage tests PASS. Added controls cover four unavailable-metadata
responses, ordinary new-process creation, metadata/start ordering with URI cwd,
and disposal during the request. No harness/cleanup failure; controller/child
identities verified gone. Workspace evidence contains both complete run logs.

These are Terminal Sessions-free source checks. The native panel-only
Reload→Relaunch and original editor round trip now pass on local and
Windows→SSH. Remaining gates include comprehensive tests in both lanes, Stable
backport/full matrices, fresh Windows freestyle, and exact personal handoff.
Linux→SSH remains SKIPPED (user-disabled). The missing-PTY coverage audit and
Stable-only readiness-guard composition audit remain OPEN.

## Integration/package checkpoint

Integration `f884968bbeeffc1c7bc850ff14c5b2d1a0393ce7` retains cd2813 and the
independent fix48c8. Source validation passed07:33:46:1256 Electron tests,
15pending,11 storage tests plus compilation/layers/transpilation.
Linux desktop packaging passed07:50:04
(`~/build-launch-metadata-linux-20260908-r3`); matching server packaging
passed07:54:35 (`~/build-launch-metadata-server-20260908-r1`). Both have exact
product/runtime hash receipts in workspace evidence. The matching isolated
server is installed with verified Terminal Sessions0.22.2; native GUI cases
disable the extension.

New local GUI smoke passed07:57:10. All three focused native cases passed
07:59:44 under `~/launch-metadata-focused-local-20260908-r1`; controller/child
are gone. Final panel/editor screenshots are inspected. The panel client PID
changes1365069→1365682 in the same exact tmux session after Relaunch, so this
was not merely an unchanged count after a no-op. No full-matrix acceptance
or Stable backport is claimed.

Windows GUI smoke and all three focused native cases subsequently passed at
08:40:24 in `~/launch-metadata-focused-windows-20260908-r1`. Controller1390257
and its child are gone. Final screenshots were inspected: one panel named
`a` after panel Relaunch; one editor named `a` after editor Relaunch, connected
to ArchSurface. Exact session/client assertions passed. Full evidence was
copied to the workspace, excluding profiles/extensions retained on Arch.
The full local matrix started08:42UTC; do not treat the focused passes as full
acceptance. The missing-PTY path is separately tracked in
`missing-pty-gui-coverage-audit-20260908.md`.

Windows cache copy passed07:56:03UTC with zero failed files; source preparation
passed08:01:35 with matching canonical archive and six changed-file hashes.
Build task `VSCodeRestoration-Build-f88496-20260908-r1` started08:03:40.
Check its actual task/CIM/result before assuming it remains live.

The archive checkout has an initialized Git repository without a synthetic
HEAD. `build/next/index.ts` calls `readISODate`, whose fallback
`build/lib/date.ts:getGitCommitDate` runs `git log -1 --format=%cI HEAD` and
catches failure, using the current ISO date. This explains the observed stderr
warning; Node continued bundling and its output-byte counter increased.
The source identity separately comes from the pinned40-character
BUILD_SOURCEVERSION via build/lib/getVersion.ts. Final product/payload checks
are still mandatory; this explanation alone does not accept the build.

Windows buildr1 subsequently PASSED08:20:57.4685859UTC, taskresult0 and no
remaining Node build child. Test-package metadata prepared08:22:20.0213450UTC:
version1.138.0, main`./out/main.js`, commitf884. Original unbranded metadata
and the pre-updater-change product are retained. The source-built Electron
versioned updater is disabled; matching official VSDA copied into this isolated
package only. Hashes are in test-package-ready.json under workspace evidence:
main401689945123…, workbench935cea1dda86…, extension-hostcddea6401018…,
product4c3110dcf2bf…. Full hashes/receipts, logs and source readiness are kept in
`evidence/build-launch-metadata-windows-20260908-r1-evidence`.
Windows GUI gates remain pending; package readiness does not pass them.
