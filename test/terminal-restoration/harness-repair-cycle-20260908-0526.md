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
