# Vibe-coded terminal-list resize fix: independent package controls

Runtime/source-test commit: `bea1e03ff38b1e09c1869432e83aac9bdc0a88b2`.
This independent branch contains only the raw Insiders base, its isolated
regression history and one production-file change. Linux/Windows GUI tests
must use original system Bash/Readline, not the private diagnostic library.

## Materialized Linux build-cache reuse

The inactive linked worktree
`~/src/vscode-restored-terminal-relaunch-test/src` was switched from966d680564
to the independent fix. Its canonical history still belongs to the workspace
repository; ArchSurface is only the build mirror. Build/extension/dependency
inputs are unchanged. Materialized root/build/remote dependencies were checked;
the two existing `.source-check-cache` links were preserved, not used for
packaging.

Its only tracked modification was generated Copilot package metadata, exactly
matching the previously retained8241-generation metadata. Before restoring
that generated file, a byte-compared backup was retained at
`~/cursor-package-reuse-20260909/generated-copilot-package-966.json`, SHA256
`80b047f57dfe64d6c2f3f36ad5e1a2ed17a2adc0d3761259ff266237f396471c`.

The previous966 desktop and server were moved, not overwritten:

- `~/src/vscode-restored-terminal-relaunch-test/VSCode-linux-x64-control-966d680564`
- `~/src/vscode-restored-terminal-relaunch-test/vscode-reh-linux-x64-control-966d680564`

Both product commits, inactive executable use, physical directories and absence
of portable data were checked first. Its GUI candidate manifest now points
at the preserved desktop. Existing installed remote servers are unchanged.

The new desktop builds at the original output path. Read-only memory planning
passed with an explicit4096MiB heap, unchanged1GiB reserve and512MiB margin.
Controller2451908/start39409058, child2452022/start39409388, run root
`~/build-cursor-tab-list-fix-linux-20260909-r1` is running; no package pass
is implied. An initial planning-only call supplied an unsupported run-root;
it was corrected before any controller was started.

## Windows cache and canonical archive

New independent root: `%LOCALAPPDATA%/vscode-terminal-tab-list-fix`.
Verified donor: `vscode-contributed-profile-focus-upstream`, built at
f7de0d02fdfb66cf37722476a2cbfc97a4c4ff3a. It has identical build/extension and
dependency inputs. The three changed core paths are pinned in
`harness-candidates/cursor-tab-list-fix-windows-source.json`; no core file is
deleted between these commits. Cache copy uses the existing exact-root-output
exclusions, followed by complete canonical archive extraction and hash checks.

Canonical archive: `evidence/vscode-terminal-tab-list-fix-windows.tar.gz`, SHA256
`fe8b6f1ee78516a508f725cda6caf837bb6a2b26e75fb73b839558916a755afc`.
Task `VSCodeRestoration-Prepare-bea1e0-20260909-r1` started05:08:36UTC and is
running. No Windows source-preparation or build pass yet. The planned core-only
rebuild reuses the qualified shared builder, not a new generation-specific
implementation. No personal installation/profile or default launcher changed.

## Package and first GUI updates

Linux desktop PASS05:12:12UTC; server PASS05:15:36UTC. Both actual packages
identifybea1/1.138.0, with entry-point hashes in copied build evidence. The
matching server was installed into the new scoped root
`~/.vscode-server-oss-terminal-tab-list-fix/.vscode-server-oss/bin/bea1e03ff38b1e09c1869432e83aac9bdc0a88b2`;
its branded CLI returns that version/commit. No older server was overwritten.

Local GUI operator passed its own smoke, then the unchanged cursor regression
at05:18:53 (44→44). Original final PNG inspected, prompt/cursor correct; see the
fix note. Both actual Bash processes mapped system`/usr/lib/libreadline.so.8.3`.
Native close and finish passed05:20:06/05:20:07; controller2461077 and child
2463111 are gone. GUI receipts and artifacts are copied into workspace evidence.

Windows cache copy completed05:14:04 (264392 files,7.045GiB, task Ready/0).
Source-preparation task Ready/0 after exact archive and core hash checks.
`VSCodeRestoration-Build-bea1e0-20260909-r1` started05:17:12 and is still
running. Revalidate that exact task and bounded log tail; do not start a
replacement because a log is quiet. No Windows package or GUI pass yet.

Windows independent build completed05:35:49UTC, task Ready/result0. Package
compatibility configured05:49:05 with unchanged production hashes and exact
bea1/1.138.0. The automatic native Windows regression passed44→44 and cleaned
up05:53:04; original physical image inspected. Both retained Bash processes
2477048/2477111, whose cwd exactly matches this case workspace, map system
`/usr/lib/libreadline.so.8.3`. Bash SHA256575e03ac834b739349a4484de481abcd06a6f7193cefc795260a32a1943f20a5;
Readline SHA256e860c46c8ec8a37d9ade7cc5eb75e6973a3bb12c8cdc50f849887f88095da200.
No private dependency override was used. Build/source/configuration receipts
are under `evidence/cursor-independent-windows-build-evidence-20260909/`.

## New integration source — September9

Canonical branch `integration/terminal-restoration-tab-list-resize-current`
at e2db3a2bc771fab9264e42e8dac669369c65b6fb merges the independent branch
(documentation head92948f96054, tested runtimebea1) into966. This is the
27-logical-fix Insiders candidate, not an accepted Stable or personal build.
Relative to966 the only core changes are terminalTabbedView.ts and its new
test file. Build, extension, dependency and release-tool inputs are unchanged.

The inactive materialized Linux source was switched to this integration after
backing up/byte-comparing only its generated Copilot manifest at
`~/cursor-package-reuse-20260909/generated-copilot-package-bea1.json` (same
80b047f57dfe64d6c2f3f36ad5e1a2ed17a2adc0d3761259ff266237f396471c hash as966).
Both completedbea1 outputs were preserved with suffix`-control-bea1e03ff3`;
the independent GUI manifest now points at that desktop. Its installed server
and original evidence remain unchanged. No user checkout changes were reset.

New Windows root `vscode-terminal-tab-list-integration` uses the verified966
cache. Canonical archive SHA256ccd853beac31d3238aff5be81c4a010378c998f1c1eb846f5d4233f275d41589;
its two changed core hashes are pinned in the new Windows-source manifest.
Cache preparation uses the qualified S4U background wrapper; this actual
build still needs its own completion and package/GUI gates.

Integratione2db source gate passed06:11:37UTC,1265Electron/15pending,
11storage/6API plus typecheck/layers/transpile. Linux desktop passed06:16:20,
workbench SHA256566d6d795ff95014118b905a4815c72fb7d8fbbf85f7163abf45dd54e78e0d27.
Matching server passed06:21:38 and was installed into the new scoped root
`~/.vscode-server-oss-terminal-tab-list-integration/.vscode-server-oss/bin/e2db3a2bc771fab9264e42e8dac669369c65b6fb`.
CLI/commit and entry hashes verified; this does not replace real GUI gates.
Original966 desktop/server packaging controls are now recoverable read-only
archives, documented in package-archive-recovery-20260908.md, not active outputs.
No installed966 server or old Windows control was removed.

Windows copy completed06:13:33 and source validation06:16:16, both Ready/0.
Build task`VSCodeRestoration-Build-e2db3a-20260909-r1` started06:18:39 and is
running under S4U. Do not mistake the archive tree's synthetic Git warnings
for a terminal build failure; observe the actual task/result and output receipt.
New local focused cursor/contributed-profile GUI gates are starting06:24UTC.
