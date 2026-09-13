# Pending independent Stable disposal package controls

Read-only preparation during TERRA-025; no build or source mutation started.
Wait for both expanded35-check Insiders integration lanes before advancing
these Stable gates. Source RED and independent upstream source GREEN already
exist; this adds real GUI coverage, not a competing fix.

## Exact candidates

- Raw-production Stable control:2e3cb7a02770a66c47af9a9b1d67fbd4b6025461,
  isolated test branch based on08d4889. It adds the unchanged upstream source
  regression but no production fix.
- Independent faithful upstream backport:c107dba2e6cd7f1204941df141dd28bf0c0b81c7.
  Canonical comparison between these two revisions changes exactly one core
  production file:src/vs/workbench/api/common/extHostTerminalService.ts.
  No build, extension, root metadata or lockfile change.
- Test-only GUI fixture is pinned separately to VSIX317a96946966164488e87255238e93808f9d50832ab05f7010c6563ae2912f82.
  Raw Stable should retain subscriptions after GUI closure; fixed should release
  them. Preserve unexpected outcomes and investigate, never rewrite expected
  results merely to qualify a backport.

## Observed reusable Linux cache

At September13 approximately11:39 UTC, the existing
`/home/vscode-patch-agent/src/vscode-stable-profile-focus-independent-build/src`
occupies9.7GiB. Its build/extension/root metadata and lockfiles have no canonical
diff between2600743 and the intended2e3cb7 raw control. Its core DOES differ;
copying the cache alone does not create an independent control.

The retained disposal source-check directories occupy516/517MiB, but their root
node_modules are now absent following earlier space reclamation. They cannot
be fed straight into the packaging runner. Do not repeat that known missing
dependency preflight. The read-only inspection did not install anything.

Use a fresh dedicated build root with a src child. Budget a complete cache copy,
two retained client/server package sets and temporary compilation outputs before
dispatch; check actual available bytes against100GB floor plus the budget and
10GiB margin. Latest observed Arch availability259019530240 bytes. Never place
generic VSCode-linux-x64 output directly under the shared ~/src directory.

Copy only an inactive qualified dependency cache, replace the complete core
from the exact canonical candidate (not a partial overlay), and run the shared
source/dependency/package-containment validators before building. Retain old
core/output recoverably, pin actual commit, and use read-only memory --plan
before each sequential package build. Do not borrow a checked-out Git index.
The fixed package must not include the independent profile-focus or resize fix.

For Windows, inspect actual free space and cache/process identities before
planning a new scoped cache root. Use the qualified pinned PowerShell request
dispatcher and source materialization validator; do not overwrite an active
package or the personal profile. Each raw/fixed GUI lane must pair its client
with the exact matching remote server. Full Stable integration and freestyle
remain separate gates after these independent controls.

## September13 staging checkpoint —14:07 UTC

Both expanded Insiders matrices now pass. The fresh raw-control source is
`/home/vscode-patch-agent/src/vscode-stable-disposal-red-build/src`, staged
from the inactive9.7GB profile cache with donor core/Git/output excluded,
then the complete canonical2e3cb7 archive extracted. Donor and target remain
separate; no source/package backup was deleted. Top-level root/build/remote
node_modules are physical directories, not borrowed symlinks.

TERRA032's14:04:50 read-only4096MiB heap plan rejected memory headroom:
current8509505536/max10737418240, required5368709120 plus512MiB planning
margin. No actual build started; this is a successful resource hold, not a
failed compilation or harness attempt. Disk246020395008bytes remained safe.
The receipt lacked the staging command's final output, so the parent did not
infer completion from package.json existence: at14:06:06 no staging/copy
process remained, and the ordinary exact source validator then passed all
core/root/build inputs for2e3cb7.

Parent invoked the existing scoped release_candidate_file_cache function on
the inactive new source and explicitly validated donor dependency caches:
489469files advised,0errors,deadline_reached=false. No files were deleted,
no global cache dropped, and no memory limit raised. TERRA033 reassesses the
same4096MiB plan after this material state change; only a passing plan may
lead to build-stable-disposal-red-linux-20260913-r1. No staging retry.

## September13 Windows preparation —14:41 UTC

Raw Linux desktop and matching server packages passed at14:12:36 and14:23:08.
The local GUI control reproduced the expected four-listener retention after
native closure. The parent installed the raw2e3 server in its own private
`.vscode-server-oss-stable-disposal-red` root and compared server-main and
ptyHostMain bytes to the source package. No active/personal server was replaced.

Windows cache copy task finished14:32:58, Ready/result0 observed14:33:32.
Source preparation then finished14:38:23, Ready/result0 observed14:38:27.
Its canonical archive SHA is6d10e427043bdf3a4b814bbda0fbc7a4e0bf7e0f3144804188e6d02505072c15;
10389 core files were validated, with the prior core recoverably retained in
the new root's `core-backups/260074367b8bc1adbe79d6ca9c65cc39a527f17f`.
Parent reviewed both receipt files under
`evidence/stable-disposal-red-prepare-20260913-r1/` and rechecked the empty
canonical diff for build, extension, remote, root manifest/lock/metadata inputs.
This permits the existing core-only rebuild path; it does not imply GUI success.
TERRA038 owns the separately pinned Windows core build, with no concurrent matrix.
