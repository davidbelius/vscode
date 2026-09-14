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
