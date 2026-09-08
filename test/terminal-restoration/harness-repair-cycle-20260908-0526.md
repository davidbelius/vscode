# Harness repair cycle — retained-history trigger at 05:26:15 UTC

The first matching-server package attempt stopped before compilation at
05:26:15: `build-revival-workspace-server-20260908-r1`, cgroup3,975,507,968 bytes,
requested heap6144 MiB plus1024 MiB native headroom. Against the retained
05:05/05:06:56/05:11/05:15 history, this new failed attempt re-triggered repair
after the previous cycle qualified05:24:02. Do not reset that history or treat
the refusal as a product defect. No build or GUI job remained live at the trigger.

The source-only cache advice before this attempt omitted the newly produced
desktop package. Recovery now belongs to the common build preflight instead
of a sequence of manually chosen directories. Only when headroom is initially
insufficient, advise inactive cached pages for same-user regular files under
the pinned source and its two exact client/server output directories. Skip
symlinks and nonregular files, use a bounded pass, record before/after/counts,
and apply the original memory check again. Do not change the heap, cgroup limit,
file bytes or permissions; do not drop global caches or kill other processes.
If this safe recovery still leaves insufficient headroom, the guard must fail.

Two new focused tests cover source/package scope, untouched unrelated files
and symlink targets, and the deadline. Together69 runtime cases pass locally.
The new server r2 is the live qualification of this build-preflight change;
check its `file-cache-release.json`, source receipt, status and final package
result. The already qualified GUI runtime is unchanged; the fresh server
package is still a product/build gate, not a GUI acceptance result.

No Stable/backport, metadata/fallback, full-matrix, freestyle or personal
handoff gate has been completed by this repair.

## Qualification continuation

The automatic cache pass worked in server r2:255577 owned regular files,
zero errors, no deadline overrun; reported usage3,987,525,632→2,002,042,880 bytes.
Preflight passed05:30:53 with the same6144 MiB heap. The build then failed at
05:31:19 in the legacy TypeScript mangler, which rejects protected-field
overrides in unmodified upstream UI code. This is a further retained build-
invocation/qualification failure, not a terminal fix regression. Keep this
repair cycle open through the corrected server package qualification.

The generic runner had selected the REH convenience task, which still calls
`compileBuildWithManglingTask`. Upstream `core-ci` and our previous packaged
servers use `build/next/index.ts` instead. The common runner now performs
explicit, sequential resource/extension/Copilot/media stages, the modern
minified/NLS server bundle, and `vscode-reh-linux-x64-min-ci` packaging. No
VS Code production code or type-check gate is weakened. Desktop packaging
keeps its already qualified task. Two recipe-selection regressions bring the
shared unit count to71, passing locally and on ArchSurface.

Windows candidate build task `VSCodeRestoration-Build-cd2813-20260908` began
05:32:33.845Z using the checksummed prepared source and frozen generic builder.
It is independent of this Linux-only cache/task-selection correction; inspect
its actual task result, build-ready receipt and product before GUI testing.
Linux server r3 is the new full package qualification. Do not claim it passed
from an active controller alone.

Windows build r1 failed at05:33:00 (transcript end) with missing
`node_modules/istextorbinary/out/...`. The initial cache copy used bare
`/XD out`, which excludes dependency runtime directories as well as root
build output. This is another retained setup/qualification failure. Restore
the cache with exact absolute root-output exclusions, then reapply/verify the
canonical archive. Preserve the failed log and earlier source-ready receipt.

`copy-windows-build-cache.ps1` now centralizes those exclusions, rejects
overlapping/non-src paths and normalizes Robocopy success codes. The source
preparer uses it rather than assuming an earlier copy was complete. The real
Windows fixture at05:41:20 reproduces missing dependency output with the old
command and passes with the helper, including root-output exclusion and the
overlap guard. Evidence: `~/harness-windows-cache-copy-qualification-20260908`.
This small fixture is intentional and does not add a reliability failure.

The Linux server r3 package passed05:42:23 with validated cd2813 payloads. It
is installed in the new `.vscode-server-oss-revival-workspace-current` tree;
Terminal Sessions0.22.2 was installed and its files verified against the VSIX.
The prior08c61 installation is unchanged.

Windows recovery task r2 passed05:43:45.635Z (task0), after restoring nested
runtime outputs and reapplying the verified archive. The earlier ready receipt
is preserved as `source-ready.before-cache-repair-20260908.json`; the failed
build transcript is also preserved as `build.failed-r1.log`.

A supplemental task-registry probe exceeded its30-second SSH deadline around
05:47, another retained qualification/orchestration failure. Its9391-byte task
inventory was written05:47:05.852 and no probe Node process remained at05:48:13;
do not invent an observed exit status from that late output. Potentially slow
Gulp imports belong in the tracked build task with its proper environment and
durable completion result, not in short synchronous diagnostic transports.
The repaired Windows build r2 is now the remaining full-build qualification.
