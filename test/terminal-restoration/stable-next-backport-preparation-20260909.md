# Pending Stable backport preparation — September9, 2026

This began as read-only preparation while the27-fix Insiders Windows full GUI
matrix runs. The unchanged Windows cache copy below is now also running; it
is not a Stable branch, a backport, or acceptance of a new Stable build.
Do not implement either pending backport before both enabled Insiders full
matrices pass. The local34-check integration gate passed07:02:06UTC; the
Windows counterpart passed08:33:33UTC in
`cursor-tab-list-integration-full-windows-20260909-r1`, with final cleanup and
both original processes gone. Reverified08:42UTC. The Insiders gate now permits
the two independent Stable backports; none of the later gates is waived.

## Source history to retain

- Raw Stable base: `08d4889f9ec4a1685d257b9b95de036c8e1ce1e5` (1.135.0).
- Last complete Stable inner-matrix combination:
  `50faeb0d141850041688e5fc8f8f97bc05938517`.
- Pending independent contributed-profile acknowledgement/identity fix:
  Insiders `8241f4027d6d00e2f5b7886b8276c24d9fe9160d`.
- Pending independent terminal-list transient-resize fix:
  Insiders `bea1e03ff38b1e09c1869432e83aac9bdc0a88b2`.

Create each Stable fix branch in the canonical `/workspace/vscode_repo`, based
directly on raw Stable and containing only that issue's tests/docs and faithful
backport. Keep diagnosis logging out. Combine both with50fa on a separate new
Stable integration branch. Do not restore the rejected ordinary-readiness
experiments from older integration branches. Source, matched packages, focused
GUI checks and all34 full checks in both enabled lanes remain mandatory, then
fresh Windows freestyle and exact personal installation/rollback tests.

## Existing Linux Stable cache, inspected07:11UTC

Build source candidate:
`/home/vscode-patch-agent/src/vscode-stable-complete-current-server/src`.
This is an archive source tree with synthetic Git HEAD0246ad523261 and mostly
untracked source files, not a branch worktree to reset or clean. Prior source
receipts attest the checked core/build inputs to50fa; the actual new source
must be revalidated by the shared runner against its new canonical commit.

Its root/build/remote dependency roots are materialized directories. All three
lockfile hashes match canonical50fa exactly:

| Input | SHA256 |
| --- | --- |
| `package-lock.json` | `5f59aef714d318eae5e18a3de9c76c1383f9dbf5426a15a48212b1a2d70ecab4` |
| `build/package-lock.json` | `c90314c25c6ed5583637cab6c686b89fe214e8b0590ff9cb0e954903fe175e36` |
| `remote/package-lock.json` | `6055a6e5e1f053bf4a92f8ed18241d5af238a7a2c0ab4013c9cd300f71472d49` |

The `.npmrc` targets Electron42.8.1. Matching bare Electron remains at
`/home/vscode-patch-agent/src/vscode-stable-remote-layout-rewrite-build/.build/electron/code-oss`;
its version file says42.8.1 and executable SHA256 is
`51ea8d7fb3795a03754b6518fb738d202fbb13185336de6719c4fd8b4ba984aa`.
Do not substitute the42.10.0 Insiders binary.

The Stable archive source already has `.build/typings/electron.d.ts`, SHA256
`382aaaf4ffae549fb2a105f274c12900f64b9611ce5b795adb4b130334a79456`.
Pass an explicit matching donor to the shared source runner when creating a
different source tree; there is no typings file in the bare-Electron donor.
Recheck the source checksum contract before copying declarations.

The source tree is about11GiB; its parent also holds the current50fa desktop
(1.6GiB) and server packaging output(811MiB). Preserve those controls before
packaging replaces an output. ArchSurface currently has about2.4GiB available;
avoid duplicating the entire dependency cache. Validate/declare exact inactive
donors, use scoped cache advice and the read-only heap plan, and respect the
hard10GiB account limit. All current Insiders sources/outputs and the active
Windows matrix must remain untouched.

## Unchanged Windows integration cache copy — started07:45:12UTC

Update08:10UTC: this copy FAILED at08:04:47 with Robocopy9 (two failed
directories, all263375 files copied). It is not a usable qualified cache yet.
No blind retry was started. See`harness-windows-cache-directories-20260909.md`
for the retained result and the separately tracked read-only investigation.

Update08:26UTC: the two broken relocated junctions were repaired after an actual
Windows regression fixture passed. Corrected copy task
`VSCodeRestoration-Prepare-Stable27-20260909-r2` passed08:24:23, zero failed
files/directories. Use r2 in a new source-preparation manifest. This remains
an unchanged50fa cache, not a new Stable backport or build; the full Insiders
Windows gate is still running.

Task `VSCodeRestoration-Prepare-Stable27-20260909-r1` copies only the existing
50fa source/dependency cache from `%LOCALAPPDATA%/vscode-stable-verified-backports-current/src`
to the new `%LOCALAPPDATA%/vscode-stable-terminal-tab-list-integration/src`.
The source build-ready receipt and three lockfile hashes match canonical50fa.
Destination/task/log were absent before creation. No source overlay, new Stable
branch, compilation or packaging is authorized by this copy.

The shared `copy-windows-build-cache.ps1` has SHA256
`49cb99c55325bca962f9c64cd0e837c98a7cdc39f7b9c9ecc590c24a7186cf86`;
the S4U task wrapper has SHA256
`47345f78aead2c2e4150502f1fb5ac499dd48692196bbd43a445e99ea08dd8b1`.
Both VM copies matched before dispatch. Absolute root-output exclusions retain
installed dependency runtime folders. The copy uses Session0 and does not own
or focus the interactive GUI desktop.

At07:59UTC the task was Running and the original Robocopy process10376,
parent18352, was live in Session0 with creation epoch1788939913371 and about
4.2GB transferred. Its quiet log is not a stopped-task signal. Observe this
same task with `query-windows-build-task.ps1`; do not launch another copy.
Log: `C:/Users/agentuser.DESKTOP-V977O7C/Downloads/stable27-cache-copy-20260909-r1.log`.
Completion is not yet established. After the Insiders gates pass, source
preparation must use the exact new canonical archive/manifest and verify the
changed files. This integration cache is not a clean raw-Stable independent
source tree: merely overlaying an independent archive could leave baseline
files that are absent from that archive. Resolve and verify such differences
explicitly before qualifying an independent candidate.

## Personal handoff remains separate

The current permanent Windows launcher and thirteen-fix installer are historical
and do not install this candidate. See `personal-handoff-audit-20260908.md`:
complete client/main/server payloads, pinned extensions, preserved JSONC settings
and workspace storage, update-while-open staging, recoverable activation and
rollback, and actual permanent-command GUI tests must be qualified. Do not
publish new install commands or replace a user's installation on the strength
of an isolated matrix pass alone.
