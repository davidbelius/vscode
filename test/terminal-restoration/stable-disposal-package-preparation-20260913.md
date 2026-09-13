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
