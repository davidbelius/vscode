# Harness command lookup repair — 2026-09-08

This is a harness improvement, not a product fix or product acceptance.

## Automatic outer-loop trigger

Three failed attempts occurred within 25 minutes, across the enabled lanes:

| Original failure time (UTC) | Attempt | Category |
| --- | --- | --- |
| 02:47:18 | native-panel-roundtrip-windows-20260908-r1 | Windows End key unsupported |
| approximately 02:57 | source-remote-revived-id-workspace-red-20260908-r1 | isolated build dependencies missing |
| 03:12:29 | native-panel-roundtrip-windows-20260908-r2 | command lookup exceeded the operator's 180-second deadline |

The third request was published at 03:09:28.579 UTC, so its recorded
180-second timeout places failure at approximately 03:12:29. The same pending
request was not replayed. At 03:13:37 the identity-checked controller received
SIGTERM for scoped cleanup; both controller1161552 and operator1164222 were
verified gone afterward. No product actions had been reached. The expected
source assertion RED is not another harness failure, nor are deliberate
failure-injection tests. Earlier timestamps remain in the rolling history.

Evidence is retained in the original ArchSurface roots and workspace
`evidence/native-panel-roundtrip-windows-20260908-r2/`, including the outstanding
request, profile-independent input receipts, captures and interrupted status.

## Diagnosis and changes

The operator requested `Terminal: Create New Terminal (With Profile)`, while
the registered native action visibly reads `Create New Terminal (With Profile)`.
The old helper reopened and retyped the same unmatched query up to 20 times.
Read-only DOM inspection showed the correct action among the visible results,
with ID `workbench.action.terminal.newWithProfile`. Nothing was activated.

A code audit also found the two duplicated command helpers used substring
matching and then Enter without verifying which row was highlighted. The
shared replacement:

- Recognizes the explicit profile-command alias; arbitrary prefixes are not
  stripped or accepted through fuzzy matching.
- Observes only the visible command label, excluding shortcut/separator text.
- Requires exactly one matching row and activates it with one OS mouse click.
- Never retries activation after dispatch, even when acknowledgement is lost.
- Bounds lookup to 90 seconds and at most three palette openings; stable
  absence waits without repeatedly reopening. Progress records visible labels.
- Rejects malformed/failed DOM observations rather than treating them as a
  closed palette. Reload's intentional renderer replacement remains subject to
  the caller's separate workbench-readiness and product checks.

Both native and Terminal Sessions scenarios now source the same helper.
This does not relax any product assertion or replace GUI actions with APIs.

## Qualification and resumption

Four shell-helper tests cover exact target activation, the observed alias,
prefix/duplicate/transport/malformed guards, and non-replay after a lost
acknowledgement. The exact-row test is RED against the old helper (no target
click) and GREEN against the replacement. Nine DOM cases, seven operator
protocol tests, 56 runtime tests, profile-input checks and shell syntax pass
locally. Early draft mocks had formatting errors and are not claimed as valid
RED evidence; the corrected targeted replay is the evidence cited here.

Local qualification passed at 03:28:16 UTC:
`~/harness-command-palette-local-20260908-r1`, frozen command helper e8ea440d9e3.
Its four-cycle GUI smoke and both selected cases passed:
`terminal-sessions-profile-panel-restarts` and
`native-save-workspace-mixed-close-reopen`. This is a focused qualification,
not full product acceptance. Windows → Remote SSH qualification also PASSED
at 03:37:44 UTC, `~/harness-command-palette-windows-20260908-r1`, with the same
two selected cases and four-cycle smoke. The controller and matrix child were
verified exited, final status passed/acceptance false. The Windows final panel
screenshot was visually inspected and shows all three terminal rows; exact
names and tmux identities passed the recorded assertions. No new GUI harness
failure occurred in either qualification run. Automatic resumption proceeds
with a fresh native operator r3, retaining all prior failure history.
The Insiders Windows product failure, its source regression,
Stable guard audit, full remaining matrices, fresh freestyle and personal
handoff are still outstanding. No personal installation was changed.

The source-preparation guard now includes build/package.json and its lockfile
in source identity checks, then probes esbuild and glob from the build package
before compilation. The lockfile mismatch test was RED before this change.
At approximately 03:27 UTC, its first real qualification failed because the
new probe assumed a named globSync export, but the pinned build/next/index.ts
uses the CommonJS default glob function. This unexpected qualification failure
is retained as a fourth harness failure; the repair phase stays active. A real
Node module-resolution fixture reproduces that API error and passes after
matching the pinned build's import. All 58 runtime tests now pass. At 03:30:22
UTC the corrected real source/dependency probe passed on isolated regression
2676994f6ac, checking both build metadata files, a real esbuild TypeScript
transform and the default glob export. Build lock SHA256 is
`a5817b2a610f8ca1aa485a58d0cfa38ad8151f42498d407ef2f03d87fdbaeccb`.

After resumption, native r3's formerly failing qualified profile command also
opened correctly at03:41:38. The product failure was then reproduced without
Terminal Sessions. At03:47:31 an optional diagnostic type action missed an
unfocused editor (BODY active). This is one new retained harness-input failure,
not another product failure or duplicate of the earlier palette timeout.
Explicit mouse focus plus checking the xterm textarea qualified the repeated
check, which printed TMUX=unset. At that point only03:27 and03:47 lay within
the last30 minutes, so no new repair trigger fired. HARNESS.md now requires
focus verification before manual typing; the earlier product evidence was
captured before the missed supplementary input.
