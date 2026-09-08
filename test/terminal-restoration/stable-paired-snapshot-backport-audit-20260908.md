# Stable paired-snapshot backport provenance audit — 2026-09-08

Source finding, not a newly demonstrated GUI defect. No production edit or
new upstream bug number is justified by this inspection alone.

Insiders independent fix `cfad4545ccc` uses
`persistTerminalState(token, layout)` so the backend can retain the old
client recovery pair if cancellation occurs during the asynchronous work.
Its prerequisite commit `1711c6a3c25` is labelled "test", but also adds the
optional layout parameter to ITerminalBackend and its implementations.

Stable backport `b1662821f8e` includes the backend implementations, but Stable
`5c2e8e2eb17`'s ITerminalBackend declaration still only accepts the token.
Backport adaptation `9d230c1ac0e` replaced the service's paired calls with
separate `setTerminalLayoutInfo` and `persistTerminalState` calls, describing
that as a 1.135 API difference. Later `a413db7619a` awaits the shutdown layout
publication before persisting processes; integration counterpart929a75 is
already in5c2. The initial-restoration path still makes separate calls too.

However, both unmodified upstream bases08d4889f9ec and1512d0c4bf1 declare the
same no-argument `persistTerminalState()` signature. The paired interface was
our own supporting change on Insiders, not an upstream release difference.
Stable's real local/remote implementations already accept optional layout,
and their cancellation guards/pair-publication code are present. The service
does not supply that optional argument at the audited call sites.

Before Stable acceptance, verify the existing independent paired-recovery
regressions still assert the same cancellation invariant as Insiders. Make
any missing assertion RED on the actual affected Stable candidate, retain
separate diagnosis/research evidence, and correct the backport composition
from the independently tested Insiders behavior if the mismatch is confirmed.
Do not manufacture an upstream or Insiders failure by adding the flawed
adaptation to the control. Keep old branches/evidence recoverable.

This is separate from the ordinary non-persistent-neighbor guard audit. The
current Insiders full32-case passes remain valid; Stable requires both audits,
the pending RPC/metadata backports, its full gates and final Windows freestyle.
