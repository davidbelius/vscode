# Vibe-coded regression for an apparent VS Code contributed-profile focus bug: package controls

The canonical test-only branch is `test/contributed-terminal-profile-focus-current`
at `f7de0d02fdfb66cf37722476a2cbfc97a4c4ff3a`, with unmodified production source
from `1512d0c4bf14ee644cf3e8617930beae20999e00`. The independent implementation
branch remains `fix/contributed-terminal-profile-focus-current`, source-tested
at `8241f4027d6d00e2f5b7886b8276c24d9fe9160d`. No fix has been backported to Stable.

## Build-source reuse and recovery

To avoid another roughly7GiB dependency tree on ArchSurface, the idle materialized
worktree `~/src/vscode-restored-terminal-relaunch-test/src` was reused. Its common
Git directory belongs to `~/src/vscode-terminal-editor-fix`, not the separate
`~/src/vscode-insiders-gui-red` mirror. The canonical test branch was fetched
from that first mirror before detaching at the exactf7 commit.

The only tracked local modification before switching was a generated Copilot
package manifest. It was preserved at
`~/contributed-profile-build-reuse-20260908/generated-copilot-package-f884.json`,
SHA256 `4837a5a6955e3361fc419c9b24c59bee2abc97885ff62df27848a92d9ccf1e69`.
Only that verified generated file was restored before switching. Dependency
lockfiles and extension/build source match the previousf884 source; dependency
trees and known source-check-cache symlinks were retained, not overwritten.

After checking that no process used either executable and that no portable
profile existed in the server output, previous packages were moved, not deleted:

- Desktop: `~/src/vscode-restored-terminal-relaunch-test/VSCode-linux-x64-control-f884968bbe`.
- Server: `~/src/vscode-restored-terminal-relaunch-test/vscode-reh-linux-x64-control-f884968bbe`.

The f884 candidate manifest now references its preserved desktop path. Its
installed Remote-SSH server was not moved. New raw-upstream packages use the
original output locations. Never infer their identities from those old names.

## Raw-upstream evidence

- `build-contributed-profile-focus-upstream-linux-20260908-r1`: package PASS
  at21:36:12UTC; controller2125581 and child2125662 verified gone. Output/product
  and entry-point hashes are in the build receipt.
- `contributed-profile-focus-upstream-local-20260908-r1`: GUI PASS21:41:24UTC,
  both exact dropdown creations and its own four-cycle smoke. Controller2130285
  exited; temporary fixture uninstalled. Evidence copied into the workspace;
  second-created full screenshot was visually inspected. This is a local
  control pass, not a Windows result or full-matrix acceptance.
- Matching raw-upstream server build2135457 and Windows preparation task
  `VSCodeRestoration-Prepare-f7de0d-20260908-r1` are in progress. Revalidate their
  current handles before continuing; this note does not claim a build pass.

Windows uses a new `vscode-contributed-profile-focus-upstream` root and the
checksummed canonical source archive specified in
`harness-candidates/contributed-profile-focus-upstream-windows-source.json`.
Build/extension sources and dependency manifests match the verified f884 cache.
Because reverting to raw upstream removes some integration-only source files,
the copied core `src` subtree must be preserved outside the build tree and
re-extracted entirely from the canonical archive before building; overlay-only
extraction would leave those obsolete files behind. Verify the archive and
changed-source hashes after this step. No Windows personal profile is involved.

Update21:59UTC: the Windows source copy/preparation completed successfully.
The entire copied core was moved to `core-before-raw-upstream` outside the
build source, then `src/` was freshly extracted from the checksummed archive
and all changed-file hashes verified. Receipt: `core-source-ready.json`.
`VSCodeRestoration-Build-f7de0d-20260908-r1` started21:55:35UTC and remains live.
It uses the qualified core-only rebuild path with identical extension/build
source and dependency manifests; the package still needs identity and GUI checks.

Raw upstream Linux packages are now preserved as
`VSCode-linux-x64-control-f7de0d02fd` and `vscode-reh-linux-x64-control-f7de0d02fd`
in the same source parent. The installed raw server remains at its scoped root.
The materialized build worktree is now detached at the independent8241 fix;
its generated Copilot manifest matched the existing saved backup before being
restored for the switch. Build controller2142077/start36835316 packages the
independent Linux desktop with an explicitly selected4096MiB heap, unchanged
memory guards and no overlapping Arch build. No raw control was overwritten.
