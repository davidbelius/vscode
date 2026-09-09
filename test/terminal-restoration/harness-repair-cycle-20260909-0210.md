# Harness repair cycle: build-memory planning, September9,02:10UTC

The third actual harness failure in30minutes triggered the first actual repair
activation of September9. Retained attempts:

- 01:54:40: bounded Windows build-log observer misdecoded UTF16 after seeking
  past its BOM. Reproduced and qualified separately; see
  `harness-log-tail-encoding-20260909.md`.
- 02:02:07: PR334344 desktop r1 preflight refused a4096MiB heap plus1024MiB
  native reserve, after scoped cache advice; current6683725824bytes.
- 02:10:30: r2 refused the same budget after checking source and cache;
  current5757902848bytes. Its preceding sample5046472704 had been transiently
  low enough but left insufficient planning margin. Both controllers are gone.

No desktop compilation started in either failed attempt. Original receipts and
logs remain in the named run directories and workspace evidence. Intentional
unit-test failures and the deliberately stopped read-only residency diagnostic
are not additional product/build attempts. Existing Windows PR build is allowed
to finish; no new product GUI gate starts during qualification.

## Diagnosis and correction

The original memory guard worked correctly. Candidate source/package cache
advice completed without error, but cached data outside those roots and
reclaimable kernel metadata remained charged to the account. At02:03 the
account had about156MB anonymous,4.5GB file and1.97GB kernel memory, including
1.66GB reclaimable slab. This was not a large live VS Code process or an OOM.
It does not establish recurrence of the old omitted dependency-donor cache
mechanism. No broad cache drop, cgroup change or unrelated process termination
was performed. A broad residency inventory was stopped when its own memory
grew; do not repeat that unbounded scan as a recovery technique.

The orchestration error was rescheduling the same large budget from one
borderline sample instead of planning for preflight overhead. The shared build
runner now provides read-only `--plan` observations with a512MiB advisory
margin. It records the unchanged real guard's budget after source/cache checks.
Explicit heaps are not clamped and the1024MiB native reserve is unchanged.

For this qualification only, select an explicit3072MiB heap rather than4096.
This reduces the build's own allocation allowance; it does not lower the memory
guard or increase the10GiB hard limit. The actual package must still build and
validate successfully. Planning at02:14 reported5812850688bytes current and
passed the extra margin. No build acceptance follows from that observation.

New fixtures replay both actual refusals, the smaller explicit budget,
borderline-margin refusal, invalid-budget rejection, and read-only CLI behavior.
The pre-implementation tests were RED; existing harness checks remain required.
Actual desktop package qualification and final runtime identity are pending.
After qualification, resume the exact PR head/base GUI controls and the full
remaining master workflow. Repair does not reset failure history or any product gate.

## Qualification failure and completion

The3072MiB desktop compilation/package child exited0 at02:19:21 (232seconds),
but its final output check failed: the GUI manifest named the future retained
control directory, while the build produced the normal `VSCode-linux-x64`.
This is a fourth actual September9 harness failure, during the same repair;
it does not trigger a second simultaneous repair cycle. Original r3 status
remains `infrastructure_failure`, with the successful compiler-stage receipt.

Split the source-build manifest from the GUI/control manifest. Output-path
agreement is now checked before compilation as well as after it; a new fixture
rejects the mismatch without requiring a built package.100 runtime checks pass
in Docker and on ArchSurface. The repaired Windows log observer already passed
its real-host fixtures and continued to read the unchanged live build cleanly.

At02:22 the failed output check was rerun using the corrected source manifest,
without recompiling or changing the product. It verified the actual source
against6343813675e and the finished1.137.0 package/entry points:
`~/pr334344-desktop-output-revalidation-20260909-r1/result.json`.
Workbench SHA256f198b0a6bd15733af7b0878b5f1db283167dd616f9cf1cbb08f6398aa588e7b0.
The receipt explicitly retains the original failed run and successful compile
exit, and says `build_reexecuted:false`; do not relabel r3 as a clean pass.
This completes the affected memory/output-boundary qualification and allows
automatic resume. Product GUI/freestyle acceptance remains unproven.
