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
