# Vibe coded diagnosis of an apparent terminal-revival backport defect

Separate diagnosis branch diagnose/stable-paired-snapshot-current,
commitfe39a60b63cd5f30bd2c042c063e33a8f1f4057b. Direct predecessor is the
qualified test0a15df3e5ef on the independently based Stable backporta413.
No production file changes. This is distinct from the nonpersistent-neighbor
integration guard defect.

The same delayed-serialization scenario now records the service/backend
boundary in an assertion, not console output. Full source validation completed
15:34:34UTC:1195passing/15pending, compilation/layers/transpilation and the
separate storage suite pass. Events are exactly:

1. Standalone layout publication writes8/9/10.
2. Serialization starts without the optional matching-layout argument.
3. Bounded shutdown returns after cancelling its token.
4. Serialization returns and respects cancellation, retaining buffers5/6/7.

Final client recovery state therefore combines processes5/6/7 and layout8/9/10.
The source assertion models the actual inspected backend storage effects:
standalone setTerminalLayoutInfo updates the client layout after its RPC;
persistTerminalState checks cancellation before updating the client buffer.
Its existing optional layout argument would publish the pair together.

Both original upstream interfaces have the same no-argument signature. Our
Insiders fix introduced optional token/layout arguments as minimum supporting
infrastructure; the Stable backport omitted layout from the interface and
replaced the service's paired calls with separate operations. This was not
a genuine upstream release-line incompatibility. The new test passes on
Insiders integration8996b69016b with unchanged f884 production.

Correction: preserve the accepted independent Insiders API and both paired
call sites (shutdown and first post-restoration save). Restore the omitted
real RemoteTerminalBackend cancellation/recovery tests and their existing
class export. Preserve all prior branches; add no diagnosis logging to fixes.
The successful-save test must still require matching identities. Final Stable
local/Windows GUI matrices and Windows freestyle remain mandatory.

Both new upstream research gates are in the companion research document;
neither found an exact solving PR. This is source-level backport diagnosis,
not a newly demonstrated independent GUI symptom or a Terminal Sessions bug.
