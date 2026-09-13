# Combined Stable expanded-matrix acceptance — September 13, 2026

Runtime `63bb58a8cd6ee2fe607d3b282a523fb296f7390d`, Stable1.135.0,
native-first Terminal Sessions0.22.2, VSIX SHA256
`9e3cdfe008350a9b8c3e00243016a3fa7382a2cfb815ba01aeb5a576e0883b0c`.
Both enabled full35 GUI matrices now pass. Linux→RemoteSSH remains user-disabled.

- Local: PASS17:57:19UTC,2207.4seconds; source and original GUI review in
  `stable-disposal-integration-20260913.md`.
- Windows→RemoteSSH: PASS19:29:19UTC,4501.1seconds. Parent reviewed all34
  dispatcher START/PASS pairs and the separate cursor44→44 result, own smoke,
  full-mode acceptance and post-run dead-controller/dead-child observation.
  Original controller4175505/start78683636 and dispatcher4180403/start78700719
  were never relaunched. Matching63bb client/server and pinned VSIX verified
  in original preflight. Command-log/event scan found no failure markers.
- Windows originals: `evidence/integration-disposal-stable-windows-full-20260913-r1/run-tree/`.
  Source/copy contain5720 regular files,1symlink,1112directories. Parent's
  checksum-based rsync dry run returned0 with no differences; its empty output
  is retained beside the run tree. No evidence was replaced by summaries.

Parent inspected original full-resolution Windows hard/graceful Terminal
Sessions final-layout images: three terminal editors and one panel terminal,
with complete prompts. Inspected the profile-menu close/reopen image and exact
labels profile-panel-1/2/3, with matching tmux client assertions. Both explicit
panel-name restart cases passed their original assertions. Cases without PNGs
are not claimed manually image-inspected.

The final saved-workspace early-close first and no-input5s PNGs are identical:
SHA256 `22035abce4a691d0d77fa45619fc439dcab4e98e218c703fe39871440574d3dd`.
The original image shows both panel rows, the terminal editor and complete
panel/editor prompts. No blank-terminal claim is made from DOM text alone.

## Monitoring and collection qualifications

TERRA062 twice ended its monitoring turn while the controller remained live.
Parent immediately resumed it once, then verified exact kernel identities and
transferred the same job to TERRA064 at18:42UTC. These are retained orchestration
lapses, not scenario failures, product fixes or test retries. TERRA064 monitored
through terminal completion and collected the originals.

19:29:19 is the controller's recorded completion time. The first observation
still saw the controller alive; a later observation approximately19:29:49 saw
both processes dead. Separate wall-clock observation files were not retained,
so that latter time is approximate, not falsely exact. Saved final-status.json
records the post-cleanup state; collection timestamp is19:30:34UTC.
The worker's5741file count was a tool-output line count, corrected by exact
source/destination counts and the independent checksum comparison.

This accepts the combined Stable inner matrix, after the expanded Insiders
gate. It does not complete the goal: fresh Windows freestyle and exact
personal full-package upgrade/launcher/rollback qualification remain required.
