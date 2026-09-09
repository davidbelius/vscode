# Reopened nested transport quoting repair — September 9, 13:01 UTC

Status: OPEN. No product GUI run is active. The independent Stable2600 builds
and local profile-focus GUI evidence remain valid; Windows configuration and
its focused run have not executed.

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
