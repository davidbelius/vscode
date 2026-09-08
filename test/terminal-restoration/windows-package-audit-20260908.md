# Vibe coded Windows test-package audit — 2026-09-08

This records test packaging/fixture findings, not a new terminal-restoration
product fix. The current local matrix remains frozen and unchanged.

## Unsupported updater flag

The stopped Windows Insiders run's full `main.log` attributes the startup
`Failed to set path` exception to `Win32UpdateService.initialize`. The pinned
source calls `app.setPath('appUpdate', cachePath)` when copied product metadata
enables `win32VersionedUpdate`. This private source-build package uses stock
Electron, not the Microsoft runtime implementing that path. The existing
Stable Windows packaging script already sets this flag false; the historical
Insiders identity-copy scripts did not.

`scripts/configure-packaged-windows-test.ps1` now applies that same metadata
correction, with an explicit executable and expected full commit, a running
target guard, a recoverable backup, idempotence and UTF-8 without BOM. It
changes no production JavaScript, extension code or persistent profile.
Windows preflight rejects an OSS package with the unsupported flag enabled.

The companion fixture tests passed on Windows: wrong-commit refusal without
mutation; retained metadata plus byte-identical backup and no BOM;
idempotence; refusal to target an official `Code.exe` installation. The fake
test executable is not a GUI test and does not exercise the running-target
guard against an actual live process.

Actual corrected candidate: 08c61b7872fd56d98df0270a41294b6c0eea22a4 at
`C:/Users/agentuser.DESKTOP-V977O7C/AppData/Local/vscode-paired-revival-current/VSCode-win32-x64`.
Product metadata SHA-256:
`cd0281f5bcd6d6ac922c8a092392d7a2de049ec2c2de976de24a7fbd4ee5ed5d`.
Backup: `resources/app/product.json.previous-20260908T0005154016708Z` within
that package. Runtime confirmation is pending the next Windows GUI run;
metadata/fixture validation is not a replacement for it.

## Other audit observations still to verify in the GUI

- The extension warning badge seen in smoke screenshots has not yet been
  identified by directly inspecting its GUI explanation. Do not equate it
  automatically with the updater exception.
- Remote extension logs contain `PendingMigrationError` for `navigator`.
  The source deliberately logs this warning and returns `undefined` for
  compatibility. Enabling the global merely to silence logs could break an
  older extension's browser detection; no such setting change was made.
- Existing extension integration scenarios create via the visible command
  palette. The native profile-menu creation path (`+`/dropdown → Persistent
  Session), along with panel renaming and reload/close/reopen, must be
  exercised directly before final acceptance. Do not call the command-palette
  path proof of that distinct UI path. Keep both types of coverage; new
  observed product failures still enter the regression-first inner workflow.

