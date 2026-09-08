# Source prerequisite / trace collector repair — 2026-09-08 14:47 UTC

Retained attempts within thirty minutes:

1. Approximately14:30: unsupported sparse-checkout option (previously qualified repair).
2. Approximately14:46: source preparation used Electron's Node-header endpoint for electron.d.ts; that asset URL returned404 before any source test started.
3. Approximately14:46–14:47: a supplemental Windows creation-trace reader indexed optional argument11 unconditionally; ordinary creation sends only11 arguments and raised IndexError.

The third actual tooling failure entered repair automatically. The Windows
Stable product RED had already completed and its captures/sessions were retained.
Only its scoped native operator was finished (receipt14:47:25; cleanup14:47:32).
No source test/build was active. Do not reset the earlier failure history.

## Diagnosis and qualification

PtyService.createProcess has11 required arguments and2 optional arguments on
both lines; a missing isReviving is not malformed input. The reusable read-only
terminal_creation_evidence.py validates this contract, accepts omitted/null/
boolean revival flags, rejects unknown/truncated shapes, filters exact cwd,
and exports only allowlisted metadata, never environment or raw revival text.
Four unit tests (including the original IndexError and all optional-argument
shapes) pass locally and on ArchSurface. The real failing Windows traces now
collect successfully: original ordinary bash shouldPersist=false, both tmux
creations true, new post-Reload bash true. Workspace ID is
dcc3b3e54b025b43efd251eec868c42d. Receipt retained with the original GUI evidence.

Electron declarations are GitHub release assets, not Node-header assets. Source
preflight now gives the version-pinned release URL and requires the existing
checksum verification. A focused URL/version guard test joins79 passing runtime
checks on both machines. The real42.8.1 asset downloaded successfully and its
SHA256382aaaf4ffae549fb2a105f274c12900f64b9611ce5b795adb4b130334a79456
matches the test branch's checksum manifest exactly. Existing preflight still
rejects missing or incorrect declarations before compiling.

Repair qualified14:49:41UTC. No GUI-input/lifecycle code changed; new product
GUI runs still require their fresh smoke gate. Resume automatically with the
actual Stable source RED, separate diagnosis, Insiders/upstream controls and
faithful Stable backport correction. Product assertions were not weakened.
