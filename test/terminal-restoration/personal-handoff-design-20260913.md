# Pending full-package handoff design

September 13, 2026. Preparation only: Stable runtime
`63bb58a8cd6ee2fe607d3b282a523fb296f7390d` has passed source validation,
packaging, both focused GUI lanes and both full35 matrices. The fresh Windows
freestyle round ended for palette-harness qualification without acceptance;
fresh freestyle and exact upgrade/rollback remain gates.
Do not run the historical thirteen-fix installer to install this candidate.

## Installation boundaries

- Export the complete qualified Windows application and matching Linux server,
  with a manifest of relative file paths, sizes and SHA-256 hashes. The manifest
  must attest the tested executable, main-process, workbench and server bundles,
  native signing compatibility inputs and the native-first0.22.2 VSIX.
- Separate staging from activation. Staging may run with the existing window
  open. Verify an extracted fresh staging directory before switching anything.
  Activation must refuse a live target, retain the previous installation and
  receipt, and leave profile/settings/storage untouched on failure.
- Keep the permanent Windows command `code-win11-archsurface-terminal-fix.cmd`
  and existing profile paths. Select the installed application from verified
  installation metadata; do not copy extensions from the main profile on launch.
  Preserve explicit launcher arguments. Do not force a new folder when the user
  expects their existing workspace to reopen.
- Keep remote installation separate and explicit: a dedicated server root,
  matching commit, branded CLI alias and signing module. Preserve unrelated
  servers and all running tmux sessions. Configure only the intended SSH host
  entry, not all hosts or the user's identities.
- Settings may contain JSON comments/trailing commas. Do not assume that
  PowerShell ConvertFrom-Json safely round-trips all VS Code settings files.
  Any settings update needs a qualified JSONC-preserving approach and backup,
  or an explicit GUI change, before personal deployment.
- Rollback must restore the prior complete application and installation
  metadata without rewinding current workspace storage or killing tmux shells.
  Its server/extension compatibility must also be exercised, not assumed.

## Exact handoff qualification after freestyle

Use a dedicated persistent profile on the accessible Windows account, preserving
the same paths/command behavior as the personal installation. Retain unrelated
settings (including comments), workspace/global storage and SSH configuration
as before/after evidence. Test staging while a window remains open, refusal to
activate over a live target, successful activation after native GUI close,
and the permanent launcher itself. In the GUI create and rename persistent
panel/editor terminals, reload, close/reopen and inspect original tmux identity,
counts, names and layout. Exercise rollback and re-upgrade using those same
commands. Only then publish user instructions and verified artifact/backup paths.

No installer or personal profile was changed by this design note. The current
35-case matrix uses its frozen harness; handoff work must not alter those inputs.

## Verification helper under qualification

`scripts/package-tree-manifest.py` inventories a complete staged directory or
verifies it against a separately hash-pinned JSON manifest. It covers file
bytes, sizes, unexpected/missing entries, empty directories, internal symlink
targets and Unix permission bits. External/dangling symlinks and special files
are rejected. Verification must run on the target platform; a Linux manifest
does not attest Windows permissions. The directory must be quiescent during
inventory/verification: per-file change checks are not a filesystem snapshot
or protection against a concurrent malicious writer.

It does not extract archives, install packages or prove product provenance or
GUI acceptance. Those remain separate gates. TERRA063 passed ten small
Linux unit checks at18:24UTC,0skips, including missing/changed main-process
payloads and an incorrect manifest pin. Parent inspected original stderr
(unittest results) and exit0; stdout was empty, correcting the worker's initial
stream-label summary. Evidence: `evidence/package-tree-manifest-unit-20260913-r1`.
Actual Windows execution and full-package comparisons
remain required before using this helper in personal-installation instructions.

September14,00:03UTC: small real Windows junction controls proved the old helper
followed a root junction or an external child junction. Test-only commit
bedb666ba8e preserves that RED with the old helper. The guard now rejects root
reparse points and non-symlink child reparse points before traversal. Qualified
helperSHA63915c7de5d7c12fab26a3d378c615120c3c6f73fde72c5dd6c115adecb3a24f;
testSHA8baf57946ad084e2b1cd875ef53da1bfe2005c753e4ee2f7896aa6eea7de79c5.
T103 original reports reviewed: Linux10pass/2Windows-onlyskip, Windows9pass/
3Unix-onlyskip. Evidence package-tree-junction-green-output-20260914-r1.
An earlier wrong-host invocation and missing success report are preserved,
not treated as full test evidence. Full-package verification, permission/link
coverage beyond these cases and actual installer/rollback remain unqualified.
