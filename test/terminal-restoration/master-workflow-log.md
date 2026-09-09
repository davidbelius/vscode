# Master workflow log
Compact chronological session log, backfilled on 2026-09-09 from saved reports
since the automatic harness-improvement loop was adopted on September 7.
All timestamps are **UTC**, ordered by the first recorded session time or
stated checkpoint; completion times stay in that session's outcome. `~` means
approximate and `by` means a verified checkpoint, not a known start time.
Missing seconds/start/end times are not invented.
`REPAIR` = formal trigger/reopening; `IMPROVE` = isolated/proactive work or a
subsession, not an extra formal activation; `RETRO` = a missed trigger found
later. `TERRA` = a bounded Terra medium assignment, including reused workers.
`STAGE` = a major workflow checkpoint. RED means an established product-test
failure, not a harness failure. Qualification and focused passes are not full
acceptance. Linux → SSH remains user-disabled.
`2026-09-07 21:46       H-001      REPAIR `  Adoption session: lifecycle/preflight/cleanup repair qualified by 22:33; automatic loop adopted by then. [Record](harness-lifecycle-hardening-20260907.md)\
`2026-09-07 22:33    by W-001      STAGE  `  Automatic repair/resume adopted; complete TS 0.22.2 candidate restored to test inputs. [Record](harness-lifecycle-hardening-20260907.md)\
`2026-09-07 22:47    by I-001      IMPROVE`  Adoption-session follow-up: cross-release identity/archive-index guards qualified. [Record](harness-lifecycle-hardening-20260907.md#cross-release-preflight-audit--2247-utc)\
`2026-09-07 23:07:40    W-002      STAGE  `  Historical Stable local full27 PASS; Windows run later interrupted for harness repair. [Progress](master-workflow-progress.md)\
`2026-09-07 23:34    ~  H-002      REPAIR `  Desktop test runtime, Stable fixtures and server CLI corrected. [Record](harness-repair-cycle-20260907-2334.md) Qualified Sep 7 23:41:17.\
`2026-09-07 23:42:29    H-003      REPAIR `  Missing Insiders publish counter; real package PASS. [Record](harness-repair-cycle-20260907-2334.md#next-trigger--234229-utc) Qualified Sep 7 23:52:23.\
`2026-09-08 00:07:34    I-002      IMPROVE`  Cross-run tmux namespace contamination repaired without weakening client counts. [Record](harness-session-isolation-20260908.md) (00:07:34–00:23:22; Windows continued in H-004)\
`2026-09-08 00:30:51    H-004      REPAIR `  Workspace lookup, shadow menus, rename sequencing and profile isolation qualified. [Record](harness-workspace-lookup-20260908.md) Qualified Sep 8 01:11:24.\
`2026-09-08 01:46:57    W-003      STAGE  `  Insiders local full28 PASS; subsequent Windows investigation reaches native process-loss RED by 03:52. [Progress](master-workflow-progress.md)\
`2026-09-08 03:12:29 ~  H-005      REPAIR `  Exact command selection and build-dependency probes repaired; both lanes PASS. [Record](harness-command-palette-repair-20260908.md) Qualified Sep 8 03:37:44.\
`2026-09-08 03:47:31    I-003      IMPROVE`  Diagnostic typing missed focus; explicit focus verification added. [Record](harness-command-palette-repair-20260908.md) (03:47:31–~03:50)\
`2026-09-08 04:13:20    I-004      IMPROVE`  Single-terminal toolbar differed from multi-row list; observer corrected. [Record](harness-single-toolbar-label-repair-20260908.md) (04:13:20; continued in H-006)\
`2026-09-08 04:17:58    I-005      IMPROVE`  Missing generated Electron declarations; source prerequisite repair. [Record](harness-electron-typings-repair-20260908.md) (04:17:58; continued in H-006)\
`2026-09-08 04:20:17    H-006      REPAIR `  Single-terminal labels and interrupted-child cleanup qualified. [Record](harness-repair-cycle-20260908-0420.md) Qualified Sep 8 04:36:51.\
`2026-09-08 04:21:56    I-006      IMPROVE`  Direct-child cancellation/reaping qualified with real process and GUI checks. [Record](harness-direct-child-cleanup-repair-20260908.md) (04:21:56–04:36:51, within H-006)\
`2026-09-08 04:38:52    W-004      STAGE  `  Workspace-ID independent fix source PASS; later relaunch GUI reduction reaches RED in both lanes by 06:28:50. [Progress](master-workflow-progress.md)\
`2026-09-08 05:06:56    H-007      REPAIR `  Physical packaging dependencies, cache pressure and long Windows requests repaired. [Record](harness-repair-cycle-20260908-0506.md) Qualified Sep 8 05:24:02.\
`2026-09-08 05:26:15    H-008      REPAIR `  Build cache scope, server recipe, Windows copy and output checks qualified. [Record](harness-repair-cycle-20260908-0526.md) Qualified Sep 8 06:07:36.\
`2026-09-08 06:11    ~  H-009      REPAIR `  Invalid closed-window PTY assumption removed; real relaunch reproducer reaches product RED. [Record](harness-repair-cycle-20260908-0611.md) Qualified Sep 8 06:28:50.\
`2026-09-08 07:11    ~  H-010      REPAIR `  Diagnostic console output violated test contract; parser guard and diagnosis qualified. [Record](harness-repair-cycle-20260908-0711.md) Qualified Sep 8 07:19:17.\
`2026-09-08 07:41    ~  H-011      REPAIR `  Reopened cache repair: dependency donor pages and Windows staging covered. [Record](harness-repair-cycle-20260908-0741.md) Qualified Sep 8 08:01:35.\
`2026-09-08 09:08    by I-007      IMPROVE`  Proactive terminal/PTY log coverage; later omission reopened as H-012. [Record](harness-terminal-log-coverage-20260908.md)\
`2026-09-08 09:25:01    H-012      REPAIR `  Reopened log coverage: filtering dropped the actual terminal warning. [Record](harness-repair-cycle-20260908-0925.md) Qualified Sep 8 09:32:24.\
`2026-09-08 09:48:25    H-013      REPAIR `  Native Settings scope/coordinates and quoted observations repaired. [Record](harness-repair-cycle-20260908-0948.md) Qualified Sep 8 10:05:32.\
`2026-09-08 10:13:26    H-R01      RETRO  `  Missed trigger recognized at 11:21: screenshot misread, not a product bug; corrected from original evidence. [Record](missing-pty-initial-output-observation-20260908.md)\
`2026-09-08 11:09    ~  H-014      REPAIR `  Sparse worktree constructor qualified; invalid empty-index commit retained separately. [Record](harness-repair-cycle-20260908-1109.md) End time not recorded.\
`2026-09-08 11:19:45    W-005      STAGE  `  Causal missing-PTY and ordinary-revival focused controls PASS; false blank-output claim withdrawn. [Observation](missing-pty-initial-output-observation-20260908.md)\
`2026-09-08 14:04    ~  H-015      REPAIR `  Reopened label-whitespace observer repair; both native GUI controls qualified. [Record](harness-repair-cycle-20260908-1404.md) Qualified Sep 8 14:23:16.\
`2026-09-08 14:30    ~  H-016      REPAIR `  Checked sparse source-add helper replaces invalid Git option; real fixtures PASS. [Record](harness-repair-cycle-20260908-1430.md) End time not recorded.\
`2026-09-08 14:47    ~  H-017      REPAIR `  Electron declaration URL and optional trace arguments corrected. [Record](harness-repair-cycle-20260908-1447.md) Qualified Sep 8 14:49:41.\
`2026-09-08 14:50:28    H-018      REPAIR `  Reopened dependency-cache/memory preparation; original refusals retained. [Record](harness-repair-cycle-20260908-1450.md) Qualified Sep 8 14:59:19.\
`2026-09-08 15:13:01    H-019      REPAIR `  Shared event/backend fixtures repaired; intended snapshot assertion remains RED. [Record](harness-repair-cycle-20260908-1513.md) Qualified Sep 8 15:27:54.\
`2026-09-08 16:01    ~  H-020      REPAIR `  Reopened Electron declaration staging; full source gate PASS. [Record](harness-repair-cycle-20260908-1601.md) Qualified Sep 8 16:05:57.\
`2026-09-08 16:45    ~  H-021      REPAIR `  Windows configuration transport and matching-server setup qualified after failed retries. [Record](harness-repair-cycle-20260908-1645.md) Qualified Sep 8 17:09:59.\
`2026-09-08 19:22    by W-006      STAGE  `  Two defects in our Stable composition/backport confirmed; not new upstream or TS bugs. [Audit](stable-readiness-guard-composition-audit-20260908.md)\
`2026-09-08 20:38    by W-007      STAGE  `  Both full32 release-line matrices completed; fresh Windows freestyle finds profile-focus failure. [Progress](master-workflow-progress.md)\
`2026-09-08 20:38:02    H-022      REPAIR `  Reopened source-memory repair; default 1 GiB source checks reach expected RED. [Record](harness-repair-cycle-20260908-2038.md) Qualified Sep 8 20:41:16.\
`2026-09-08 21:05:59    I-008      IMPROVE`  New fixture preflight guard shadowed an existing error; guard order repaired. [Checkpoint](master-workflow-progress.md) (21:05:59; qualified by 21:18)\
`2026-09-08 21:23:36    I-008b     IMPROVE`  Custom-PTY acknowledgement fixture missed close notification; source requalification PASS. [Record](contributed-profile-focus-fix.md) (21:23:36–21:28:26)\
`2026-09-08 21:48    ~  H-023      REPAIR `  Staged module path, shared log reader and Bash installer invocation qualified. [Record](harness-repair-cycle-20260908-2148.md) Qualified Sep 8 by 21:52.\
`2026-09-08 23:21:09    W-008      STAGE  `  Focus integration 966: local full33 PASS; Windows still pending. [Progress](master-workflow-progress.md)\
`2026-09-08 23:29    ~  H-024      REPAIR `  Reopened screenshot interpretation repair; original-resolution evidence checks added. [Record](harness-repair-cycle-20260908-2329.md) Qualified Sep 8 by 23:44.\
`2026-09-09 01:13:15    W-008b     STAGE  `  Focus integration 966: Windows full33 PASS; cursor observation still unresolved. [Progress](master-workflow-progress.md)\
`2026-09-09 01:54:40    I-009      IMPROVE`  UTF-16 bounded build-log tail corrected; running job not restarted. [Record](harness-log-tail-encoding-20260909.md) (01:54:40–01:57:54)\
`2026-09-09 02:10:30    H-025      REPAIR `  Memory planning margin and package output-path checks qualified. [Record](harness-repair-cycle-20260909-0210.md) Qualified Sep 9 by 02:22.\
`2026-09-09 02:46:50    I-010      IMPROVE`  Hidden build console qualified; recurrence later reopened as H-027. [Record](harness-background-console-20260909.md) (02:46:50–03:04:45)\
`2026-09-09 03:45:54    I-011      IMPROVE`  Private Readline control builds repaired; system shell untouched. [Record](harness-readline-control-build-20260909.md) (03:45:54–03:49:14)\
`2026-09-09 03:58:19    H-026      REPAIR `  Shortcut normalization qualified through local and Windows native input/cleanup. [Record](harness-repair-cycle-20260909-0358.md) Qualified Sep 9 04:25:37.\
`2026-09-09 05:35    ~  H-027      REPAIR `  Reopened console interference repair; noninteractive build tasks coexist with GUI. [Record](harness-repair-cycle-20260909-0535.md) Qualified Sep 9 by 05:57.\
`2026-09-09 06:10    by W-009      STAGE  `  Native cursor/resize reduction, upstream/dependency controls and independent Insiders fix completed. [Progress](master-workflow-progress.md)\
`2026-09-09 06:38:46    I-012      IMPROVE`  Fresh remote server lacked TS; explicit installation and preflight qualified. [Record](harness-remote-extension-prerequisite-20260909.md) (06:38:46–06:42:06)\
`2026-09-09 07:02:06    W-010      STAGE  `  Insiders e2db: local full34 PASS; Windows still pending. [Checklist](current-candidate-release-checklist-20260908.md)\
`2026-09-09 08:04:47    I-013      IMPROVE`  Two broken Windows cache junctions repaired; full copy PASS. [Record](harness-windows-cache-directories-20260909.md) (08:04:47–08:24:23)\
`2026-09-09 08:33:33    W-010b     STAGE  `  Insiders e2db: Windows full34 PASS; both enabled lanes complete, independent Stable backports authorized. [Checklist](current-candidate-release-checklist-20260908.md)\
`2026-09-09 08:50:45    W-011      STAGE  `  Independent Stable tab-list: raw RED, fixed source and local focused GUI PASS. [Progress](master-workflow-progress.md)\
`2026-09-09 09:05:25    W-012      STAGE  `  Pseudoterminal disposal: raw Stable source RED; exact upstream PR qualification required. [Record](stable-pseudoterminal-disposal-observation-20260909.md)\
`2026-09-09 09:40    ~  H-028      REPAIR `  Checked helper dispatch, file-use inspection and source replacement qualified. [Record](harness-repair-cycle-20260909-0940.md) Qualified Sep 9 09:51:01.\
`2026-09-09 09:53:49 ~  H-029      REPAIR `  UTF-8 archive inventory and PowerShell JSON-array handling repaired. [Record](harness-repair-cycle-20260909-0954.md) Qualified Sep 9 10:17:53.\
`2026-09-09 10:23:11    H-030      REPAIR `  Git-archive CRLF hash pin corrected; Terra ran both qualification smokes. [Record](harness-repair-cycle-20260909-1023.md) Qualified Sep 9 10:45:03.\
`2026-09-09 10:23:11    TERRA-001  TERRA  `  Exact PR333397 source trial + authorized repair qualification: Initial hash failure escalated; low-disk dispatch prevented; two smokes + 3 source tests PASS. [Record](model-routing-trial-20260909.md) (first recorded attempt 10:23:11; verified by 10:53:30)\
`2026-09-09 10:33    ~  W-013      STAGE  `  Urgent disk recovery: under 1 GB → 11.1 GB free; verified archives, sources/profiles preserved. [Recovery](package-archive-recovery-20260908.md)\
`2026-09-09 10:52:26    W-012b     STAGE  `  Exact upstream PR333397: three source tests PASS, Terra report independently reviewed; no GUI acceptance. [Record](stable-pseudoterminal-disposal-observation-20260909.md)\
`2026-09-09 11:14:09    W-012c     STAGE  `  Faithful independent Stable disposal backport c107: source gate PASS; later product gates remain. [Record](stable-pseudoterminal-disposal-observation-20260909.md)\
`2026-09-09 11:22:07 by I-014      IMPROVE`  Profile-test teardown isolation: raw Insiders still RED; fixed-source qualification pending. [Checkpoint](master-workflow-progress.md) (, by 11:22:07)\
`2026-09-09 11:23:07    W-015      STAGE  `  Stable84b Windows package PASS; remaining independent/combined GUI gates still open. [Evidence](evidence/stable-tab-list-independent-build-windows-20260909-r1/)\
`2026-09-09 11:25:46    TERRA-002  TERRA  `  Monitor existing Stable84b Windows build: PASS build-only; commit/version and executable/workbench hashes verified. [Receipt](evidence/stable-tab-list-independent-build-windows-20260909-r1/terminal-build-verification.json) (11:25:46–11:26:48)\
`2026-09-09 11:30    by W-014      STAGE  `  Terra medium becomes standing prescribed-runner policy; parent retains repairs/design/acceptance. [Policy](model-routing-trial-20260909.md)\
`2026-09-09 11:33:30    TERRA-003  TERRA  `  Stable84b configuration + Windows native cursor GUI: PASS focused-only; payloads unchanged, cleanup complete 11:37:43. [Evidence](evidence/stable-tab-list-independent-focused-windows-20260909-r1/)\
`2026-09-09 11:46    by W-016      STAGE  `  Independent Insiders d466: same RED-proven acknowledgement fixture applied, production unchanged; fixed-source qualification being prepared. [Candidate](harness-candidates/profile-ack-cleanup-insiders-fix-source.json)\
`2026-09-09 11:47       TERRA-004  TERRA  `  Independent Insiders d466 source PASS at 11:50:21; 1,200 broad + 10 storage + 6 API checks, 15 upstream pending; cleanup verified. [Evidence](evidence/source-profile-ack-cleanup-insiders-fix-20260909-r1/)\
`2026-09-09 11:51    by W-017      STAGE  `  Read-only disk audit: 189 GiB under src; three older roots total 56.6 GiB, current donor protected, unique old commit/diff require preservation; no deletion. [Audit](archsurface-source-disk-audit-20260909.md)\
`2026-09-09 12:05:38    W-018      POLICY `  Added 100 GiB ArchSurface free-space floor, peak-write budget and 60-second monitoring; host and container both report about 301 GB available. [Rules](HARNESS.md)\
`2026-09-09 12:09:29    TERRA-005  TERRA  `  Stable acknowledgement fixture: sequential raw 5628 RED / independent 2600 GREEN source qualification assigned, with 100 GiB disk reserve; results pending. [Candidate](harness-candidates/stable-profile-ack-cleanup-fix-source.json)\
`2026-09-09 12:11:29    W-019      POLICY `  Disk override: below 100 GB stop jobs, reclaim safe unused artifacts autonomously, then poll every 60 seconds until space permits automatic resumption. [Rules](HARNESS.md)\
## Accounting and upkeep
Through H-030: **30 formal repair sessions** (Sep 7: 3, including adoption;
Sep 8: 21; Sep 9: 6), plus **one retrospective missed trigger**. Retries within
an open cycle and IMPROVE rows are not additional formal activations. All 26
dated repair reports are linked; three older-named reports cover H-001/H-004/
H-005, and H-002/H-003 share a report. Prior failed attempts remain in those
records. Terra sessions so far: TERRA-001 through TERRA-004, same reused worker
`terra_pr333397_trial`; parent reviewed decisive receipts and original images.
Add a timestamped, aligned row when each repair, Terra assignment, major
regression/diagnosis/research/fix, build/matrix, freestyle or recovery session
starts; update its verified completion and brief outcome. Keep **one globally
chronological list, no Markdown tables or empty lines**, one row per entry, with
aligned monospace timestamp/ID/type prefixes and Markdown hard line breaks. Preserve IDs and failures when
adding retrospective entries in their correct time position. Link detail
instead of copying chat, raw logs or stack traces. Parent reviews worker rows
and synchronizes workspace, canonical repository and ArchSurface copies.
