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

## Isolated test added —15:11UTC

test/stable-paired-snapshot-current at4d13e988ab036f1bc815e8c1cf3ec28d43313395
adds one source assertion directly to the independently based Stable backport
a413db7619a. No production file changes. It delays process serialization beyond
the normal shutdown deadline and requires the previous complete client recovery
pair to remain intact, even after the cancelled serialization resolves. It
supplements, rather than replaces, successful serialization/attachment tests.
The backend stub models the inspected actual local/remote storage effects of
standalone layout publication versus cancellable paired publication.

Guarded source-stable-paired-snapshot-red-20260908-r1 is starting with1GB heap,
the declared inactive Stable dependency cache, and checksum-matched42.8.1
Electron/typings. No GUI job is active. Do not claim RED before execution;
subsequent separate diagnosis/research and Insiders controls remain required.

## Qualified RED and Insiders control —15:31UTC

Test0a15df3e5ef632a46174a71e0f31262b58e19a14 on independent Stable backporta413
completed15:27:54,1194passing/15pending/one intended assertion failure. Previous
r1/r2 fixture errors are retained, corrected by test-only shared event/backend
fixtures, and not claimed as qualified RED. With cancellation true, actual
saved processes remain5/6/7 while saved layout becomes8/9/10.

Equivalent test8996b69016b2fd54168c960207f72385f9f06550 on Insiders integration
f884 completed15:31:26,1258passing/15pending plus11storage; all source gates
pass. Its test explicitly selects the same onExitAndWindowClose policy that
the Stable suite sets during construction. No production change was added to
the Insiders control. Its source staging temporarily reused inactive f884
source, then restored the canonical test file; packages stayed unchanged.

The first new upstream research gate is recorded in
stable-paired-snapshot-upstream-research-20260908.md. Diagnosis branch
diagnose/stable-paired-snapshot-current atfe39a60b63c records call order and
the wrong final pair without production edits; full source validation is
running in source-stable-paired-snapshot-diagnose-20260908-r1.

Additional provenance check: the independent Insiders fix includes the real
RemoteTerminalBackend recovery/cancellation test file, but that file is absent
from independent Stablea413. The correction must retain that original coverage,
not just fix the new service assertion. This omission is a backport/testing
deficiency, not another independently counted upstream product issue.
