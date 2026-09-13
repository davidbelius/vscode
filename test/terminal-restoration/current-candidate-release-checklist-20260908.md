# Current candidate release checklist — 2026-09-08

This is a pending acceptance checklist, not installation advice or a release
announcement. See `MATRIX-VALIDATION-STATUS.md` for historical accepted builds
and `master-workflow-progress.md` plus identity-checked controller status for
current runs.

## Pinned inputs

September13 19:35UTC current checkpoint (supersedes the historical candidate
paragraphs below): Insiders runtimee2db3a2bc771fab9264e42e8dac669369c65b6fb
passed expanded35-check full matrices in both enabled lanes; see
`insiders-expanded-matrix-acceptance-20260913.md`. Independent Stable profile,
resize and upstream disposal backports passed their source/focused GUI gates.
The current combined Stable runtime is
`63bb58a8cd6ee2fe607d3b282a523fb296f7390d`, branch
`stable/integration-terminal-restoration-disposal-current`.
Its source gate and Linux desktop/server packages now pass; a fresh matching
server with the pinned native-first0.22.2 extension is installed. Windows source,
package and compatibility qualification passed. Both combined focused GUI lanes
and both full35 matrices passed with parent review of original evidence.
See `stable-expanded-matrix-acceptance-20260913.md`. A fresh parent-driven
Windows freestyle round is starting; exact personal handoff remains pending.
Passing the inner matrices alone does not complete the master workflow.
See `stable-disposal-integration-20260913.md` and `master-workflow-progress.md`.
The historical personal installers below still do not install this candidate.

Update23:44UTC: the32-case f884/50fa matrices below passed, but subsequent
Windows GUI exploration exposed contributed-profile creation/focus ordering.
The new native minimal fixture now proves RED on raw Insiders production
(test branchf7de0d02fdfb66cf37722476a2cbfc97a4c4ff3a), without Terminal Sessions
setup or activation. Separate diagnosis and both research gates are documented
in the contributed-profile-focus notes; no credible current solving PR was found.

The independent fix8241f4027d6d00e2f5b7886b8276c24d9fe9160d passes source and
local GUI checks; its Windows focused GUI passed23:48:41 with its own smoke
and no Terminal Sessions setup/activation. Integration966d68056426fd743750419c9b876f13e4422486
combines only that fix andf884. Source1259Electron/15pending+11storage+6API,
Linux desktop/server package and local focused GUI checks pass. The full33-case
local matrix passed23:21:09. Its Windows package passed23:26:21, configuration
passed23:45:23, focused GUI PASS23:52:18. Windows integration full33 matrix
PASS September9 01:13:15UTC,4776.6seconds, including its own smoke and final
cleanup; controller2272167/start37519685 and child2274707 are gone. Evidence:
`evidence/contributed-profile-focus-integration-full-windows-20260908-r1`.
There is no new Stable focus branch yet. The
separate hint/prompt-resize observation and its candidate-PR gate remain open.
September9 reduction: `test/terminal-cursor-tab-list-resize-current` now contains
an unchanged native GUI regression that fails on raw Windows→RemoteSSH44→36
and passes locally44→44, without Terminal Sessions, tmux, a test extension,
typing or restoration. Exact PR334344 head6343813675e also fails on Windows
and passes locally; its base4e7455b0774 also passes locally and fails on Windows.
The candidate-PR check is complete: PR334344 does not fix this regression.
Separate cursor diagnosis branch starts at966. The causal Readline issue is
confirmed by exact parent/head shell controls and a Windows GUI pass with the
private upstream-fixed library. No system library was changed. A new independent
VS Code mitigation avoids the unnecessary transient equal-split resize:
`fix/terminal-tab-list-transient-resize-current`, tested commit
bea1e03ff38b1e09c1869432e83aac9bdc0a88b2. Its source gate and local packaged GUI
pass; Windows package and native GUI44→44 passed, final cleanup05:53:04.
Original physical images and actual system-Readline mappings were verified.
The new canonical27-fix combination is
`integration/terminal-restoration-tab-list-resize-current`,
e2db3a2bc771fab9264e42e8dac669369c65b6fb. Its source gate passed06:11:37:
1265Electron tests,15pending,11storage and6API checks, typecheck/layers/transpile.
Linux desktop/server packages passed06:16:20/06:21:38, and matching server was
installed separately. Windows package passed06:35:59, compatibility configuration
06:38:09, corrected full read-only preflight06:42:06. Missing TS installation in
the first new-server preflight remains a retained setup failure, not a product
result. Local focused cursor/profile checks passed06:26:58. Full local34 passed
07:02:06,2000.3seconds, including own smoke and final cleanup; controller2496143
and child2499006 are gone. Evidence is in
`evidence/cursor-tab-list-integration-full-local-20260909-r1`. The final saved-
workspace early-close images match at SHA256c34a8b6099ac79e0a3799dc8840c1f0e4b1a4ad49fe672c7ff4d45b9e133a19e
and show complete panel/editor prompts. Windows focused r1 passed07:06:25,
229.4seconds with both native regressions, own smoke and cleanup. Original
cursor/profile screenshots inspected. Full34 Windows r1 PASS08:33:33UTC,
5148.6seconds, including its own smoke, frozen-input verification and cleanup;
original controller2572931 and dispatcher2575868 are gone. Final receipts
and selected artifacts are in
`evidence/cursor-tab-list-integration-full-windows-20260909-r1`.
Both enabled Insiders integration gates now pass on runtimee2db. Independent
Stable backports, all new Stable gates and final freestyle/handoff remain.
See`terminal-tab-list-transient-resize-fix.md`.
See `cursor-tab-list-regression.md` and
`cursor-tab-list-upstream-search-20260909.md` for original captures and hashes.
The33-case integration passes do not cover or resolve this new regression;
The full runner now requires this same native cursor stage before all33
existing dispatcher cases; boundary tests and both actual GUI controls qualify
that integration. The new candidate must pass all34 checks in both enabled
lanes before release progression, then the Stable and fresh freestyle gates.
These updates supersede the table's identity only for the new pending Insiders
iteration;50fa is still the last complete Stable inner-matrix candidate, not a
final accepted personal installation.

| Component | Candidate |
| --- | --- |
| Insiders source candidate | `f884968bbeeffc1c7bc850ff14c5b2d1a0393ce7` |
| Insiders branch | `integration/terminal-restoration-fixes-launch-metadata-current` |
| Stable source/package candidate | `50faeb0d141850041688e5fc8f8f97bc05938517` |
| Stable branch | `stable/integration-terminal-restoration-verified-backports-current` |
| Terminal Sessions | `d126675ff9cf2093199006855fc3106a842f9638`, VSIX `0.22.2` |
| VSIX SHA-256 | `9e3cdfe008350a9b8c3e00243016a3fa7382a2cfb815ba01aeb5a576e0883b0c` |
| Expanded GUI harness code | 32 cases, separating causal missing-PTY fallback from ordinary buffer revival; see tooling branch |

September8 16:05UTC update: the full32-case Insiders matrices passed in both
enabled lanes (details below). Stable50fa is a clean combination of accepted612
and the independent live-process, pending-editor, corrected paired-publication,
workspace-ID RPC and original-launch-metadata backports. It excludes the
unaccepted ordinary-terminal readiness experiments, preserves all accepted
production fixes, and restores missing independent/source integration tests.
Its exact manifest is `stable-verified-backports-current.json`; packages and
GUI gates are pending. Historical5c2 is now a retained failing control, not the
current release candidate. Its929 ancestry must not be required in the new
combination: that stack introduced the disproved ordinary-readiness guard.

The Stable nonpersistent-neighbor regression was reproduced in both GUIs and
diagnosed with stock Stable/Insiders controls. The separate cancelled-pair
defect was reproduced on the independent old Stable backport, diagnosed, and
corrected by faithfully retaining the already-tested Insiders contract. Both
research gates are documented for each; no credible solving PR was found.
These are two defects in our own downstream composition/backport, not two new
upstream issues. See the September8 neighbor/paired diagnosis documents.
The paragraphs below describe historical candidate checkpoints where stated;
they do not override these current identities or complete outstanding gates.

The current f884 integration combines the complete cd2813 stack and independent
launch-metadata fix48c8f985e1132fd2ab7a42e97052a6ed185a8f05. Source validation
passed07:33:46 UTC: typecheck/layers/transpile,1256 Electron tests/15pending,
and11 desktop-storage tests. The independent fix passed its source gate at
07:27:06. Both upstream research gates and the separate diagnosis are recorded
in the launch-metadata failure/diagnosis/fix notes. Matching packages and the
focused and comprehensive GUI gates now pass in both enabled lanes. Final
Stable, fresh freestyle and exact personal-installation acceptance remain pending.
Linux desktop/server packaging passed07:50:04/07:54:35.
Local GUI smoke and all3 focused native cases passed07:59:44, with final panel
and editor screenshots inspected. Windows source preparation passed08:01:35;
Windows packaging passed08:20:57.4685859UTC (task0, no remaining build child),
and isolated Remote-SSH test metadata/payload receipts were verified08:22:20.
Evidence: `evidence/build-launch-metadata-windows-20260908-r1-evidence`.
Its packaged main entry is `./out/main.js`; native source-build updater support
is explicitly disabled, with original product metadata backups retained.
Windows GUI smoke and all3 focused native cases passed08:40:24 in
`~/launch-metadata-focused-windows-20260908-r1`. Both controller and child
are gone. This establishes focused behavior, not comprehensive acceptance.
Use `harness-candidates/insiders-launch-metadata-current.json` for this candidate.

Historical control evidence follows. The previous Insiders package `08c61b7872fd56d98df0270a41294b6c0eea22a4`
is retained as the failing control. The new integration adds the independently
tested workspace-ID RPC correction. Its source gate passed at 04:44:25 UTC
(1245 Electron tests, 15 pending, plus 11 desktop storage tests). Matching
Linux desktop packaging passed at 05:24:00 UTC and matching server packaging
passed at 05:42:23 UTC, with verified commit and payload receipts. The matching
server and verified Terminal Sessions 0.22.2 are installed in the isolated
`.vscode-server-oss-revival-workspace-current` tree. Windows build task
`VSCodeRestoration-Build-cd2813-20260908-r2` passed at 06:04:34 UTC; source,
product and runtime payload receipts are in
`evidence/build-revival-workspace-windows-20260908-r2-evidence`.
The native local panel→editor focused round trip passed at 06:03:12 UTC,
including its mandatory GUI smoke; final screenshot inspected. The matching
Windows focused round trip also passed (run finished06:28:50); full GUI
acceptance and the metadata/fallback question remain pending. The candidate
manifest is `harness-candidates/insiders-revival-workspace-current.json`.
At that historical checkpoint, Stable had not received the workspace-RPC or
launch-metadata corrections. Both independent backports now pass source checks
and are included in50fa; their final packaged Stable GUI gates remain pending.

Both integration candidates contain their previously accepted twenty-fix
stacks: Insiders `84c146ee963` and Stable `6129346e66b`. The historical5c2
candidate additionally required929a75ede56. The new50fa manifest instead pins
the independently verified backports; importing929 would reintroduce the
disproved ordinary-readiness experiment. Do not drop existing fixes when
combining branches; the production parity audit and restored editor title
assertions specifically check this boundary.

Source validation passed on both lines. Stable's test-only fixture revision
`ce33698d5649d1679d20d6b042fe6c0e89fe645a` changes no production code relative
to its packaged candidate. Preserve the source receipts under
`evidence/source-validation-20260907` rather than relabeling the package.

## Remaining gates

- [x] Correct the inactive-panel inspection error: original966 mixed/native
  frames already contain the complete prompt. Original-resolution inspection,
  pixel receipts and a separate native GUI close/reopen physical capture
  confirm this. No product fix or changed assertion; see
  `inactive-panel-restoration-observation-20260908.md` and repair2329.

- [x] Stable50fa matching Linux desktop/server and Windows packages built and
  payload identities verified; Windows server compatibility qualified by
  smoke r3 at17:09:59. See repair1645 for two failed setup attempts and guards.
- [x] Stable local focused11cases across r1/r2, plus native nonpersistent-neighbor
  control r2 (17:14:09 cleanup). Final screenshots and original-session identities
  inspected. These do not substitute for the full32-case matrix.
- [x] Stable Windows native nonpersistent-neighbor control r1:17:20:41 cleanup,
  names/one-client/original-shell checks pass; CDP and native desktop frames inspected.
- [x] Stable Windows focused11cases: r1 PASS17:48:48,1673.7seconds, including
  its own GUI smoke and cleanup; controller1893887 and child1896301 gone.
  Evidence copied; placement/relaunch/timing/fallback/buffer/early-close final
  frames inspected, including missing-PTY native Windows capture. Early-close
  first and no-input5s frames are identical and both show complete prompts.
- [x] Qualify the namespace, saved-workspace lookup, profile-menu observation,
  creation readiness and run-profile isolation repairs in both enabled lanes.
  See `harness-workspace-lookup-20260908.md`.
- [x] Resolve the native restored-terminal relaunch profile failure (manual
  and automated local+Windows GUI RED on cd2813; upstream source API RED at
  e674, and minimal Windows panel-only GUI RED). Preserve the
  separate missing-PTY coverage question and both research gates. See
  `restored-terminal-relaunch-profile-failure-20260908.md`. Independent/source
  and focused GUI fixes now pass on both release lines in both enabled lanes;
  remaining full Stable and freestyle acceptance are tracked separately below.
- [x] Upstream source RED, two upstream research gates, separate diagnosis,
  independent launch-metadata fix and integration source validation. See
  `restored-terminal-launch-metadata-fix-20260908.md`; not GUI acceptance.
- [x] Build and verify matching f884 Linux desktop/server and Windows packages,
  then run both focused panel/editor relaunch regressions in both enabled lanes.
- [x] Full expanded 32-case Insiders local matrix: f884 completed all32 cases
  plus smoke at13:37:35 UTC,2783.5seconds, in
  `~/launch-metadata-full-local-20260908-r2`. Cleanup passed, both processes
  exited, no recorded harness failure or command-log failure/timeout marker.
  Complete case evidence/status copied to the workspace. Historical evidence:
  the earlier f884 run completed09:13:45 UTC,31/31 PASS in1890.9 seconds:
  `~/launch-metadata-full-local-20260908-r1`. Evidence copied; controller/child
  gone. Its missing-PTY causal coverage gap was addressed by the strengthened
  focused tests and the now-completed full32-case runs on both enabled lanes.
  Strengthened focused local coverage passed11:19:45 in
  `~/missing-pty-causal-local-20260908-r1`; fallback screenshots were inspected
  and the original shell/one-client/failed-attachment evidence verified.
  Windows focused qualification passed11:28:52 in
  `~/missing-pty-causal-windows-20260908-r1`, both cases and smoke passing;
  fallback OS/CDP and ordinary-revival screenshots inspected, no anomaly.
  Keep full32-case reruns separate
  from these focused passes. The earlier alleged blank surface was a mistaken
  interpretation of original screenshots, corrected in the observation note;
  it is not an established rendering defect.
  Historical
  control result: 28/28 passed at 01:46:57 UTC,
  `~/master-complete-insiders-local-20260908-r2`; 2035.8 seconds, no harness
  failures. Receipts/artifacts: `evidence/master-complete-insiders-local-20260908-r2`.
- [x] Full expanded Insiders Windows 11 → Remote SSH matrix: f884 completed
  all32 cases plus smoke at12:50:07 UTC,4768.2seconds, with no recorded harness
  failures and successful cleanup. Run`~/launch-metadata-full-windows-20260908-r1`;
  complete case evidence/status copied to the workspace, full profiles retained
  on the test hosts. This does not close the warning-tooltip follow-up or
  replace the remaining Stable/freestyle/personal gates.
- [x] Diagnose the Stable-only readiness-guard composition defect through real
  GUI RED in both enabled lanes, isolated source RED, diagnosis and stock
  Stable/Insiders controls. See `stable-nonpersistent-neighbor-regression-20260908.md`.
  The corrected combination still needs its matching packaged GUI reruns.
- [x] Source checks on final Stable integration and restored independent
  live-process/pending-editor test coverage.
- [x] Full expanded Stable local matrix:50fa, all32 cases plus GUI smoke PASS
  at18:22:19UTC,1951.0seconds, in
  `~/stable-verified-backports-full-local-20260908-r1`. Controller1918710,
  matrixchild1920810 and smokechild1918771 are gone. No recorded harness
  failure or command-log failure/timeout marker. Final evidence copied;
  missing-PTY, buffer, close timing, relaunch, profile-menu and Terminal
  Sessions evolving-layout final screenshots inspected. The final mixed
  early-close first/no-input5s frames match and show complete prompts:
  SHA256`df7cc4ac955abe926647ccba729cc4d966b2ff0cbf7dcda4e65b3d3ef14dbf77`.
  Cases without stored screenshots are not claimed visually inspected; their
  GUI/topology/session assertions remain separate evidence. Windows full,
  fresh freestyle and exact personal installation are still required.
- [x] Audit and independently correct the Stable paired-snapshot backport
  against the existing Insiders cancellation contract:3a4 source checks pass.
  See `stable-paired-snapshot-diagnosis-20260908.md`; final packaged integration
  and all GUI gates remain separate requirements.
- [x] Full expanded Stable Windows 11 → Remote SSH matrix:50fa, all32 cases
  plus its4-cycle GUI smoke PASS19:46:21UTC,4685.5seconds, in
  `~/stable-verified-backports-full-windows-20260908-r1`. Controller1990585,
  matrixchild1992893 and smokechild1990669 are gone; scoped cleanup completed.
  Final evidence copied. No recorded harness failure or command-log harness
  failure/traceback/timeout marker. Final hard/graceful Terminal Sessions,
  profile-dropdown and all three early-close screenshots were inspected, in
  addition to the earlier native title/location/relaunch/fallback frames.
  The final saved-workspace first/no-input5s frames are identical and show
  complete panel/editor prompts:SHA256
  `694df75a8ec6415cd1b3a5d102a064ab3c500d484c1e6226680328ab8a9095ac`.
  Cases without stored screenshots are not claimed manually image-inspected;
  their GUI/topology and original-session assertions passed separately.
  This completes both enabled full Stable gates, not freestyle or handoff.
- [ ] Fresh Windows GUI freestyle on the same final Stable candidate and VSIX:
  include default-profile plain `+` creation as well as dropdown creation,
  varied renames, placement/splits, Save Workspace As, Reload Window, and full
  native close/reopen; inspect visible topology and exact tmux identities.
- [x] Inspect the reproduced yellow restored-editor warning using native hover.
  Controlled Windows run finished13:57:46: Git requests relaunch to contribute
  its authentication environment. Original tmux client/pane/shell survived.
  See `terminal-environment-warning-observation-20260908.md`; this is distinct
  from the extension-view registration badge and not a new lost-session defect.
- [x] Re-open and verify the original local early-close panel-paint frame.
  At16:25UTC its unchanged matching SHA256 confirms the exact original image
  already shows a complete panel prompt. The blank-panel claim was a mistaken
  visual interpretation, not a transient screenshot or product defect; see
  `local-panel-initial-paint-observation-20260908.md`. Future anomalies still
  require investigation before acceptance.
- [ ] Test the exact personal installation and launch instructions on the
  accessible ArchSurface account and Windows setup; verify matching payloads,
  preserve backups/profile, then publish the handoff.

Linux → Remote SSH is **SKIPPED (user-disabled)**, not passed. Run matrices
sequentially; maintain the ArchSurface account's hard 10 GiB resource limit.
The third harness failure in a rolling 30-minute interval enters the automatic
repair/qualification/resume loop without erasing earlier failure history.
A recurrence of the same mechanism after a claimed repair immediately reopens
that cycle, regardless of count or elapsed time.
An isolated new product defect instead enters the regression/research/
diagnosis/research/fix workflow. Neither type of interruption is acceptance.

## Personal handoff guard

The read-only script audit and remaining exact-upgrade requirements are in
`personal-handoff-audit-20260908.md`. No personal installation was changed by
that audit; neither the old installer nor a direct executable launch qualifies
the permanent-command handoff.

The existing workspace Windows scripts still contain historical thirteen-fix
identities: `install-tested-stable-thirteen.ps1`, `install-full-archsurface-server.sh`
and `cmds.md` refer to `98915a270571915f6981c0dc6fd806d158e2f48e`.
They do not install the candidates above. The current README's historical
handoff must be replaced with actually tested instructions only after these
gates pass; do not tell the user that rerunning the old installer upgrades them.

Payload completeness is also a gate: the Stable production diff includes
`src/vs/platform/storage/electron-main/storageIpc.ts`, terminal-server code,
and workbench code. The historical installer copies only the workbench bundle
and localization files. Verify every affected runtime bundle against the
tested full package; changing `product.commit` alone does not supply missing
main-process or server changes. Preserve native-module/Electron compatibility
if assembling an official-client copy, and test that exact assembled client.

Read-only Windows prerequisite check (September 8): the dedicated VM already
has the unmodified official template under
`%LOCALAPPDATA%/vscode-terminal-restoration-insiders-test/official-stable-1.135.0`.
Its versioned `08d4889f9e/resources/app/product.json` reports Stable 1.135.0,
commit `08d4889f9ec4a1685d257b9b95de036c8e1ce1e5`, SHA-256
`8af467127c9b9898a07b8fcf30782443a39204ca60542dd43f478056372d5887`.
The matching cached ZIP is 335078002 bytes. This is only an assembly input;
it is not a patched or accepted handoff, and must not be modified in place.

Keep the permanent Linux command `code-stable-terminal-fix` and the existing
Windows launcher `code-win11-archsurface-terminal-fix.cmd`. Do not introduce
another generation-specific user command or claim a nonexistent launch `.ps1`.
Preserve the persistent personal profile, dark theme and large editor-title
scrollbar. Record client/server commit and payload hashes, installed VSIX,
successful full/freestyle artifacts and recoverable backup paths at handoff.
