# Master workflow log

Compact chronological session log, backfilled on 2026-09-09 from saved reports
since the automatic harness-improvement loop was adopted on September 7.
All timestamps are **UTC, 2026**, displayed as **MM-DD HH:MM** and ordered by
first recorded session time or stated checkpoint; completion times stay in that session's outcome. `~` means
approximate and `by` means a verified checkpoint, not a known start time.
Full precision stays in linked evidence; unknown start/end times are not invented.
`REPAIR` = formal trigger/reopening; `IMPROVE` = isolated/proactive work or a
subsession, not an extra formal activation; `RETRO` = a missed trigger found
later. `TERRA` = a bounded Terra medium assignment, including reused workers.
`STAGE` = a major workflow checkpoint. RED means an established product-test
failure, not a harness failure. Qualification and focused passes are not full
acceptance. Linux → SSH remains user-disabled.

| Type | Time (UTC) | ID | Outcome / evidence |
| :--- | :--- | :--- | :--- |
| REPAIR  | 09-07 21:46    | H-001     | Adoption session: lifecycle/preflight/cleanup repair qualified by 22:33; automatic loop adopted by then. [Record](harness-lifecycle-hardening-20260907.md) |
| STAGE   | 09-07 22:33 by | W-001     | Automatic repair/resume adopted; complete TS 0.22.2 candidate restored to test inputs. [Record](harness-lifecycle-hardening-20260907.md) |
| IMPROVE | 09-07 22:47 by | I-001     | Adoption-session follow-up: cross-release identity/archive-index guards qualified. [Record](harness-lifecycle-hardening-20260907.md#cross-release-preflight-audit--2247-utc) |
| STAGE   | 09-07 23:07    | W-002     | Historical Stable local full27 PASS; Windows run later interrupted for harness repair. [Progress](master-workflow-progress.md) |
| REPAIR  | 09-07 23:34 ~  | H-002     | Desktop test runtime, Stable fixtures and server CLI corrected. [Record](harness-repair-cycle-20260907-2334.md) Qualified Sep 7 23:41. |
| REPAIR  | 09-07 23:42    | H-003     | Missing Insiders publish counter; real package PASS. [Record](harness-repair-cycle-20260907-2334.md#next-trigger--234229-utc) Qualified Sep 7 23:52. |
| IMPROVE | 09-08 00:07    | I-002     | Cross-run tmux namespace contamination repaired without weakening client counts. [Record](harness-session-isolation-20260908.md) (00:07–00:23; Windows continued in H-004) |
| REPAIR  | 09-08 00:30    | H-004     | Workspace lookup, shadow menus, rename sequencing and profile isolation qualified. [Record](harness-workspace-lookup-20260908.md) Qualified Sep 8 01:11. |
| STAGE   | 09-08 01:46    | W-003     | Insiders local full28 PASS; subsequent Windows investigation reaches native process-loss RED by 03:52. [Progress](master-workflow-progress.md) |
| REPAIR  | 09-08 03:12 ~  | H-005     | Exact command selection and build-dependency probes repaired; both lanes PASS. [Record](harness-command-palette-repair-20260908.md) Qualified Sep 8 03:37. |
| IMPROVE | 09-08 03:47    | I-003     | Diagnostic typing missed focus; explicit focus verification added. [Record](harness-command-palette-repair-20260908.md) (03:47–~03:50) |
| IMPROVE | 09-08 04:13    | I-004     | Single-terminal toolbar differed from multi-row list; observer corrected. [Record](harness-single-toolbar-label-repair-20260908.md) (04:13; continued in H-006) |
| IMPROVE | 09-08 04:17    | I-005     | Missing generated Electron declarations; source prerequisite repair. [Record](harness-electron-typings-repair-20260908.md) (04:17; continued in H-006) |
| REPAIR  | 09-08 04:20    | H-006     | Single-terminal labels and interrupted-child cleanup qualified. [Record](harness-repair-cycle-20260908-0420.md) Qualified Sep 8 04:36. |
| IMPROVE | 09-08 04:21    | I-006     | Direct-child cancellation/reaping qualified with real process and GUI checks. [Record](harness-direct-child-cleanup-repair-20260908.md) (04:21–04:36, within H-006) |
| STAGE   | 09-08 04:38    | W-004     | Workspace-ID independent fix source PASS; later relaunch GUI reduction reaches RED in both lanes by 06:28. [Progress](master-workflow-progress.md) |
| REPAIR  | 09-08 05:06    | H-007     | Physical packaging dependencies, cache pressure and long Windows requests repaired. [Record](harness-repair-cycle-20260908-0506.md) Qualified Sep 8 05:24. |
| REPAIR  | 09-08 05:26    | H-008     | Build cache scope, server recipe, Windows copy and output checks qualified. [Record](harness-repair-cycle-20260908-0526.md) Qualified Sep 8 06:07. |
| REPAIR  | 09-08 06:11 ~  | H-009     | Invalid closed-window PTY assumption removed; real relaunch reproducer reaches product RED. [Record](harness-repair-cycle-20260908-0611.md) Qualified Sep 8 06:28. |
| REPAIR  | 09-08 07:11 ~  | H-010     | Diagnostic console output violated test contract; parser guard and diagnosis qualified. [Record](harness-repair-cycle-20260908-0711.md) Qualified Sep 8 07:19. |
| REPAIR  | 09-08 07:41 ~  | H-011     | Reopened cache repair: dependency donor pages and Windows staging covered. [Record](harness-repair-cycle-20260908-0741.md) Qualified Sep 8 08:01. |
| IMPROVE | 09-08 09:08 by | I-007     | Proactive terminal/PTY log coverage; later omission reopened as H-012. [Record](harness-terminal-log-coverage-20260908.md) |
| REPAIR  | 09-08 09:25    | H-012     | Reopened log coverage: filtering dropped the actual terminal warning. [Record](harness-repair-cycle-20260908-0925.md) Qualified Sep 8 09:32. |
| REPAIR  | 09-08 09:48    | H-013     | Native Settings scope/coordinates and quoted observations repaired. [Record](harness-repair-cycle-20260908-0948.md) Qualified Sep 8 10:05. |
| RETRO   | 09-08 10:13    | H-R01     | Missed trigger recognized at 11:21: screenshot misread, not a product bug; corrected from original evidence. [Record](missing-pty-initial-output-observation-20260908.md) |
| REPAIR  | 09-08 11:09 ~  | H-014     | Sparse worktree constructor qualified; invalid empty-index commit retained separately. [Record](harness-repair-cycle-20260908-1109.md) End time not recorded. |
| STAGE   | 09-08 11:19    | W-005     | Causal missing-PTY and ordinary-revival focused controls PASS; false blank-output claim withdrawn. [Observation](missing-pty-initial-output-observation-20260908.md) |
| REPAIR  | 09-08 14:04 ~  | H-015     | Reopened label-whitespace observer repair; both native GUI controls qualified. [Record](harness-repair-cycle-20260908-1404.md) Qualified Sep 8 14:23. |
| REPAIR  | 09-08 14:30 ~  | H-016     | Checked sparse source-add helper replaces invalid Git option; real fixtures PASS. [Record](harness-repair-cycle-20260908-1430.md) End time not recorded. |
| REPAIR  | 09-08 14:47 ~  | H-017     | Electron declaration URL and optional trace arguments corrected. [Record](harness-repair-cycle-20260908-1447.md) Qualified Sep 8 14:49. |
| REPAIR  | 09-08 14:50    | H-018     | Reopened dependency-cache/memory preparation; original refusals retained. [Record](harness-repair-cycle-20260908-1450.md) Qualified Sep 8 14:59. |
| REPAIR  | 09-08 15:13    | H-019     | Shared event/backend fixtures repaired; intended snapshot assertion remains RED. [Record](harness-repair-cycle-20260908-1513.md) Qualified Sep 8 15:27. |
| REPAIR  | 09-08 16:01 ~  | H-020     | Reopened Electron declaration staging; full source gate PASS. [Record](harness-repair-cycle-20260908-1601.md) Qualified Sep 8 16:05. |
| REPAIR  | 09-08 16:45 ~  | H-021     | Windows configuration transport and matching-server setup qualified after failed retries. [Record](harness-repair-cycle-20260908-1645.md) Qualified Sep 8 17:09. |
| STAGE   | 09-08 19:22 by | W-006     | Two defects in our Stable composition/backport confirmed; not new upstream or TS bugs. [Audit](stable-readiness-guard-composition-audit-20260908.md) |
| STAGE   | 09-08 20:38 by | W-007     | Both full32 release-line matrices completed; fresh Windows freestyle finds profile-focus failure. [Progress](master-workflow-progress.md) |
| REPAIR  | 09-08 20:38    | H-022     | Reopened source-memory repair; default 1 GiB source checks reach expected RED. [Record](harness-repair-cycle-20260908-2038.md) Qualified Sep 8 20:41. |
| IMPROVE | 09-08 21:05    | I-008     | New fixture preflight guard shadowed an existing error; guard order repaired. [Checkpoint](master-workflow-progress.md) (21:05; qualified by 21:18) |
| IMPROVE | 09-08 21:23    | I-008b    | Custom-PTY acknowledgement fixture missed close notification; source requalification PASS. [Record](contributed-profile-focus-fix.md) (21:23–21:28) |
| REPAIR  | 09-08 21:48 ~  | H-023     | Staged module path, shared log reader and Bash installer invocation qualified. [Record](harness-repair-cycle-20260908-2148.md) Qualified Sep 8 by 21:52. |
| STAGE   | 09-08 23:21    | W-008     | Focus integration 966: local full33 PASS; Windows still pending. [Progress](master-workflow-progress.md) |
| REPAIR  | 09-08 23:29 ~  | H-024     | Reopened screenshot interpretation repair; original-resolution evidence checks added. [Record](harness-repair-cycle-20260908-2329.md) Qualified Sep 8 by 23:44. |
| STAGE   | 09-09 01:13    | W-008b    | Focus integration 966: Windows full33 PASS; cursor observation still unresolved. [Progress](master-workflow-progress.md) |
| IMPROVE | 09-09 01:54    | I-009     | UTF-16 bounded build-log tail corrected; running job not restarted. [Record](harness-log-tail-encoding-20260909.md) (01:54–01:57) |
| REPAIR  | 09-09 02:10    | H-025     | Memory planning margin and package output-path checks qualified. [Record](harness-repair-cycle-20260909-0210.md) Qualified Sep 9 by 02:22. |
| IMPROVE | 09-09 02:46    | I-010     | Hidden build console qualified; recurrence later reopened as H-027. [Record](harness-background-console-20260909.md) (02:46–03:04) |
| IMPROVE | 09-09 03:45    | I-011     | Private Readline control builds repaired; system shell untouched. [Record](harness-readline-control-build-20260909.md) (03:45–03:49) |
| REPAIR  | 09-09 03:58    | H-026     | Shortcut normalization qualified through local and Windows native input/cleanup. [Record](harness-repair-cycle-20260909-0358.md) Qualified Sep 9 04:25. |
| REPAIR  | 09-09 05:35 ~  | H-027     | Reopened console interference repair; noninteractive build tasks coexist with GUI. [Record](harness-repair-cycle-20260909-0535.md) Qualified Sep 9 by 05:57. |
| STAGE   | 09-09 06:10 by | W-009     | Native cursor/resize reduction, upstream/dependency controls and independent Insiders fix completed. [Progress](master-workflow-progress.md) |
| IMPROVE | 09-09 06:38    | I-012     | Fresh remote server lacked TS; explicit installation and preflight qualified. [Record](harness-remote-extension-prerequisite-20260909.md) (06:38–06:42) |
| STAGE   | 09-09 07:02    | W-010     | Insiders e2db: local full34 PASS; Windows still pending. [Checklist](current-candidate-release-checklist-20260908.md) |
| IMPROVE | 09-09 08:04    | I-013     | Two broken Windows cache junctions repaired; full copy PASS. [Record](harness-windows-cache-directories-20260909.md) (08:04–08:24) |
| STAGE   | 09-09 08:33    | W-010b    | Insiders e2db: Windows full34 PASS; both enabled lanes complete, independent Stable backports authorized. [Checklist](current-candidate-release-checklist-20260908.md) |
| STAGE   | 09-09 08:50    | W-011     | Independent Stable tab-list: raw RED, fixed source and local focused GUI PASS. [Progress](master-workflow-progress.md) |
| STAGE   | 09-09 09:05    | W-012     | Pseudoterminal disposal: raw Stable source RED; exact upstream PR qualification required. [Record](stable-pseudoterminal-disposal-observation-20260909.md) |
| REPAIR  | 09-09 09:40 ~  | H-028     | Checked helper dispatch, file-use inspection and source replacement qualified. [Record](harness-repair-cycle-20260909-0940.md) Qualified Sep 9 09:51. |
| REPAIR  | 09-09 09:53 ~  | H-029     | UTF-8 archive inventory and PowerShell JSON-array handling repaired. [Record](harness-repair-cycle-20260909-0954.md) Qualified Sep 9 10:17. |
| REPAIR  | 09-09 10:23    | H-030     | Git-archive CRLF hash pin corrected; Terra ran both qualification smokes. [Record](harness-repair-cycle-20260909-1023.md) Qualified Sep 9 10:45. |
| TERRA   | 09-09 10:23    | TERRA-001 | Exact PR333397 source trial + authorized repair qualification: Initial hash failure escalated; low-disk dispatch prevented; two smokes + 3 source tests PASS. [Record](model-routing-trial-20260909.md) (first recorded attempt 10:23; verified by 10:53) |
| STAGE   | 09-09 10:33 ~  | W-013     | Urgent disk recovery: under 1 GB → 11.1 GB free; verified archives, sources/profiles preserved. [Recovery](package-archive-recovery-20260908.md) |
| STAGE   | 09-09 10:52    | W-012b    | Exact upstream PR333397: three source tests PASS, Terra report independently reviewed; no GUI acceptance. [Record](stable-pseudoterminal-disposal-observation-20260909.md) |
| STAGE   | 09-09 11:14    | W-012c    | Faithful independent Stable disposal backport c107: source gate PASS; later product gates remain. [Record](stable-pseudoterminal-disposal-observation-20260909.md) |
| IMPROVE | 09-09 11:22 by | I-014     | Profile-test teardown isolation: raw Insiders still RED; fixed-source qualification pending. [Checkpoint](master-workflow-progress.md) (, by 11:22) |
| STAGE   | 09-09 11:23    | W-015     | Stable84b Windows package PASS; remaining independent/combined GUI gates still open. [Evidence](evidence/stable-tab-list-independent-build-windows-20260909-r1/) |
| TERRA   | 09-09 11:25    | TERRA-002 | Monitor existing Stable84b Windows build: PASS build-only; commit/version and executable/workbench hashes verified. [Receipt](evidence/stable-tab-list-independent-build-windows-20260909-r1/terminal-build-verification.json) (11:25–11:26) |
| STAGE   | 09-09 11:30 by | W-014     | Terra medium becomes standing prescribed-runner policy; parent retains repairs/design/acceptance. [Policy](model-routing-trial-20260909.md) |
| TERRA   | 09-09 11:33    | TERRA-003 | Stable84b configuration + Windows native cursor GUI: PASS focused-only; payloads unchanged, cleanup complete 11:37. [Evidence](evidence/stable-tab-list-independent-focused-windows-20260909-r1/) |
| STAGE   | 09-09 11:46 by | W-016     | Independent Insiders d466: same RED-proven acknowledgement fixture applied, production unchanged; fixed-source qualification being prepared. [Candidate](harness-candidates/profile-ack-cleanup-insiders-fix-source.json) |
| TERRA   | 09-09 11:47    | TERRA-004 | Independent Insiders d466 source PASS at 11:50; 1,200 broad + 10 storage + 6 API checks, 15 upstream pending; cleanup verified. [Evidence](evidence/source-profile-ack-cleanup-insiders-fix-20260909-r1/) |
| STAGE   | 09-09 11:51 by | W-017     | Read-only disk audit: 189 GiB under src; three older roots total 56.6 GiB, current donor protected, unique old commit/diff require preservation; no deletion. [Audit](archsurface-source-disk-audit-20260909.md) |
| POLICY  | 09-09 12:05    | W-018     | Added 100 GiB ArchSurface free-space floor, peak-write budget and 60-second monitoring; host and container both report about 301 GB available. [Rules](HARNESS.md) |
| TERRA   | 09-09 12:09    | TERRA-005 | Stable raw 5628: exactly 3 expected REDs; independent 2600: all source gates PASS at 12:13, clean teardown, disk >299 GB; parent reviewed. [Evidence](evidence/source-stable-profile-ack-cleanup-fix-20260909-r1/) |
| POLICY  | 09-09 12:11    | W-019     | Disk override: below 100 GB stop jobs, reclaim safe unused artifacts autonomously, then poll every 60 seconds until space permits automatic resumption. [Rules](HARNESS.md) |
| STAGE   | 09-09 12:16    | W-020     | Independent Stable profile source qualified; preparing matching Linux/Windows packages from canonical 2600 archive, with separate disposal fix excluded. [Backport](stable-contributed-profile-focus-backport.md) |
| TERRA   | 09-09 12:17    | TERRA-006 | Independent Stable2600 Windows cache staging and package build assigned; exact canonical archive, fresh root, no GUI acceptance yet. [Manifest](harness-candidates/stable-profile-focus-independent-windows-source.json) |
| TERRA   | 09-09 12:19    | TERRA-007 | Independent Stable2600 Linux desktop and matching server PASS by 12:37; exact payload identities verified, disk >286 GB; parent reviewed. [Evidence](evidence/build-stable-profile-independent-server-20260909-r1/) |
| IMPROVE | 09-09 12:20    | I-015     | Delegated cache HEAD gate corrected with canonical file validation; same-task ownership reinforced; staging completed without a build retry. [Record](harness-delegated-build-handoff-20260909.md) |
| TERRA   | 09-09 12:43    | TERRA-008 | Matching Stable2600 server installation and independent local profile GUI check assigned; Windows package still monitored separately. [Manifest](harness-candidates/stable-profile-focus-independent-gui.json) |

## Accounting and upkeep

Through H-030: **30 formal repair sessions** (Sep 7: 3, including adoption;
Sep 8: 21; Sep 9: 6), plus **one retrospective missed trigger**. Retries within
an open cycle and IMPROVE rows are not additional formal activations. All 26
dated repair reports are linked; three older-named reports cover H-001/H-004/
H-005, and H-002/H-003 share a report. Prior failed attempts remain in those
records. Terra sessions: TERRA-001 through TERRA-008; package/GUI work is ongoing.
The parent reviews decisive receipts and original images before acceptance.
Add a timestamped, aligned row when each repair, Terra assignment, major
regression/diagnosis/research/fix, build/matrix, freestyle or recovery session
starts; update its verified completion and brief outcome. Keep **one globally
chronological Markdown table**, with type first, compact time, stable ID and
linked outcome columns. Keep entries consecutive, without empty rows. Use blank
lines only around headings, paragraphs and the table for correct rendering.
Preserve IDs and failures when
adding retrospective entries in their correct time position. Link detail
instead of copying chat, raw logs or stack traces. Parent reviews worker rows
and synchronizes workspace, canonical repository and ArchSurface copies.
