# Reopened Electron declaration staging repair — 2026-09-08 16:01 UTC

`source-stable-verified-backports-20260908-r1` failed preflight at16:01:16UTC:
the reused Stable package source tree had no `.build/typings/electron.d.ts`.
Controller1820145/start34685311 is gone; no compiler or GUI test started.
The source archive matches50faeb0d141850041688e5fc8f8f97bc05938517.
Preserve the original failed attempt and log; it is not a product failure.

This repeats the missing generated-declaration staging mechanism repaired at
04:17. The previous change correctly rejects a missing file before compilation,
but qualification depended on a manual copy that was omitted when reusing a
package tree. Per the recurrence rule this immediately reopens repair, even
though the15:17 fixture error is outside the30-minute window. This is one new
actual repair activation, not a new upstream VS Code or Terminal Sessions bug.

The shared build runner now accepts `--electron-typings-from` with an explicit
cached file. Under its build lock and after validating the pinned source, it
checks the declaration bytes against that source's Electron checksum, then
atomically publishes only a missing generated file. A matching existing file
is retained unchanged; an incorrect donor, unexpected existing content or
symlinked destination is rejected. There is no download, cache search, release
fallback, production-source edit or weakening of source validation.

The new fixture first failed because the preparation function was absent.
All83 runner boundary tests pass in the container and on ArchSurface16:03:28,
including missing-file preparation, idempotence, wrong-donor rejection,
preservation of unexpected existing contents and symlink containment.
Deliberate failure injections do not count as actual workflow failures.

Live qualification is the complete source run
`~/source-stable-verified-backports-20260908-r2` on the same integration50fa.
It uses the checksum-matched42.8.1 declaration already present in the inactive
independent metadata source tree. The receipt records that exact donor/hash.
Do not call repair qualified or source gates passed until this run completes.
No GUI adapter changed; the affected environment is Linux source staging.

## Qualified —16:05:57UTC

The fresh source r2 completed typecheck/layers/transpile,1250 passing Electron
tests/15pending, and the separate Electron storage suite. Controller1821124
(start34701627) and child1821702 are gone. Its staging receipt records the
explicit declaration donor and pinned SHA256382aaaf4ffae549fb2a105f274c12900f64b9611ce5b795adb4b130334a79456.
The repair is qualified and product work resumes automatically; r1 remains
counted. This source PASS does not validate the pending Stable GUI packages.
