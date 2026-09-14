# H034: maintenance host routing and evidence ownership

Opened September14,00:05UTC. No GUI/build task is live. Windows focused04
completed00:02:24; original results and screenshots remain valid for that scope.
Do not start the full Windows matrix until this maintenance repair qualifies.

Trigger: same wrong-host mechanism recurred after correction. T101 attempted
an Arch absolute test path in the container at23:59:54 and ran no tests. T102
used explicit SSH and passed at00:00. T100 subsequently disclosed that it had
also invoked the Arch status helper locally while collecting a completed run.
That observer failed before touching the remote process. Recurrence, not an
invented precise three-in-thirty count, triggers this repair.

Related preserved weaknesses: T095/T097 prematurely ended worker turns while
scheduled tasks remained live. T097 recovered using an actual30-second polling
process. T094 failed to save original dispatcher streams; original Windows
receipt was collected afterward without rerunning mutation. T101's new verifier
wrapper returned no retained success report because the shared command helper
returns stdout and discards stderr on success. T103 changed the unit reporter
to stdout and reran both platforms; this is not a general dispatcher repair.

## Implementation checkpoint, September14 00:23UTC

Container routing has eight mocked refusal/capture checks passing (T104,
original report reviewed). Windows maintenance dispatch now forwards original
byte streams on success, nonzero exit and timeout. Shared GUI callers retain
the existing text-returning interface through a factored argv builder.
T105's nine dispatcher and107 existing runtime checks pass; parent reviewed
both original reports and exit codes. T106 qualified real Arch and Windows
stdout/stderr probes through the container routing boundary at00:25UTC.
Parent reviewed raw stderr bytes, Windows stdout/stderr and invocation receipts
in `evidence/h034-real-arch-stream-20260914-r1` and
`evidence/h034-real-windows-stream-20260914-r1`. No product gate is waived.
T107 passed seven observer failure-injection checks. T108 exercised an actual
45-second Windows fixture and its persistent Arch observer. Original receipts
show Running at00:31:53 and00:32:23, then Ready/0 at00:32:53, all with unchanged
LastRunTime `2026-09-14T00:31:49.0000000Z`. Resource observations remained above
the disk floors (Arch178.9GB, Windows19.2GB), with no automatic job actions.
Parent reviewed original routed stdout and exit0. Completed fixture task is
retained pending scoped cleanup; no GUI/build task is live.

Closed00:37UTC after T109's eight schema checks and scoped cleanup. Missing
identity remains unknown rather than a proven replacement. Cleanup verified
Ready/0 and exact LastRunTime, exported the task to
`C:/Users/agentuser.DESKTOP-V977O7C/Downloads/task-owner-fixture-20260914-r1.task.xml`,
then removed only that registration. Its log and observer evidence remain.
I018 now covers synchronization, adoption by maintenance callers, handoff
contracts and GUI smokes before product gates resume. A fixture pass alone
does not prove that all future worker assignments use this owner.

## Required repair and preventive follow-up

- Provide a single explicit container-side invocation boundary for Arch-owned
  maintenance helpers, with pinned request/helper inputs, SSH host identity and
  argv data. Workers must not choose between local execution and SSH or rebuild
  nested command source from prose. Refuse wrong host/pin before task actions.
- Retain original stdout and stderr, exit/timeout state and timestamps on both
  success and failure. Distinguish observer failure from task termination.
- Make task-monitor ownership an actual running observer with periodic resource
  and task queries, not a final message claiming continued ownership. Do not
  restart a task on observation timeout; no unscoped termination.
- Qualify refusal/stream/timeout cases with small fixtures, then real Arch and
  Windows read-only maintenance and a scoped scheduled-task fixture. Preserve
  existing qualified helpers and GUI input rules; no product assertions change.

This is the third formal repair cycle since I017 (H032,H033,H034), so queue
comprehensive IMPROVE I018 at this safe checkpoint. Audit these related stages
and handoff contracts together, not just the last missing SSH prefix. The parent
owns design and acceptance; Terra owns prescribed checks. Resume the unchanged
product gate sequence automatically after qualification, without asking user.
