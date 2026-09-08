# Isolated source-check prerequisite repair

`source-remote-revived-id-workspace-fix-20260908-r1` failed typechecking at
2026-09-08T04:17:58Z because its archive checkout had no generated
`.build/typings/electron.d.ts`. Root and build dependencies were matched, and
the supplied bare Electron was the correct42.10.0, but those checks did not
validate the separate declaration file referenced by src/tsconfig.base.json.
The missing Electron/original-fs declarations produced cascading compiler
errors; this is an isolated source fixture/harness failure, not evidence that
the one-line RPC correction fails typechecking. Preserve the original log.

Count this actual failed attempt once at its timestamp. Together with the
04:13:20 single-toolbar oracle failure there are two failures in its preceding
30-minute window; the03:47:31 focus miss was already older than30 minutes when
this occurred. Older history remains retained; no window was reset or paused
to obtain this count. A third new failure inside30 minutes enters repair mode.

A focused failure-injection test first failed with `InfrastructureError not
raised`. Source preflight now requires the generated declaration file and
verifies its SHA-256 against the pinned source's build/checksums/electron.txt,
which is also included in source provenance validation. The source-run receipt
records the declaration path/hash. Missing and wrong declarations are covered,
and all58 runner unit tests pass. These expected test injections do not count
as actual harness failures.

Repair the isolated fixture by copying the already cached matching declaration
from the current source tree after comparing checksum manifests, then qualify
with a fresh guarded source run. No dependency install, product source edit,
test weakening or new download is required. Live qualification is pending.

Live prerequisite qualification succeeded in source r2: exact source checks,
declaration validation, typechecking, layers and transpilation all passed.
That run was interrupted for the broader harness trigger and is not a completed
source gate. The later source-cancellation fixture also passed preflight and
those compile stages. Fresh full source validation r3 resumed automatically
after the outer repair cycle qualified; it remains separately tracked.
