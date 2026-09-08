# Reopened oversized Windows configuration request —16:45UTC September8

The Windows build50fa succeeded16:44:03.997UTC (taskReady/result0). Its next
configuration request was too large even for compressed EncodedCommand and
was rejected locally by the transport helper before SSH. No Windows package
file was changed. Preserve this actual failed setup attempt at approximately
16:45:55UTC; it is not a product failure or a failed Windows build.

The same oversize-request mechanism occurred during repair0506 (~05:15).
The safe guard remains correct, but the caller again inlined too much work
instead of staging a script. This recurrence immediately opens repair1645;
do not wait for three failures or erase16:01's retained history. Local focused
r1/r2 already passed and remain valid. The newly opened local neighbor operator
was finished through its recorded finish action at16:47:01 before running the
neighbor actions; it is not a neighbor regression pass.

Move the bounded Stable package configuration into the reusable
`configure-stable-windows-remote-package.ps1`, invoked with short parameters.
It verifies completed-build and actual package identity, original-template
hash/base, main/workbench/executable payloads, and absence of a running target.
It preserves original metadata, configures only the isolated package, and
verifies that production payload hashes did not change. It refuses repeated
configuration or mismatched inputs. No transport limit is raised or disabled.

Qualification requires real Windows fixture checks, then configuration of the
actual50fa package and its Windows GUI smoke. Preserve all receipts and resume
the native neighbor/focused/full/freestyle gates automatically afterward.

Real Windows fixture tests passed at approximately16:49UTC, retaining evidence
under `%LOCALAPPDATA%/vscode-package-fixture-e3991595fb2842e796aea957b5dd713c`.
They verify mismatched build/template refusal before metadata writes, unchanged
production payloads, exact original backup, BOM-free JSON, and repeated-call
refusal. The actual50fa package was then configured16:50:26.183UTC, with
original metadata and main/workbench/executable hashes preserved in
`%LOCALAPPDATA%/vscode-stable-verified-backports-current/package-qualified.json`.
The code is in canonical toolingbcb28b9c0a1. Windows GUI smoke qualification
is running in `~/stable-verified-backports-windows-setup-smoke-20260908-r1`;
repair remains open until it passes including cleanup.

## Qualification failures and server-installation diagnosis

The first smoke attempt failed at16:55:28UTC (controller1872252 and child
1872345 subsequently exited). Remote-SSH's generated bootstrap explicitly
declares `SERVER_APP_NAME="code-server"`, but the newly copied OSS server had
only `bin/code-server-oss`. It therefore attempted a Microsoft download of
private commit50fa and got404. This is an incomplete test-server installation,
not a restoration failure. The contract guard previously checked only the
server's own declared launcher, not the desktop product used by Remote-SSH.

At17:02 the exact installed50fa server received a relative `bin/code-server`
symlink to `code-server-oss`; its verified SHA256 is
`ee2d5f97c1dbc39fc28f66383e173ffae55420512ec0f420ff46758e2f1111c9`.
Four new tests first failed before the guard existed, then passed. Preflight
now checks the actual client's serverApplicationName/serverDataFolderName
against the installed directory and same resolved packaged launcher. It
rejects missing/different/escaping names rather than silently selecting another
server. The actual missing alias was separately rejected before installation.

Second smoke attempt failed at17:03:33UTC (controller1876231, child1876323,
both exited). Its immediate symptom was Quick Open returning no README after
Reload. Client logs establish `Refused to connect to unsupported server` at
17:03:04UTC. The installed OSS server was also missing `node_modules/vsda`;
the working client already had that compatibility module. Source handshake
validation rejects the server's unsigned challenge. This is another omitted
step from the existing matrix-server installer, not an established keyboard
failure. The remote status label briefly appeared connected and was not proof
that the handshake/file provider had succeeded.

At17:07UTC only the failed50fa server processes1876453/1876443 were stopped
after owner and exact path checks. The compatibility module was copied from
the retained working6129346 Stable server. Packaged Node now loads the module
and verifies a fresh signed challenge; server-main, ptyHostMain and product
hashes are unchanged. Preflight performs that bounded real module/ABI check
before starting GUI tests. Unit tests cover missing module and failed probes;
all88 runtime boundary tests pass. Quick Open failures now preserve the last
observed input/rows, screenshot and visible text before cleanup rather than
discarding that evidence. No input or product assertion is relaxed.

Both unexpected qualification attempts count once at their original timestamps
in the retained rolling history (16:45:55,16:55:28,17:03:33). They occurred
inside this already-open repair; do not invent another activation for each
failed qualification, or claim either as a product pass. Failed evidence and
repair receipts are retained in workspace `evidence/stable-verified-backports-
windows-setup-smoke-20260908-r1` and`r2`, with complete profiles on their hosts.
Windows build/source/configuration receipts are copied to
`evidence/build-stable-verified-backports-windows-20260908-r1-evidence`.
Third fresh Windows smoke r3 is the qualification gate; repair remains OPEN
until that gate and scoped cleanup pass.

## Qualified17:09:59UTC

Fresh Windows r3 passed all four Reload/native-close cycles, keyboard Quick
Open, native mouse selection, three reopens and final cleanup in135.4seconds.
Controller1879563/start35084226 and child1879687/start35085122 are gone.
Final screenshot was inspected: README is open in the actual Remote-SSH
workbench, without connection-error dialog. Both client bootstrap metadata
and server signing probe passed preflight. Complete run evidence is copied to
workspace. Repair1645 is now QUALIFIED; retain its three original failed
attempt timestamps and resume the pending Stable product gates automatically.
This is harness qualification only, not product acceptance or user handoff.
