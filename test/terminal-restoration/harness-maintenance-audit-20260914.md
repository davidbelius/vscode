# I018: maintenance execution and ownership audit

Started September14 00:37UTC after H034's routing, stream and real-task
qualification. Trigger: H032, H033 and H034 since I017. This audit is broader
than the wrong-host incident and does not change any product assertion.

## Boundaries reviewed

- Container → Arch: `archsurface-maintenance.py` pins configuration and request,
  checks SSH host/user identity, verifies the staged verifier and imported
  dependencies, and keeps both original output streams. No local fallback.
- Arch → Windows: `invoke-windows-helper.py` checks helper/dependency hashes
  before calling them. Literal parameter encoding stays shared with the GUI
  transport. H034 repaired success-stderr loss without changing GUI return
  semantics. Long encoded-command and failure tests remain passing.
- Detached Windows work: `start-windows-build-task.ps1` refuses duplicate task
  registration and isolates background consoles with S4U. The new read-only
  `watch-windows-task.py` owns repeated observations of one task/LastRunTime.
  Missing data and transport failure remain unknown; an explicit replacement
  identity stops adoption, not the remote job. No job-control commands exist
  in the observer. It records its Linux PID/start identity and raw samples.
- GUI matrix: existing `run-restoration-matrix.py` retains Popen ownership,
  scoped child cleanup and its shared matrix lock. Keep that controller;
  do not replace it with the scheduled-task watcher or create a second owner.
- Resource enforcement: observer records Arch filesystem availability and
  Windows C: availability/RAM every30seconds. It alerts but does not implement
  scoped job termination. Assigned runners still own required intervention and
  build cgroup-memory checks. Its floor checks do not replace peak budgeting.
- Evidence/cleanup: current fixture registration was exported then removed
  only after matching exact LastRunTime, Ready and exit0. Logs remain. Driver
  timeouts expressly do not claim detached-task termination.

## Adoption changes

New maintenance handoffs use the container routing entry point, supplying
absolute config/request paths and pins rather than making workers choose a
host. Windows background-job handoffs include an actual running watcher and
its process identity; a final message cannot substitute for that observer.
Collection paths and original output streams belong in the initial handoff.
List each checksum beside its full absolute filename: T110 initially compared
the runtime pin with `test-harness-runtime.py`, then identified the intended
`harness_runtime.py` read-only before any GUI launch. This was a false
prerequisite mismatch, not a failed smoke or a changed pin. Preserve it in
collection metadata; do not rely on abbreviated helper labels in handoffs.
Existing GUI matrices continue to use their authoritative controller/status
interface, with exact host and command supplied in the handoff.

## Qualification and remaining gate

H034 evidence: eight routing units; nine dispatcher plus107 runtime units;
real Arch and Windows stream probes; eight observer units; actual Windows
fixture Running → Running → Ready/0 under one LastRunTime. Parent reviewed
original reports. These are maintenance checks, not product acceptance.

Before I018 closes: synchronize these interfaces and documentation to the
canonical tooling branch and Arch mirror; run fresh local and Windows GUI
smokes using the unchanged04 integration candidate and current harness.
T110 local smoke passed00:39:26UTC: four reloads, four normal closes and three
reopens, with controller/child confirmed exited. Parent reviewed original
status, smoke result and fourth screenshot. T111 Windows smoke is dispatched;
it must pass before I018 closes. Then resume the pending full Windows matrix.
Stable, freestyle and personal handoff gates remain unfulfilled.

Qualified September14 00:44UTC: Windows smoke T111 passed00:43:09 with four
reloads, four normal closes and three reopens, all through the existing GUI
input path. Parent reviewed original status, final smoke result and original
screenshot showing the connected SSH workbench. Both enabled smoke controllers
and children have exited. Evidence: `evidence/harness-i018-windows-smoke-20260914-r1`.
No product assertions changed. Resume the full Windows04 matrix with its own
fresh preflight/smoke. Reset improvement counters for the audited maintenance
routing, capture and ownership subsystems; do not treat this as product acceptance.
