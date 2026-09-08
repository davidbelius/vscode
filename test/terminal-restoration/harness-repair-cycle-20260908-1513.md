# Shared terminal fixture repair — 2026-09-08 15:13UTC

source-stable-paired-snapshot-red-20260908-r1 completed15:13:01 with904
passing/12pending and two failures: the candidate assertion and an unexpected
error in afterEach, which prevented completion of the suite. Do not call this
a qualified product RED. Controller1802504/child1803039 are gone; no GUI/build
remained active. Original source4d13/evidence is retained.

With retained14:50:28 and14:53:44 preflight failures, this is the third actual
harness failure within30minutes, triggering automatic repair. A later pass
does not erase any failed attempt or reset the rolling window.

## Cause and correction

TerminalService defers creation of TerminalEditorStyle. Its event multiplexer
later subscribes to each terminal's onIconChanged. The shared partial terminal
fixture supplied onDisposed but not onIconChanged; older tests individually
added that event. The new cancellation scenario omitted the per-test addition,
leading to `e.event is not a function` while fake time advanced.

Test-only fe1e152 adds Event.None once in the shared factory and an explicit
fixture-contract test that subscribes to that event using the suite's disposable
store. The new persistence assertion remains unchanged. This corrects the
reusable factory rather than adding another per-test exception. No production
source, native GUI input, or expected recovery-state assertion changed.

Fresh full source rerunr2 is required to qualify the repair. The original
manifest is retained as stable-paired-snapshot-source-red-r1.json; new source
identity is fe1e152de4c332c5f56af4e797b58da3f46cbb39. Continue automatically
after the complete suite reaches its intended assertion without extra errors.

## Qualification retry —15:17:02UTC

R2 completed1178 passing/14pending with the expected pair assertion and a
second unexpected afterEach error: the pre-existing title/icon backend fixture
does not implement setTerminalLayoutInfo. Deferred startup layout saves reached
that incomplete fixture during a later storage suite. This failed retry remains
in the same open repair cycle; it is not a new activation or a qualified RED.
Controller1803617 and child1804257 are gone. Original logs remain intact.

The shared backend now explicitly implements the three-method contract it
serves, records layout publications, and has a fake-time publication contract
test. Its setup awaits terminal connection before installing the backend.
The persistence cancellation assertion is unchanged. The Insiders fixture
already implements layout publication; no production adaptation is involved.
Full fresh source qualification is still required before resumption.

## Qualified —15:27:54UTC

Source r3 at0a15df3e5ef632a46174a71e0f31262b58e19a14 passed typechecking,
layers and transpilation. The full Electron regression suite completed1194
passing/15pending and exactly one intended recovery-pair assertion failure,
without afterEach or other unexpected errors. Controller1806269 and
child1806829 are gone. This qualifies the shared-fixture repair; the product
candidate is RED, not accepted. Automatic product investigation resumes.
All r1/r2 failures remain counted; no GUI input implementation changed.
