# Harness outer-loop checkpoint — 2026-09-08 04:20 UTC

This repair cycle follows the automatic outer loop in AGENT.md/WORKFLOW.md.
It does not replace the earlier failure history in
`harness-command-palette-repair-20260908.md`.

| UTC failure time | Attempt | Cause / evidence note |
| --- | --- | --- |
| 04:13:20 | native-panel-roundtrip-automated-windows-20260908-r1 | Single toolbar lacks .label-name; harness-single-toolbar-label-repair-20260908.md |
| 04:17:58 | source-remote-revived-id-workspace-fix-20260908-r1 | Missing generated Electron declarations; harness-electron-typings-repair-20260908.md |
| 04:20:17 | native-panel-roundtrip-automated-windows-20260908-r2 | Raw versus rendered separator whitespace; third-failure trigger |
| 04:21:56.738 | source-remote-revived-id-workspace-fix-20260908-r2 cancellation | Direct-child TimeoutExpired masked interruption; harness-direct-child-cleanup-repair-20260908.md |
| 04:27:16 | native-panel-roundtrip-automated-local-20260908-r1 | Local toolbar omits remote workspace description; qualification failure |

The cancellation time is the preserved controller traceback file's final
mtime (06:21:56.738+0200), more precise than the earlier approximately04:22
description; the controller failed to write a final event. No attempt is
counted twice. Intentional unit injections and the later deliberate successful
source cancellation are not new failures. Historical product REDs are separate.

Repairs retain exact name/count/location/tmux assertions and genuine GUI input:
renderer-aware label observation, contextual local/remote label expectations,
pinned generated Electron type prerequisites, and direct-child scoped reaping.

Qualification completed so far:

- Local r2: four-cycle GUI smoke and native panel→restart→editor→restart case
  passed04:31:42 on unchanged Insiders08c61. Final screenshot inspected.
- Real source cancellation qualification r1: clean interrupted/143 result at
  04:33:28; controller and child verified gone.
- 60 runner tests,7 process lifecycle tests,4 palette tests,15 DOM observation
  fixtures and10 exact-label scenario fixtures pass; real-process and label
  fixtures were red before their respective corrections.

Windows r3 completed smoke and the exact GUI sequence, then reached the
intended product RED at04:36:50: correctly named editor `a`, zero original tmux
clients after its second normal restart. Screenshot and thirty client samples
were inspected; this matches the manual native RED. Scoped cleanup completed
at04:36:51 with both controller/child gone. This qualifies the repaired Windows
observer/lifecycle, not the product candidate. Earlier failed GUI attempts
retain their original results and explicit harness classifications.

The repair cycle is qualified and its trigger handled as of04:36:51. Retain
all timestamps; a new failed attempt is evaluated against this same history.
The old handled trigger alone does not re-trigger. The workflow automatically
resumed with independent Insiders source validation in
`source-remote-revived-id-workspace-fix-20260908-r3` (still in progress).
No Stable backport or personal release has been accepted during this cycle.

## Subsequent retained failure

At 04:53:24 UTC, `build-revival-workspace-linux-20260908-r1` failed its
memory-headroom preflight before spawning compilation. Dependency copying had
raised cgroup usage to 8,558,784,512 bytes; the later memory.stat observation
showed about 7.3 GB file cache and only 83 MB anonymous memory. The existing
10 GB guard correctly refused the build. This is a new harness setup failure,
not a product failure or a compilation failure. Together with 04:27:16 it is
two actual failures in the current rolling 30-minute interval, so it does not
trigger another three-failure repair cycle. Earlier history remains intact.

Recovery releases only cached pages of inactive, same-user regular files in
the explicitly named old/new source extensions, remote dependencies and Node
cache; it does not delete files, follow symlinks, kill processes or change the
memory limit. Recheck headroom and use a fresh guarded build attempt. Future
dependency staging should perform this scoped cache release before preflight.
