# Reopened harness repair — terminal diagnostic omission, 09:25UTC

Trigger: actual diagnostic collection failed at **2026-09-08T09:25:01Z** on
ArchSurface against the completed native local missing-PTY probe. The original
terminal.log contained the attachment warning; the just-qualified collector
discarded it. This repeats the claimed repaired missing-terminal-diagnostic
mechanism, so the cycle was reopened immediately without waiting for three
failures. Count this actual attempt once. The subsequent deliberate unit RED
is qualification evidence, not another frequency-trigger failure.

Evidence: `missing-pty-setting-local-20260908-r1/operator/collector-actual-warning-red.json`
and the original terminal log, retained on Arch; copied operator evidence is
under workspace `evidence/missing-pty-setting-local-20260908-r1`.

## Cause and missed qualification

The first fixture used a fabricated `[warn]` severity. Actual VS Code terminal
logging uses `[warning]`, followed by a workspace prefix such as `[497fd58]`.
The restrictive new filter therefore omitted exactly the record it was meant
to retain. The Windows check proved that files were discovered and the CLI
ran, but did not assert retention of an actual attachment warning. That was
insufficient qualification; do not cite its prior pass as proof of this fix.

The native GUI probe itself succeeded: saved editor ID1 failed attachment,
then retained `fallback-a` and the original tmux shell with one replacement
client. Its expected product warning is not a product failure. The operator
was finished at09:25:03, and controller/child were verified gone before repair.

## Repair and qualification

Added an independent fixture using the actual observed date/severity/workspace
prefix. It reproduces the omission before the fix; retained as tooling commit
`b8fec285a06`. The filter now recognizes `[warning]` as well as `[warn]` and
`[error]`, without admitting environment/buffer trace payloads.

- All78 harness unit tests PASS locally and on Arch at09:26UTC.
- Against the original local GUI log, the complete actual warning is retained.
- The same actual record was copied into an isolated Windows log fixture; the
  Windows embedded-Python CLI retains it exactly, not merely an empty log key.
- Both real-record checks passed09:27:59UTC. Receipt:
  `~/client-log-coverage-20260908-r1/actual-warning-qualification.json`.
- Collector SHA-256:
  `2f8ee19a771ec7a3412a718da0d989e0f43d96aa1a7e6de2b3a14f9992c4550f`.

Next qualification/resume checkpoint: fresh Windows native operator smoke,
then its missing-PTY GUI probe. No input/lifecycle code or product assertions
changed. Preserve all previous attempts/history; no counter reset or product
acceptance follows from this repair.

Qualification completed09:32:24UTC: fresh Windows native operator smoke PASS
in `~/missing-pty-setting-windows-20260908-r1`, with the corrected collector
in its verified frozen snapshot. Controller1485541/start32339284 and operator
1488039/start32352424 were verified live. Automatically resumed the Windows
missing-PTY GUI probe; no routine permission was requested. The original
09:25:01 failure remains in history; the repair does not accept any product
candidate or close the missing-PTY regression coverage gate.
