# Reopened source-check memory repair — 2026-09-08 20:38 UTC

The source-check runner refused `source-contributed-profile-focus-red-20260908-r1`
at20:38:02UTC before compilation. Controller2101191/start36344904 is gone.
It requested the default6144MiB JavaScript heap plus1024MiB native reserve;
cgroup memory was7820050432 bytes after scoped candidate/donor cache advice.
No memory limit was exceeded: max/oom/oom_kill remain zero.

This repeats the source-check resource-planning problem handled at14:50,
so the immediate-recurrence rule reopens repair without waiting for three
failures. The earlier repair qualified an explicitly requested1024MiB source
heap but left the runner's6144MiB packaging default in place. The new caller
omitted the remembered override. Donor roots were correctly declared and
246306 owned files advised, with zero errors; this is not an omitted-donor
regression. Memory inspection showed about5.05GB file cache,1.20GB anonymous
memory and1.52GB kernel accounting. No global cache drop or host limit change.

## Retained preceding orchestration error

At approximately20:28UTC a supplemental screenshot request was issued while
operator commandeff48ff2ac81480dac2c00359cbb1342 was pending. The operator's
existing lock correctly rejected it before any input with `Another operator
request is awaiting completion`. This is one failed orchestration attempt,
not a replayed terminal action. The original command completed successfully
at20:28:37. Later profile creation receipts/screenshots are unaffected. Future
dependent calls check that the prior tool result has exit_code0; a session ID
requires polling that same session before another operator request.

These are two new harness failures in the rolling30minutes. The resource
recurrence independently triggers repair. No new product fix is accepted.

## Durable correction and qualification

Source-only checks now default to the already-qualified1024MiB heap; package
tasks retain6144MiB. Explicit requests remain exact and still go through the
existing1024..8192MiB validation and unchanged1024MiB native reserve. This is
not adaptive shrinking after a failed attempt. A targeted runner test covers
both task defaults and preservation of explicit valid/invalid requests.

Qualification PASSED:89 runner tests, then real source runr2 without any heap
override completed20:41:16UTC. It passed preflight at8144609280 bytes current
memory, typecheck, layers, transpile,1197 Electron tests (15pending),10 storage
tests and3 terminal API checks; exactly the new intended ordering assertion
was RED. The controller2101961 and final child2103171 are gone. Final memory
was1641758720 bytes; max/oom/oom_kill remain zero. Existing memory.high counts
increased during normal kernel reclamation, without an OOM or cap violation.
The build-environment receipt explicitly records1024MiB. This expected product
RED is not another harness failure. Repair is qualified for source checks;
package defaults and GUI inputs were unchanged. Automatic product workflow
resumes at the first upstream-research/diagnosis gate. The minimal extension
was uninstalled from the dedicated server after preserving its GUI RED.
