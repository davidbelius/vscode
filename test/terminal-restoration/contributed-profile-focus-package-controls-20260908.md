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

## Raw-upstream Windows GUI RED —22:22:46UTC

`contributed-profile-focus-upstream-windows-20260908-r1` used the unmodified
f7 production control on BOTH client and server. Its own four-cycle GUI smoke
passed22:21:38. Native dropdown selection created `regression-bash-1`, but
`bash` remained selected and keyboard-focused throughout the30-second read-only
observation. No corrective click or terminal typing was sent. The failure
matches the original freestyle symptom and the independently diagnosed ordering
race; it is not a failure introduced by our other restoration fixes.

Main agent inspected the retained full screenshot
`matrix/native-contributed-profile-focus-state/artifacts/contributed-profile-created-1-failed.png`,
SHA256 `43232de4b06e45fc364d526353e63faf1273584391a8e0f4ef44c671618d5547`.
It shows the old bash row active and the new contributed row inactive.
The old prompt's cursor also appears inside `workspace`, before its end; keep
that separate from the proven focus assertion and the pending hint/resize
investigation. No extra product defect number is assigned from that image.

This run used the corrected native-only setup: preflight records
`terminal_sessions_required=false`, `extension=null`; no `extension.vsix`
snapshot or `VSCODE_TEST_EXTENSION_VSIX` adapter value exists, and no installed
Terminal Sessions payload was required. Only the minimal bash fixture was
temporarily installed, then successfully uninstalled. Controller2156248 and
smokechild2156356 were verified gone. Evidence is copied into the workspace.
Windows independent-fix GUI acceptance remains pending, not inferred from the
local control/green result or from source tests.

## Independent control and integration packages —22:43UTC

Independent8241 Linux GUI r2 PASS22:26:15 under the corrected native-only
harness (no TS payload setup). Final screenshot reopened: third/new row selected,
complete prompt and input cursor. Desktop/server controls are preserved as
`VSCode-linux-x64-control-8241f4027d` and
`vscode-reh-linux-x64-control-8241f4027d` in the materialized source's parent.
The independent server installation remains in its separate scoped root.

Before switching the shared build source to integration966, its generated
Copilot package was copied/compared to
`~/contributed-profile-build-reuse-20260908/generated-copilot-package-8241.json`,
SHA256 `80b047f57dfe64d6c2f3f36ad5e1a2ed17a2adc0d3761259ff266237f396471c`.
Only that generated file was restored. Existing control packages were moved,
not overwritten; source/build/extension dependency inputs match across commits.

Integration966 desktop PASS22:32:13, server PASS22:40:57; both build receipts
verify actual output identities. These are package gates, not GUI acceptance.
The canonical Windows integration archive SHA256 is
`420e5ba16574c2bc763db9c6fbab088eac5f4c3460abb8baa0fad9a017dcbd8b`;
its source manifest pins37 changed core files using canonical Git objects
(not sparse-worktree file availability). No deleted core files or changed
build/extension/dependency inputs occur from independent8241 to integration966.
Windows independent build is still active; its new integration archive is
prepared/staged only, with no integration Windows build or pass yet.
