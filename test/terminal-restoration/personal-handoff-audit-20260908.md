# Pending personal handoff audit — 2026-09-08

This is preparation, not installation advice or an accepted release. Stable
`50faeb0d141850041688e5fc8f8f97bc05938517` is still in its comprehensive
matrix. The Windows freestyle and exact personal-installation gates remain
required. No personal installation or profile was changed for this audit.

## Findings from the actual workspace scripts

- `install-tested-stable-thirteen.ps1` pins historical `98915a…` and copies
  only the workbench and localization files. It cannot install the current
  main-process storage and server fixes. Its successful exit would not prove
  installation of the current candidate.
- `code-win11-archsurface-terminal-fix.cmd` is the permanent Windows entry
  point and must keep that name. It currently launches the historical
  `VSCode-patched-official/Code.exe` and invokes
  `configure-archsurface-client.ps1` before every launch. That helper selects
  Remote-SSH extensions from the user's main profile by modification time;
  this can change the extension input after qualification.
- `prepare-exact-handoff-on-vm.ps1` selects an older test package and rewrites
  the test settings wholesale. It is not a profile-preserving upgrade of the
  current candidate. Its agent-specific SSH configuration must not be copied
  into the user's personal installation.
- `launch-exact-handoff-on-vm.py` launches an executable directly. That may
  support GUI diagnosis, but does not prove that the permanent `.cmd` and the
  actual installation instructions work.
- `install-full-archsurface-server.sh` and
  `install-tested-terminal-sessions-archsurface.ps1` also pin historical
  payloads; the latter installs VSIX0.22.1, not the qualified0.22.2 candidate.

## Requirements for the eventual handoff

1. Use the complete qualified Windows package, including the actual main
   entry, workbench, Electron/native modules and compatibility metadata. Verify
   manifest hashes against the accepted package, not just `product.commit`.
   Package the matching Linux server with its qualified CLI alias and signing
   module. Preserve provenance for compatibility inputs.
2. Stage and verify before switching installations. Retain a timestamped
   recoverable previous installation and an installation receipt. Building or
   preparing an update must not close the user's running window. A final
   replacement must detect a running target and must not kill unrelated apps.
3. Keep `code-win11-archsurface-terminal-fix.cmd` and
   `code-stable-terminal-fix`, the existing persistent profile locations, and
   normal workspace use. Do not introduce fix-stage-specific user commands.
   Do not copy extensions from the main profile on every launch or rebuild
   from stale staging files. Preserve user SSH configuration and identities.
4. Preserve settings and workspace/global storage during upgrade; apply the
   requested dark theme and large editor-title scrollbar without overwriting
   unrelated settings. Install the exact tested native-first VSIX0.22.2 and
   qualify the actual Remote-SSH extension inputs.
5. Keep server commit/data-root/CLI contracts explicit and verify actual remote
   payloads. Do not silently download an unpatched server for a private commit
   or replace the user's main server under an unrelated commit.
6. After both full Stable lanes and fresh Windows freestyle pass, execute the
   exact installation and permanent launch commands on the accessible Windows
   test account and ArchSurface agent account. Use a dedicated persistent
   handoff-test profile, prove that its settings/storage survive the upgrade,
   then create and rename persistent panel/editor terminals through the GUI,
   Reload Window, and fully close/reopen. Inspect GUI and tmux identities.
   Test the rollback instructions and record backup paths.
7. Only then update `vscode-win11-wsl-test/cmds.md` and user instructions with
   verified commands, candidate identities, artifacts and rollback locations.
   This qualifies Windows → ArchSurface Remote-SSH, not Windows → WSL.

The existing server/package compatibility helpers can inform staging, but
their historical copying behavior must not be run over a live personal
installation. A full-matrix pass on the isolated harness profile alone is not
an exact personal-upgrade test.
