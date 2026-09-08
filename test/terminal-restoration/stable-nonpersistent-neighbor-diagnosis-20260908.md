# Vibe coded diagnosis of an apparent Stable backport/integration bug

Diagnosis branch diagnose/stable-nonpersistent-neighbor-current at
a1beeaa3afb3120c1fb7316bbb27502d11477870, retained in the canonical workspace
repository. Production sources are unchanged; this branch must not be merged
as a fix. See the regression and upstream-research notes for both GUI failures
and the two research gates.

## Mechanism

The actual Stable5c2 guard in TerminalService._saveStateNow returns before
publishing any layout if any ordinary terminal reports shouldPersist=false.
That flag is a lifetime policy, not an indication that startup is unfinished:
the original ordinary bash was created with persistence disabled, so enabling
the setting for subsequent terminals does not change its existing process flag.
Both real GUI runs confirm initial creation flags false,true,true.

The new source regression has one eligible terminal42 and an older fully
allocated terminal41 with persistence disabled. Its group correctly produces
only42, but the backend receives no layout: actual[] instead of expected[[42]].
In the separate diagnosis, removing only41 while leaving the backend, eligible
terminal and produced layout unchanged allows the same save path to publish42.
The diagnostic snapshot assertion is {withNeighbor:[],withoutNeighbor:[[42]]}.
There is no production logging, injected production fix or timing bypass.

Guarded source run source-stable-nonpersistent-neighbor-diagnose-20260908-r1
passed15:03:10UTC: typechecking, layers, transpilation,1214 Electron tests
(15pending), and11 desktop-storage tests. Controller1798829 and children are
gone. The preceding source RED467e0fa had1213PASS/15pending/one intended failure.
Complete evidence is retained in the corresponding workspace evidence roots.

## Provenance and correction boundary

Own experimental Stable commits e4caf71bbcc,067ba1c8c08,dacc979dc17 broadened
the independently tested restored-attachment guard. The final variant mistakes
intentional shouldPersist=false for incomplete initialization. Its test fixture
was changed rather than supplemented, so earlier Stable/Insiders test passes
did not exercise the same invariant. Current Insidersf884 retains the narrower
attachment-only guard and passes the native neighbor control in both settings.

Unmodified upstream Insiders and Stable source controls are on separate test-only
branches and both PASS:

- Insiders203a2600e6c, source-nonpersistent-neighbor-insiders-control-20260908-r1,15:05:47UTC:1198PASS/15pending plus10 storage tests.
- Stable771040b0c357, source-nonpersistent-neighbor-stable-control-20260908-r1,15:08:15UTC:1188PASS/15pending plus10 storage tests.

Both include typechecking/layers/transpilation and precisely the added neighbor
assertion without any production modification. Controller/children are gone;
complete evidence copied to workspace. Thus the source failure is downstream,
not demonstrated on either unmodified upstream base. The earlier native GUI
Insiders controls used integrationf884, not stock upstream; keep this distinction.
Do not manufacture an Insiders failure by adding this bad guard.
Correct the existing independent Stable backport faithfully from the verified
Insiders implementation, preserve its restored-attachment test, and add the
legitimate nonpersistent-neighbor regression. Keep experimental branches as
evidence. Do not implement a new fix directly on the combined Stable branch.
The separate paired-snapshot API backport audit still needs resolution.
