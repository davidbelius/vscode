# Reopened nested transport quoting repair — September 9, 13:01 UTC

Subsystems: maintenance transport/dispatch; prescribed-runner handoff.

Status: QUALIFIED September 13, 10:32 UTC. TERRA-014's six real Windows
dispatch controls passed; TERRA-015's one-time configuration and Windows GUI
smoke passed, completing the missing counterpart to the retained local smoke.
Parent reviewed preflight, actual logs/status and original final PNG
0a1deff9f039f8ba8e5de6524c449ce524cf82284e35cc723355abb77e939c15.
Windows verified four reloads, four native closes, three reopens and cleanup.
Evidence: `evidence/h031-i017-windows-smoke-20260913-r1/` and
`evidence/h031-i017-windows-dispatch-20260913-r1/`. No new unexpected failure.
The independent Stable2600 focused product check is the next pending gate;
these harness passes do not accept that product gate.

Two delegated setup/observation failures exposed callers still constructing
nested shell/Python/PowerShell source despite the earlier quoting repairs:

- Between12:39:07 and12:40:07UTC, TERRA-006's local tool wrapper raised
  `SyntaxError: Invalid or unexpected token` before SSH. Its same Windows build
  was subsequently observed, not restarted, and completed12:47:20UTC.
- TERRA-009 was assigned12:57:42UTC and its failure was recorded12:59:59UTC.
  Escaped `$HOME` reached Arch as literal text, so `cd` failed before Python or
  PowerShell. Nothing on Windows was changed. Preserve the original evidence
  in `evidence/stable-profile-independent-focused-windows-20260909-r1-precheck-failure/`.
  The parent's assignment time narrows the worker's initially broader window;
  there is no exact failure second to invent.

This reopens the nested-source quoting mechanism recorded in repair0948 on
September8. That repair moved Settings actions into checked modules, but did
not cover delegated maintenance callers. The existing encoded PowerShell
transport is not broken: both failures occurred before reaching it. The repair
must remove inline source construction from prescribed setup handoffs, not
raise transport limits or change terminal assertions.

These add two actual attempts to the prior20 September9 failures. H-031 is the
seventh formal activation today, opened for recurrence rather than waiting for
three-in30. No new VS Code or Terminal Sessions issue is established.

## Repair and qualification

New `invoke-windows-helper.py` accepts the existing candidate manifest and an
absolute checksum-pinned JSON request. The request names a pinned, already
staged Windows `.ps1` and literal typed parameters. The caller invokes one
absolute Arch Python script path: no `cd`, `$HOME`, heredoc or nested source.
It verifies the request before transport and the helper before execution,
reuses the bounded encoded transport, quotes literal arguments, and does not
retry failed dispatches. Source/design remains with the parent.

TERRA-010 ran the requested boundary suites once each:4 new dispatcher tests
and106 existing runtime tests pass. Deliberate injected errors inside those
passing tests are not actual failures. Original SQLite ResourceWarnings remain.
Its extra, unrequested `/usr/bin/time` wrapper failed at13:03:27UTC before
invoking a test; the worker then ran the prescribed Python commands directly.
Preserve that wrapper failure as another actual qualification attempt (today23),
not a successful initial dispatch. This is within the already-open repair,
not another activation. Evidence is in
`evidence/harness-file-dispatch-repair-20260909-r1/`.

Still required: real Windows pinned-dispatch refusal/success controls, actual
one-time candidate configuration, and both enabled GUI smoke/cleanup gates.
Do not accept the repair or resume product tests on unit results alone. Keep
worker handoffs to exact available commands; do not add timing wrappers.

At13:13:28UTC the fixture upload began but failed before transfer: ArchSurface
cannot reach10.73.42.138 (SSH reports `No route to host`). A13:15 diagnostic
shows the wlan0 neighbor entry FAILED. This is an external transport interruption,
not evidence of a broken dispatcher or product behavior. The failed upload adds
one actual setup attempt (today24); diagnostic reachability polls are waiting
observations, not repeated test attempts. TERRA-011 was prepared in the ledger
but never assigned/dispatched; its provisional row was corrected to stageW-021.
Do not claim that provisional Windows session ran. No Windows package/configuration was changed.

The actual TERRA-011 assignment subsequently ran Arch-only qualification:
4 dispatcher and106 runtime checks passed13:16:50UTC, preserving their actual
stdout/stderr in `evidence/h031-dispatch-arch-units-20260909-r1/`. Local GUI
smoke passed13:18:26UTC (74.6seconds); controller2824264/start42340970 and child
exited. Parent reviewed status, log and original final PNG SHA256
73f64279b2bee3063fe7ca6126adfb84474301e3635e6369c0d49663cd9a2191.
Evidence: `evidence/h031-dispatch-local-smoke-20260909-r1/`. This is partial
harness qualification, not a complete repair or product acceptance. Windows
remained unreachable on the13:18 and13:20 diagnostic polls.

At13:22UTC the user approved a separate comprehensive IMPROVE trigger. Recent
H-029/H-030/H-031 satisfy its three-cycle rule. A broad audit is due; neither
these local passes nor legacy IMPROVE labels reset that counter. Qualify the
Windows boundary and remaining affected environments before closing H-031 or
claiming the broader improvement complete.
