# Retained Windows preflight setup omission — September9,06:38:46UTC

Run `cursor-tab-list-integration-windows-preflight-20260909-r1` failed because
the newly installed server's `.vscode-server-oss/extensions` directory did not
contain our modified Terminal Sessions. Controller2510409/start39950127 is
gone; no GUI child or input task was started. Preserve its failed receipt.

This is one actual harness/orchestration failure, not a product regression.
September9 total:12 failed attempts,3 formal repair activations. No other
failure occurred in its rolling30-minute window. The September7 CLI repair
fixed a wrong hard-coded executable name before extension installation; the
declared CLI resolver still works here. This attempt omitted the installation
step entirely after creating a fresh server root. The reviewed repair history
does not establish recurrence of that earlier repaired CLI mechanism.
Do not reset or erase the failure count when setup is corrected.

The completed local focused/native tests never required Terminal Sessions on
the remote server, so their passes did not establish this full-Windows
prerequisite. The separate local full matrix uses its frozen VSIX and remains
unaffected. Keep it running; no harness code or product assertion is changed.

Correction: resolve the exact new server's CLI, verify the pinned VSIX0.22.2
checksum, install it explicitly under this new server data root's extensions
directory, then compare the installed code against the VSIX. Do not move or
replace another server's extensions. Run a fresh read-only Windows preflight;
only later focused/full Windows GUI gates can establish product acceptance.
Native-only regressions must continue to omit Terminal Sessions dependencies.

Correction verified: declared Insiders CLI installed0.22.2 successfully in the
explicit new data root. Installed extension main hash
`c778f1c18411c5410e5a87809815183d162cf2fb9c3add1f1833f90e9b834ec0`
matches the pinned VSIX. Fresh Windows preflight r2 passed06:42:06UTC, including
matching client/server and signing checks. Original r1 remains a failed attempt.
The later Windows focused/full GUI gates remain pending behind the live local
matrix; a read-only preflight pass is not GUI acceptance.
