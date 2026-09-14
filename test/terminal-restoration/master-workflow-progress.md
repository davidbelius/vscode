# Active master-workflow checkpoint — 2026-09-06

2026-09-14 00:42UTC: H034 qualified after host-routing/stream and task-owner
fixtures, schema checks and scoped fixture cleanup. Canonical toolingb1e5a04acb9
is mirrored to Arch (not GitHub). I018 audit is active: local GUI smoke passed
00:39:26; Windows smoke T111 is live with controller329886/start81004027 and
SSH execution70808. Latest Arch178.8GB/Windows19.2GB available. No full Windows
matrix or new Stable backport yet. Productcandidate04 remains unchanged.

2026-09-14 00:05UTC: combined04 localfull passed23:55:30 (35 dispatcher cases
plus separatecursor), Windows focusedpassed00:02:24; parent reviewed original
results and decisive reload/reopen PNGs. Both controllers/children dead.
Windows full is NOT started: H034 triggered on repeated wrong-host observation
after correction, with related output-capture/ownership lapses retained.
No new product defect inferred. Parent implementing repair; comprehensive I018
queued as third formal cycle since I017. See harness-host-routing-repair-20260914.md.
Package verifier junction guard separately qualifies in real Windows/Linux
small fixtures, but full package/installer qualification still pending.

2026-09-13 23:49 UTC: current combined Insiders runtime is04a0ae1bc5549fe9c97ec72cfa90024b67decedc
(28 logical fixes), including independently validated77f331e contributed-default
restoration guard. Both independent GUI lanes and source checks passed. Combined
source checks1297PASS/15pending, Linux desktop/server packages and matching
server installation passed. First full local attempt failed initial-title fixture
readiness, before restart; corrected observer qualified with unitRED/GREEN,
negative controls and focused local GUI. TERRA093 owns fresh full local run
contributed-default-integration-local-full-20260913-r2, controller224946;
latest23:44:38 reached terminal-sessions-graceful-evolving without a failure.

Windows integration package built23:46:04, configured23:48:07; original receipts,
commit and unchanged non-product bundle hashes reviewed. TERRA097/098 terminal.
The inactive raw source cache was relocated without deletion; incremental copy
was284MB. Windows package is ready for focused/full GUI gates AFTER local cleanup,
not personal use. No new Stable backport yet. Full gate details and hashes in
contributed-default-integration-qualification.md. The earlier freestyle tmux
output anomaly remains explicitly unresolved in stable-freestyle-20260913-r2.md.

Maintenance collection omissions and premature worker endings were preserved,
not counted as product results. Same task monitoring recovered without restart;
T097 ultimately used a live30-second polling loop and original evidence capture.
Canonical tooling head6bf0f71e642 plus subsequent documented anomaly update;
no GitHub push or personal installation change. Remaining sequence: Windows
Insiders gates, independent Stable backport and full enabled gates, resolution
of any anomaly, fresh Windows freestyle, exact personal installer/rollback GUI
qualification. Goal active; Linux→RemoteSSH remains user-disabled.

2026-09-13 22:02 UTC:081 copy/prepare accepted; parent read original source-ready
77f331e/archive9b8a/three matching source hashes.082 launched Windows task
VSCodeRestoration-Build-ContributedDefault-20260913-r1 once22:02:14UTC;
qualified builder5a7b6149, no configure/GUI. C26.46GBfree, availableRAM9.3million
KiB; remaining8GiBdiskbudget+10GiBmargin fits. Worker owns same task to completion.

2026-09-13 21:58 UTC:081 Windows cache-copy task terminal Ready/result0,
original log264392files, completed21:57:35UTC; pinned query21:57:50 confirms.
Worker is proceeding to the single prescribed source-prepare task, not build.

2026-09-13 21:55 UTC:081 confirms Windows task
VSCodeRestoration-Copy-ContributedDefault-20260913-r1 running21:54:35,
lastTaskResult267009 (running), three pinned observations. Windows32.14GBfree;
Arch194.59GBfree, slice5.81GB/10.74GB. Same copy task, no build/configure/GUI.

2026-09-13 21:53 UTC:080 server output accepted and parent installedmatching77
in new isolatedserverroot; CLI identity, unchangedruntimebundles and VSDAselftest
passed.194.58GBfree.081 owns Windows copy/prepare tasks; no Windowsbuild/GUI yet.
Detailed installation hashes in contributed-default-package-qualification.md.

2026-09-13 21:48 UTC:080 matching server controller163751/start79957716 live,
server-copilot child167038/start79959253; resources/extensions passed. Parent
prepared Windows archives/requests and empty isolated root, but no Windows task
started. Windows cache measured7.57GB,35.6GBfree;14GiBbudget+10GiBmargin fits.
See contributed-default-package-qualification.md for exact pending sequence.

2026-09-13 21:44 UTC:079 packaged local focused PASS21:42:58, cleanup verified.
Parent reviewed original Reload/fullreopen screenshots (79e37c69/70dbbc67),
retained-panel+marker intact, matching77f331e/noTS preflight. This is a focused
local control, not full integration acceptance. Next matching server package,
Windows staging/build and Windows→SSH focused regression. No GUI job live.

2026-09-13 21:40 UTC:078 complete. Independent77f331e source checks passed:
1197+10+3+15 Electron passes,15pending; type/layers/transpilePASS. Linux package
PASS, workbench SHA b7d8a06270bf3108fbad28b3beb4cca3e09d1d16895ddbf071865f17c04ccf6a.
TERRA079 owns packaged local GUI case native-contributed-default-restoration
under manifestc2f310f5. No concurrent build. Server/Windows builds still needed
before independent WindowsGUI gate; no integration/backport/handoff acceptance.

2026-09-13 21:35 UTC: source controller151052 terminalPASS before packaging.
TERRA078 now owns live Linux package controller152673/start79878397,
child152754/start79878666, build started21:33:28 and both alive21:34:35.
2048MiB plan/preflight passed; slice3.73GB/10.74GB,199.12GBfree. Parent still
requires original source batch counts and packaged output acceptance. No GUI,
Windows build, Stable backport or personal installation change running.

2026-09-13 21:33 UTC: TERRA078 confirmed source-check controller151052,
start79863374, live21:32:09; type/layers/transpile/main Electron batch passed,
remaining explicit source batches underway. No overall source/package verdict
yet. Windows source archive52MiB pinned9b8a8587 and manifest prepared, not
installed/built. Archive77f331e remains independent raw Insiders.

2026-09-13 21:30 UTC: staging passed.4096MiB plan initially refused warmed
cache; scoped inactive file-cache release advised467378files/0errors (no files
deleted). Fresh2048MiB plan fits, slice2.5GB/10.74GB. Harness source coverage
RED107/1 then GREEN107/0 adds previously excluded integrationTest file.
TERRA078 owns full source checks and conditional Linux package for77f331e;
no concurrent GUI/Windows build.198.85GBfree, remainingbudget17GiB+10GiBmargin.
Matching server/Windows package and both focused GUI gates remain pending.

2026-09-13 21:25 UTC: independent source fix77f331e passes transpile and all15
profile integration tests (TERRA074), original stdout reviewed. TERRA075 stages
materialized isolated package source and4096MiB read-only plan; no packaging
started yet. Budget25GiB plus10GiBmargin above100GBfloor;207GBfree before stage.
Both packaged GUI lanes remain pending; local control is not a reproduced RED.

2026-09-13 21:24 UTC: source regression RED accepted (transpilePASS,0pass/1fail).
Diagnosis69bb43b traces panel attachment through contributed-default selection,
unlike direct editor revival. Two upstream search gates found no matching
claimed fix. Independent raw Insiders fix77f331e adds attachment exclusion;
qualification pending. Test2bd3e233, diagnosis and fix branches all canonical.
No Stable change, combined acceptance or personal handoff yet.

2026-09-13 21:17 UTC: Windows minimal raw-production Insiders RED verified:
retained-panel becomes regression-bash-1 after Reload, without Terminal
Sessions. Parent inspected original before marker/name PNG and after PNG;
matching f7de client/server and public Bash fixture in preflight. TERRA072
terminal21:09:15, cleanup collected21:10:19. Local control remains PASS.
TERRA073 owns isolated source regression; first upstream search in progress.
No diagnosis/fix branch yet and no personal installation changed.

2026-09-13 21:05 UTC: TERRA071 stopped before restart in poorly logged focus
setup; no product verdict. Preserved originals, cleanup verified. TERRA072 now
runs fresh Windows r2 with explicit GUI Focus Terminal and logged focused-label
proof before marker; no restoration assertion changed. Independent test branch
2b10113967e, helper97e28f55; no product fix. Detail in contributed-default-
restoration-regression.md. One new setup failure, no three-in30 trigger.

2026-09-13 21:00 UTC: proposed minimal local GUI reduction PASSED on raw
production Insiders f7de (no local RED); exact retained-panel label and original
full-reopen marker/history/prompt reviewed.107 harness units and syntax passed.
TERRA071 now owns Windows→SSH same reduction, controller125844; no concurrent
GUI/build. Source test9edda8d staged in separate Arch worktree with validated
dependency-cache links, not yet run. No fix or diagnosis branch exists yet.

2026-09-13 20:54 UTC: freestyle r2 NOT ACCEPTED. After setting contributed
Persistent Session default, rename/split/editor move, Reload replaced the panel
with workspace#3; full close/reopen replaced it again with workspace#4. Original
screenshots, DB and logs preserved in stable-freestyle-20260913-r2.md/evidence.
Controller105367/actor107891 dead verified20:47. Isolated raw Insiders test
branch test/contributed-default-terminal-restoration-current,9edda8d06c5,
contains source test + proposed one-panel public Bash-profile GUI reduction.
TERRA070 owns static checks then local GUI RED on production-unmodified f7de
(test-only descendant of1512). Windows follows, no fix/diagnosis branch yet.

2026-09-13 20:31 UTC: parent accepted TERRA069 Windows original screenshot:
literal t retained, cursor330→337.5 at7.5px/cell, focused renamed shell;
control exit0, controller/actor dead20:23:45. The isolated palette correction
now qualifies in both enabled GUI lanes. Fresh Windows freestyle r2 launched,
controller105367, same63bb/TS0.22.2 candidate; no personal handoff yet.

2026-09-13 20:20 UTC: corrected local native GUI control GREEN44→45, parent
inspected original literal t and cleanup. TERRA069 now owns Windows→SSH native
control with same ec5dhelper/1f25control/e617manifest; no concurrent GUI.

2026-09-13 20:15 UTC: parent accepted old-helper native local GUI RED44→44,
original complete prompt/no-t frame and cleanup. TERRA068 now owns fresh local
GREEN control with corrected helper ec5d6fa; Windows control follows sequentially.
No Terminal Sessions/tmux involved in this reduction; no product source change.

2026-09-13 20:05 UTC: old freestyle operator ended for changed-harness
qualification; workspace DB and full run copied, no freestyle acceptance.
No Terra run remains active. Parent next designs/runs fresh GUI Escape/Readline
control via Terra in both enabled lanes, then resumes fresh Windows freestyle.
Product packages remain63bb/e2db; only command-palette harness changed.

2026-09-13 20:04 UTC: idle bash omission explained by backend interaction gate:
serialize request708/713/714 returns708/714 only. Input mismatch matches bare
Escape from palette helper followed by Readline Meta-t/BEL. TERRA065 proves
new helper regression RED (one of five),066 proves GREEN after removing the
unconditional Escape (five pass, bash syntax pass). Changed helper ec5d6fa...
exists only workspace/canonical; frozen live operator remains unchanged.
Next real GUI qualification in both enabled lanes, then fresh freestyle.
No new product defect established and no personal installation changed.

2026-09-13 19:58 UTC: same parent-owned freestyle operator live. Persistent
editor a and panel b - panel survive native Reload and full close/reopen with
exact tmux identities/one client each. Two observations now need diagnosis:
initial `t` missing from one shell command despite VS Code logging its send,
and ordinary bash panel terminal absent after full close/reopen despite enabled
persistence. Original screenshots, operator receipts and Windows logs retained;
see stable-freestyle-20260913.md. No freestyle/handoff acceptance, no new fix,
no proven harness repair. Do not count either as a diagnosed product defect yet.

2026-09-13 19:35 UTC: parent owns fresh freestyle controller71812,
`/home/vscode-patch-agent/stable-disposal-freestyle-windows-20260913-r1`.
Same e617 manifest/63bb/TS0.22.2; own preflight started, smoke before operator
input. Prelaunch Arch209.58GBfree/cgroup4.40of10.74GB, Windows35.95GBfree;
budget2GiB per host plus10GiB margin (Arch100GBfloor) fits. No other matrix.

2026-09-13 19:35 UTC: parent accepted full Windows35 PASS19:29:19,
4501.1seconds, original34pairs+cursor, matchingclient/server/VSIX, cleanup,
originalTS/profile/early-closeframes and checksum-complete5720file/1symlinkcopy.
Both combined Stable enabled inner matrices pass. See
`stable-expanded-matrix-acceptance-20260913.md` for monitoring/count/timing
corrections and scope. Next fresh Windows freestyle, then exact personal
full-package upgrade/launcher/rollback qualification. No personal update yet.

2026-09-13 19:11 UTC:064 confirms same4175505/4180403 alive, running
terminal-sessions-panel-name-hard after the exact GUI/profile restart cases.
No scenario failure or retry reported. Arch209.82GBfree, cgroup4.70/10.74GB,
Windows35.96GBfree. Full Windows acceptance, fresh freestyle and exact personal
handoff remain pending; no personal installation changed.

2026-09-13 18:56 UTC:064 confirmed same4175505/4180403 identities alive,
running native-hard-mixed-2 after evolving-layout restart cases. No scenario
failure/retry reported. Arch209.86GBfree, cgroup5.25/10.74GB, Windows35.96GBfree.
Keep this full matrix running under064; no new GUI session, no personal update.

2026-09-13 18:43 UTC: after062's second premature final, parent directly
verified same controller4175505/start78683636 and child4180403/start78700719
alive18:42:38 at native-post-revival-move. Ownership transferred to064
(`terra_handoff_manifest_tests`), explicitly accepted, and062 told not to poll.
064 revalidated same identities18:43:08 at native-drag-location-race;
Arch209.91GBfree/cgroup5.41of10.74GB, Windows35.96GBfree. No GUI restart,
test retry, product failure or fresh matrix occurred. Preserve these two
monitoring-turn lapses separately from scenario/harness failure accounting.

2026-09-13 18:39 UTC: TERRA062 reported controller4175505/child4180403
alive at native-buffer-revival-editor-title, but sent a premature final instead
of retaining its monitoring turn. Parent immediately reactivated the same worker
with explicit same-run/no-relaunch ownership. This is an orchestration lapse,
not a failed product scenario or a test retry; require fresh live confirmation.
Fresh observation18:39:38 confirms controller4175505/start78683636 and
child4180403/start78700719 alive, buffer-revival passed and overlap-revival
running; Arch209.93GBfree/cgroup4.86of10.74GB, Windows35.96GBfree.
The full matrix is not accepted and no additional GUI session may start.

2026-09-13 18:25 UTC: TERRA062 controller4175505/dispatcher4180403 live.
Smoke/cursor and native disposal, server-process creation, profile-focus and
hidden-tmux-client checks passed; native-title-process-reattach now running.
The long quiet hidden-client phase completed without retry. Latest resource
checkpoint: Arch210.03GBfree, cgroup4.60/10.74GB, Windows36.04GBfree.
Parent completed a read-only independent-branch/runtime audit and prepared a
standalone package-tree verifier; TERRA063 passed10 Linux fixture units with
original evidence reviewed. That helper is not deployed or Windows-qualified;
no active harness inputs or personal installation changed.

2026-09-13 18:13 UTC: parent accepted Windowsfocused3 terminal PASS18:06:31.
Original full-size screenshots show selected third profile with complete prompt,
and both disposed terminals with all four subscriptions zero; original observations
confirm focus, cursor44→44 and native-only preflight. Full1070-file evidence retained.
TERRA062 assigned full Windows35 on unchanged63bb manifest e6173c37…,
run `integration-disposal-stable-windows-full-20260913-r1`. Fresh freestyle and
exact personal upgrade/rollback remain pending; no personal profile changes.

2026-09-13 18:01 UTC: parent accepted localfull35 PASS17:57:19,2207.4seconds;
4072348/4075926absent. Original34START/34PASS +cursor, fullacceptance=true,
63bb client/server, pinned0.22.2 and no command-log failuremarkers verified.
Inspected originalhard/gracefulTS finalframes and early-close first/5s frames;
both showcompleteprompts (hashesdc2aee…/df7cc4…, not identical). Complete8177file
evidence at `evidence/integration-disposal-stable-local-full-20260913-r1`.
TERRA061 nowowns Windowsfocused3, same manifest e6173c37…,
run `integration-disposal-stable-windows-focused-20260913-r1`.
Next Windowsfull35 thenfreshfreestyle, thenexactpersonalhandoff. NootherGUI/build.

2026-09-13 17:44 UTC: TERRA060 still owns authoritative-live local full
controller4072348/dispatcher4075926. Native mixed hard restarts1/2/3 and
Terminal Sessions hard-evolving passed; graceful-evolving TS case nowrunning.
No failure/retry reported. Arch212.70GBfree, cgroup6.79/10.74GB. Await actual
terminal status and complete originals before accepting full35. Windowsfocused
andfull remainnext; never overlap the twoGUI matrices.

2026-09-13 17:22 UTC live checkpoint: full local controller4072348 and
dispatcher4075926 are authoritative-live; smoke and separatecursor passed.
TERRA060 retains ownership/monitoring. No other GUI/build running. Arch213.25GB
free, cgroup7.57/10.74GB. Do not restart due to a parent turn boundary.

2026-09-13 17:20 UTC: parent accepted059 originalfocused3GUIresults and
1440x900screenshots: cursor44→44, profile2selected/inputfocused, disposal2
alllisteners0. NativepreflightTSrequired=false. TERRA060 owns fullLocal35
`integration-disposal-stable-local-full-20260913-r1` on unchanged63bb manifest
e6173c37…, includingTS0.22.2. Nootherbuild/GUI; nextWindowsfocused/full35 then
freshWindowsfreestyle, followed byexactpersonalhandoff onlyifallpass.

2026-09-13 17:14 UTC: parent accepted058 unchangedpayloads and configured
Windows product9953d710594f7f288127059bf28236331ec3c47270d90b6b6d1899c3f8544b2f.
Manifestnowhasbothactualenabledlanes andmatchingserver, SHA
e6173c37adf9d64ea36bb31d647fd021bd86e2d18f4d865a5dac255940c953dd.
TERRA059 owns localfocused3nativecases (cursor/profile/disposal) withownsmoke
at `integration-disposal-stable-local-focused-20260913-r1`. Nootherjobs.
Then localfull35, Windowsfocused3/full35, freshWindowsfreestyle andexacthandoff.

2026-09-13 17:12 UTC: parent accepted057 exactWindows63bb/1.135 build:
mainSHAe4cab90534fc7e845e96b24745d9b319efec9c806ed8e348ea224b3326410829,
workbenchSHA9d26ce75de128e048664d998aaaa304760aa339bb684fd207ba451d4a6d1f5b5.
Empty initial hashcollection preserved; corrected5-recordreadonlyremotehashes
reviewed. TERRA058 nowowns singleconfigure request d8480666… and collection.
No GUI run started yet. Windowslane should be added onlyafterqualification.

2026-09-13 17:10 UTC: Windowsbuild Ready0 observed17:10:12, no retry.
TERRA057 collectingoriginalbuild-ready/product/package/core/exehashes before
parentacceptance. Windows36,254,212,096bytesfree; Arch213.5GB. Recordedresource
samples stayed safe, but polling intervals exceeded60s and must be retained as
an observation-cadence deviation, not retroactively described as compliant.
Next qualifyconfiguredpackage via preparedconfigure request, addactualWindows
lane to manifest, then focused3/full35 local and WindowsGUI sequentially.

2026-09-13 16:54 UTC: parent accepted056 full10400corelog and source-ready
44hashes. TERRA057 owns Windowsbuild task
`VSCodeRestoration-Build-StableDisposalIntegration-20260913-r1` via buildrequest
faaa449d28428b51a0bdacb157edbf9e9fe3d63b6c853e8979e35c24865998aa;
query1d1cd6f2dbaabcfd5b20236f18542e1c2c6b829dab9f8a1c3b0ed6f0cc2b65ec.
Expected freshbuild-ready63bb and actualpackage1.135/63bb. No otherbuild/matrix.
Configure request prepared/staged, SHA
d8480666fe3cb40af4f2c3c7ef5f0c567b8e2b0d898a695deab6c8a60e179fa7,
but do not dispatch until parent reviewscompletedWindowsbuild originals.

2026-09-13 16:50 UTC: parent accepted055 originalReady0/UTF16copylog.
TERRA056 owns cleanWindows sourceprep task
`VSCodeRestoration-Prepare-StableDisposalIntegration-20260913-r1`, pinned
prepare request SHA996e1edc093a94b31d1f8bb40361793346294425abca2ac5dfd347a3f90f29ae;
querySHA2c2ef20ed4d7d66a128cc8e353e35c5dc8b6d8f89b598c1364a4f0661c3f5817.
No Windowsbuild yet. Next reviewcoreinventory/source-ready, dispatchWindowsbuild
faaa449d28428b51a0bdacb157edbf9e9fe3d63b6c853e8979e35c24865998aa
withfreshresources. MatchingLinuxdesktop/server alreadyaccepted, GUI pending.

2026-09-13 16:49 UTC: Windowscachecopy Ready0 observed16:48:45,
263390files/7.757g/0failures. TERRA055 collecting originals; next056 sourceprep
request ready. Windows38,433,406,976bytesfree, Arch213.5GB. Fresh remote TS
installation codehashc778f1c1… matches pinnedVSIX. Installer setup/verification
and pre-invocation-pin deviation documented in
`evidence/stable-disposal-integration-server-install-20260913.md`.

2026-09-13 16:44 UTC: combined server package PASS16:41:26. Parent installed
fresh matching63bb at
`/home/vscode-patch-agent/.vscode-server-oss-stable-disposal-integration/.vscode-server/bin/63bb58a8cd6ee2fe607d3b282a523fb296f7390d`;
version1.135.0/63bb and server-main/ptyHostMain byte comparisons passed.
Arch213.5GBfree afterward. TERRA055 owns Windowscachecopy task
`VSCodeRestoration-Copy-StableDisposalIntegration-20260913-r1`; no Windowsbuild
yet. Sourceprep/build pinned requests ready for subsequent assignments.
Manifest now includes the actual installed server probe; Windowslane still
pending package. No local/Windows combined GUI acceptance yet.

2026-09-13 16:38 UTC TERRA054 owns matching server plan/package using
`build-stable-disposal-integration-server-20260913-r1`; parent cache advice
523638 files/0errors completed before assignment. No Windows task launched.

2026-09-13 16:38 UTC: combined Linux desktop package PASS16:36:50,
controller4047572, elapsed201.7s. Parent reviewed original output receipt:
Stable1.135.0/63bb58a8, workbench SHA256
4c3ab1d8b46cdda7a2024db150ad018e10ae83380bd02228f11b3a23a7b81597.
Next matching server package, Windows source/build, then full GUI gates.

2026-09-13 16:32 UTC: combined63bb source gate PASS16:31:09; parent reviewed
exact-source receipt and all six stage exits. Electron1259passing/15pending,
separate storage11passing and API6passing. TERRA053 owns desktop4096MiB plan
and conditional package at `build-stable-disposal-integration-linux-20260913-r1`.
Windows full canonical archive prepared locally: SHA256
57ca52253e876ec55d9fb93b3e418c18abff6e08e2abaf9bed0918c686461e52;
all44 changed core files attested against canonical git archive. New source
manifest and pinned copy/prepare/build requests are prepared, not dispatched.

2026-09-13 16:28 UTC: TERRA051 staging succeeded; its plan held on memory
margin (not a failed build). Parent validated exact63bb source and advised
489488 candidate/inactive-donor cache files, zero errors, no deletion.
TERRA052 now owns a fresh1024MiB plan and, only if budget fits, source checks
at `source-stable-disposal-integration-20260913-r1`. No package gate claimed.

2026-09-13 16:22 UTC: TERRA051 owns combined63bb58a8 source staging at
`/home/vscode-patch-agent/src/vscode-stable-disposal-integration-build/src`,
then readonlysource-checks1024MiB plan. Noactualchecks/build yet. Parent verified
unchanged c107→63bb build/extensions/remote/rootlock metadata, bareElectron42.8.1
at `/home/vscode-patch-agent/src/vscode-stable-remote-layout-rewrite-build/.build/electron/code-oss`,
and fixedcache Electron declaration382aaaf4… matching pinned checksum.
Manifest `harness-candidates/stable-disposal-integration.json` currentlylocalonly,
withprofile/disposalfixtures and requiredindependentancestors; addmatching
server/Windowslane aftertheirpackagesexist. Do not infer staging success from
processabsence; preserve actualexit/output. Remaining combinedgates unchanged.

2026-09-13 16:16 UTC latest: independent Stable fixedWindowsGUI PASS16:10:26,
parent verified original2734×1728 PNG4f879f48…/JSON: bothclosures/all4listeners0.
Matchingc107client/server; healthy preflight/smoke; focusednotfullacceptance.
TERRA050 complete, controller4029013 absent; noassignedjoblive.

Created canonical branch `stable/integration-terminal-restoration-disposal-current`
in `/home/dev/vscode-stable-disposal-integration-work`, runtime
63bb58a8cd6ee2fe607d3b282a523fb296f7390d. Base50fa plus independentprofile2600,
resizea223 andupstreamdisposal6ea(runtimec107). Resolved onlyimportunions and
sharedcreationcallback to exacttestedInsidersform; independentbranchesunchanged.
See `stable-disposal-integration-20260913.md`.
NEXT: stage exactcombinedsource using qualifiedinactiveStablecache, runsource
compile/layers/regressions, builddesktop/server/Windows, full35local+Windows,
freshWindowsfreestyle, thenpersonalhandoff. No combinedStablevalidation yet.
Prescribedrunner `/root/terra_fixed_windows_monitor` Terra medium; oldworker
retiredfrommonitoring. Archlast227GBfree,Windows47GB; remeasureandbudgetcopies.

2026-09-13 16:07 UTC: fixed Windows packagequalification PASS16:05:26,
parent reviewed c107/1.135/workbencha58a05f1… unchanged/product77e1a8f1….
TERRA050 `/root/terra_fixed_windows_monitor` owns one focusedWindowsGUIrun
`/home/vscode-patch-agent/disposal-stable-windows-fixed-20260913-r1` using
matchingprivatec107server. Expectedtwo nativeclosures/fourlisteners0, noTS.
Inspectactualcontroller; nootherbuild/matrix. CombinedStable notcreatedyet;
source/full35both/freestyle/personalgates remain afterthisindependentgate.

2026-09-13 16:05 UTC: Windows independent c107 build Ready/result0 observed
16:01:23, finalquery16:01:57; build-ready16:00:30. Parent reviewed original
product1.135/c107 and successfulpackagelog. TERRA048 completed collection;
parent moved evidence into canonical issue evidence subdir (no deletion).
TERRA049 `/root/terra_fixed_windows_monitor` now owns one configure helper,
requestfixed-configure hash4a7dc45e…, preserving unchangedpayload receipts.
NoGUIyet. Next fixedWindowsGUI, then combinedStable gates/full35both/freestyle.

2026-09-13 15:50 UTC: TERRA047 again ended its monitoring turn while tasklive.
Parent accepted ownership, then explicitly handed the SAME Windows task to
fresh Terra medium `/root/terra_fixed_windows_monitor` (TERRA048), which
acknowledged ownership and polled15:50:56: Running/result267009,lastRun15:45:43.
Nativeextensioncompilation active; no retry/restart. Oldworker must not poll.
Use newrunner for further prescribed tasks. Currenttask remains
`VSCodeRestoration-Build-StableDisposalFixed-20260913-r1`; parentacceptancepending.

15:46UTC monitoring correction: TERRA047 sent a final response while its
Windows task was still live. Parent immediately reactivated the same worker
to observe the same task, explicitly prohibiting relaunch. This is a runner
ownership lapse, not a failed/retried build or new product issue. Do not infer
continued monitoring from a final message that merely claims ownership.

2026-09-13 15:45 UTC: matching c107 serverbuild PASS15:42:53,393s; original
payload/source receipts parent-reviewed. Newprivate target installed at
`/home/vscode-patch-agent/.vscode-server-oss-stable-disposal-fixed/.vscode-server/bin/c107dba2e6cd7f1204941df141dd28bf0c0b81c7`.
Version1.135/c107, installedserver-main/ptyHostMain cmpPASS, Arch227973181440B.
FullfixedGUI manifest updated only after localrun/build finished; includes
matchingprivate server and pendingWindowsapp. TERRA047 owns one task
`VSCodeRestoration-Build-StableDisposalFixed-20260913-r1`; inspectactualstate.
NoWindowsconfiguration/GUIyet. Pinned buildrequestbd0e6a9c…, query2ae4d19f….

2026-09-13 15:35 UTC: Windows fixedsource preparation Ready/result0 at15:34:36,
source-ready15:34:20,10389corefiles; parent reviewed c107/84bfa29 archive and
changed-file hash. Original logs/receipts preserved. NoWindowsbuild yet.
TERRA046 owns matchingLinuxserver plan/build
`/home/vscode-patch-agent/build-stable-disposal-fixed-server-20260913-r1`,
sourcefixed/src,taskvscode-reh-linux-x64,4096heap. Only passingplanallowsbuild.
Correct account memory sampling required every60s. Inspectactualcontroller.
Next installverifiedprivatec107server, Windowscorebuild/config/GUI; remaining
combinedStable/full35both/freestyle/personalhandoff unchanged.

2026-09-13 15:33 UTC: fixed Windows cache copy Ready/result0 observed15:31:54;
parent reviewed original263390files/zero-failure transcript (ended15:31:26).
TERRA045 now owns `VSCodeRestoration-Prepare-StableDisposalFixed-20260913-r1`
with pinned archive84bfa29e… and c107 source. NoWindows/serverbuild yet.
Require actualterminal+source-ready/staged-core/original logs before build.

2026-09-13 15:27 UTC: TERRA044 Windowscopy confirmed Running; log at
`C:/Users/agentuser.DESKTOP-V977O7C/AppData/Local/vscode-stable-disposal-fixed/cache-copy.log`.
Precheck59.0GB Windows free,229.7GB Arch free. Parent cache advice completed:
513221files,0errors,deadline_reached=false. No serverbuildstarted. Worker owns
copy through actual terminal/result0 and original transcript. Do not duplicate.

2026-09-13 15:26 UTC: independent Stable local disposal GUI PASS15:24:36;
parent reviewed both reports and originalPNG71e1d8a9 showing all4listeners0
after bothnativeclosures. TERRA043/controller3999119 exited,130.4s.
TERRA044 now owns Windows fixed-cache copy task
`VSCodeRestoration-Copy-StableDisposalFixed-20260913-r1`; inspect actual task.
Pinned requests/sourcearchive already staged; source preparation/build notstarted.
Parent advising inactive fixed/rawcache pages for later matchingserverbuild,
not launching a concurrent build. Pending fixedserver + Windowspackage/GUI,
combinedStable/source/build/full35bothlanes, freshWindowsfreestyle/handoff.

2026-09-13 15:22 UTC: independent Stable desktop c107 package PASS15:20:51,
controller3989284 exited,396.5s. Parent reviewed exact source/product output
and memorypreflight3.05GB/10GB with4096heap. Worker omitted during-build memory
samples after trying incorrect cgroup paths; parent supplied exact account
slice path used by runner. Do not claim those missing samples exist. Hardcap
unchanged, package/source validators passed. Future builds require correctpath.
TERRA043 owns localfocusedGUI `disposal-stable-local-fixed-20260913-r1`.
Expected2nativeclosures/fourlisteners0 each. NoWindowsjob/build concurrently.
Windows fixed source/archive/requests staged but copytask NOT launched.

2026-09-13 15:14 UTC: TERRA041 staging process exited; read-only memory plan
held at8.49GB current (no build attempted). Parent independently validated all
required source/core/lock paths against c107, then advised inactive scoped file
pages:480345files,0errors,45s deadline reached. No deletion or limit increase.
TERRA042 owns fresh plan; only if its4096MiB budget fits with planning margin
may it launch `build-stable-disposal-fixed-linux-20260913-r1`. Inspect actual
controller on resume. Windows fixed archive+source manifest now in Downloads;
freshfixedroot created after59GBfree/no donorbuild/client check, but copy task
notstarted. Pinned copy+prepare requests also staged on ArchSurface.

2026-09-13 15:10 UTC: TERRA041 owns independent c107 source staging at
`/home/vscode-patch-agent/src/vscode-stable-disposal-fixed-build/src`, then
read-only4096MiB desktop build plan. At15:09:22 originalstagePID3978924
and rsync were live; Arch232515702784bytes available. Do not duplicate staging.
No actual build authorized yet. Full raw2e3 cache supplies unchanged dependencies;
canonical full c107 archive supplies clean core, no integrated fixes.
Prepared Windows fixed source archive SHA84bfa29e8bd5af84a7570b4c8ed9bd9f9b294d8daff66b967a6753e23020a2ae
and pinned copy/prepare requests in workspace; not launched. Before copying,
recheck Windows budget and create only fresh scopedfixedroot. Next fixedGUI
bothlanes, combinedStable/full35both, freshWinfreestyle and personalhandoff.

2026-09-13 15:05 UTC latest: parent accepts raw Stable Windows GUI RED as
the intended negative control, not product acceptance. Matching2e3cb7 client
and server passed preflight/smoke; native closure leaves all4subscriptions1.
Original closedPNG/report reviewed, SHA1a2e9660…; see
`pseudoterminal-disposal-gui.md`. TERRA040/controller3967881 terminated15:02:31,
artifacts collected, no retry. No job live at this checkpoint.
Next independent c107dba2e6cd7f1204941df141dd28bf0c0b81c7 fixed package/GUI
controls in both enabled lanes. Raw local and Windows controls now both RED.
Then combine Stable, source/build/full35 both lanes, fresh Windows freestyle,
personal handoff. Insiders expanded35 both lanes already accepted. No new
product issue or formal harness repair during these Windows prep/build/GUI stages.

2026-09-13 15:00 UTC: raw Windows Stable package qualified14:58:04, parent
reviewed exact commit2e3cb7/version1.135.0 and unchanged payload hash receipt.
TERRA040 owns focused Windows→SSH GUI control
`/home/vscode-patch-agent/disposal-stable-windows-red-20260913-r1` with matching
private raw server and minimal317a fixture. ExpectedRED is four subscriptions
retained AFTER successful native closure, not setup/smoke failure. No TS in case.
Inspect live controller; do not restart from quiet logs. No other build/matrix.
Fixedc107 GUI controls, combined Stable/full gates/freestyle/handoff remain.

2026-09-13 14:55 UTC: Windows raw-control build task reached Ready/result0
at14:55:10; package task finished14:54:56. TERRA038 collecting original logs,
build-ready and actual product identities before parent acceptance. The known
archive Git HEAD stderr did not fail the build. No GUI/configuration yet.

2026-09-13 14:41 UTC latest: TERRA037 source preparation terminal0 at14:38:27,
source-ready14:38:23. Parent reviewed exact2e3cb7/archive/eight changed-file
hashes and10389corefile receipt. Core backup is recoverable under new root.
TERRA038 owns one Windows core-build task
`VSCodeRestoration-Build-StableDisposalRed-20260913-r1`; inspect real state.
Builder Resume/RebuildCoreOnly authorized after canonical comparison confirms
unchanged build/extensions/dependencies/root metadata. No GUI/package acceptance
yet. Preserve original task/transcript outputs, not only synthetic Git identity.

2026-09-13 14:38 UTC latest: TERRA035 raw Stable server package PASS14:23:08,
207.2s; controller3935616 exited. Parent installed matching2e3cb7 server in
`/home/vscode-patch-agent/.vscode-server-oss-stable-disposal-red/.vscode-server/bin/2e3cb7a02770a66c47af9a9b1d67fbd4b6025461`,
verified version and byte-identical server-main/ptyHostMain. Existing server untouched.
TERRA036 Windows cache copy terminal Ready/result0 observed14:33:32; original
transcript reports263390files/7.757GiB and completion14:32:58. No build yet.
TERRA037 owns pinned source-preparation task
`VSCodeRestoration-Prepare-StableDisposalRed-20260913-r1` (inspect actual state).
Archive6d10e427043bdf3a4b814bbda0fbc7a4e0bf7e0f3144804188e6d02505072c15
is canonical raw Stable regression2e3cb7, not integrated fixes. No personal update.
Next Windows core build/qualification/raw GUI RED, independent fixed GUI both
lanes, combined Stable/full matrices, fresh Windows freestyle and personal handoff.

2026-09-13 14:19 UTC latest: raw Stable local disposal GUI RED established,
healthy smoke then closed-report failure14:16:08/run14:16:09, controller3930249
exited. Parent originalPNG/report shows terminal closed but all4listeners1;
positive-open control all1. See `pseudoterminal-disposal-gui.md`. Expected
known upstream product defect, not new harness failure or another new issue.

TERRA035 now owns matching raw Stable server plan/build on same2e3cb7 source,
taskvscode-reh-linux-x64,4096MiB heap, root
`/home/vscode-patch-agent/build-stable-disposal-red-server-20260913-r1`.
Parent first advised inactive scopedfilecache513221files/0errors; no deletions.
Worker must pass read-only plan before launching, then own through terminal.
No parallel GUI/Windowsbuild. Next rawWindows client preparation+matching
server setup/GUIRED, independent c107fixedGUI bothlanes, combinedStable gates,
freshWindowsfreestyle and personalhandoff remain. Check actual handle on resume.

2026-09-13 14:14 UTC latest: TERRA033 raw Stable disposal control Linux package
PASS14:12:36,285.1s, exact2e3cb7/1.135.0; controller3923511/start77204946 exited.
Parent reviewed build-output identity; original build/source/dependency/budget
receipts in `evidence/build-stable-disposal-red-linux-20260913-r1/`.
Fresh source `/home/vscode-patch-agent/src/vscode-stable-disposal-red-build/src`;
donor untouched. Memory plan initially held, then passed after scoped cache
advice (489469files/0errors). No actual failed build or retry occurred.

TERRA034 now owns one minimal local GUI raw-control run
`/home/vscode-patch-agent/disposal-stable-local-red-20260913-r1`, manifest
`harness-candidates/stable-disposal-independent-red-gui.json`. Expected RED is
closed fixture retaining listener subscriptions, not setup failure. Preserve
positive-open and closed-report screenshots. No parallel build. Windows raw
control, independent fixed GUI both lanes, combined Stable/full/freestyle and
personal handoff remain pending. Inspect actual controller before resuming.

2026-09-13 13:59 UTC latest: parent accepts expanded35-check Insiders matrices
in both enabled lanes. Windows r1 PASS13:54:05, controller3823588 exited;
Windows tasks and Code-OSS processes absent13:58:20. The retained19 remote tmux
clients map one-to-one to19 expected sessions under the persistent test PTY
host, not duplicate attachments. No new product issue. See
`insiders-expanded-matrix-acceptance-20260913.md` for exact identity, case,
original GUI evidence and cleanup review. TERRA031 complete; no job live.

Next: independent Stable disposal raw/fixed GUI package controls, then combined
Stable source/build/full35 matrices, fresh Windows freestyle and permanent
personal handoff. Existing preparation is in `stable-disposal-package-preparation-20260913.md`.
Do not start from missing-dependency disposal source dirs; reuse only validated
inactive caches with complete source materialization. Resource floors remain.

2026-09-13 12:39 UTC latest: expanded Insiders local r2 PASS12:36:07;
controller3745436 exited, no scoped processes remained. Parent independently
counted34 exact dispatcher START/PASS pairs, plus cursor PASS, inspected
e2db client/server and0.22.2 extension identities, the contributed-profile
selection JSON/original PNG (SHAba419980cdd20e457fb2df048170932277323dceb033f073288652421214028e),
disposal closed report screenshot, exact GUI and panel-profile restart logs.
Evidence `evidence/integration-disposal-insiders-local-20260913-r2/`.
The qualified X11 guard now passes the full local matrix; no additional
product issue observed. This does not qualify Windows or final release.

TERRA-031 owns Windows full r1 controller3823588/start76668691, launched
12:38:28, preflightPASS12:38:33 and windows_snapshot active. Root
`/home/vscode-patch-agent/integration-disposal-insiders-windows-20260913-r1`.
Same e2db manifest/fixtures; budget5GB plus10GiB safety over100GB floor,
Arch available256697344000 bytes. No concurrent build/matrix. Await complete
35 checks and cleanup; no retries/edits by worker. Stable gates remain pending.

2026-09-13 12:02 UTC latest: TERRA-029 qualified conditional X11 activation:
2 focused mock controls, runtime107, menu/profile controls, and fresh local
profile GUI PASS11:59:48; controller3742144 gone12:00:01. Parent reviewed
original final screenshot and exact selection/focus JSON. Diagnosis/test/fix
branches are retained; no product fix added. See
`local-profile-menu-observation-20260913.md`. Two failed attempts retained;
no third-failure trigger or new formal repair cycle occurred.

TERRA-030 owns full35-check Insiders local r2, controller3745436 launched
12:01:03, root `/home/vscode-patch-agent/integration-disposal-insiders-local-20260913-r2`.
Candidate remains e2db; helper9844f857 is frozen. Disk258675937280 bytes,
3GB evidence budget plus10GiB over100GBfloor. No concurrent matrix/build.
Review local terminal evidence before dispatching Windows full; all remaining
Stable and freestyle/personal handoff gates below remain open.

2026-09-13 11:44 UTC latest: TERRA-025 local full run stopped unresolved at
11:40:04 in contributed-profile-focus, after disposal and packaged server PASS.
Controller3730697 gone; Windows not launched. Parent original PNG review shows
only original bash, no new profile terminal, and chat focused; menu JSON exists
but popup absent from screenshot. Diagnose X11 activation/menu lifetime and
CDP target geometry before classification. Read-only tracing added, not a fix.
TERRA-026 qualifies helper checks; next fresh focused diagnostic, not fullretry.
See `local-profile-menu-observation-20260913.md`. All integration gates remain open.

2026-09-13 11:36 UTC live checkpoint: TERRA-025 fixture self-test PASS; local
full integration controller3730697 launched once and is owned by Terra.
Arch free259092631552 bytes at precheck. Continue observing this run; do not
restart merely on quiet logs. Windows full follows only after local PASS.

2026-09-13 11:35 UTC latest: parent accepted both raw-production Insiders GUI
disposal results, matching f7de client/server, fixture317a and original closed
report screenshots. TERRA-025 now owns fixture self-test then full35-check
e2db integration local and Windows sequentially. Fresh roots:
`integration-disposal-insiders-local-20260913-r1` and
`integration-disposal-insiders-windows-20260913-r1`. Resource budget10GB plus
floor100GB and10GiB margin; monitor60s. No other heavy work or GUI controller.
Stop/report unexpectedfailure; no retries or edits by worker. Remaining Stable
raw/fixed disposal GUI, combined Stable source/build/full matrices, fresh
Windows freestyle and exact personal handoff remain required.

2026-09-13 11:32 UTC gate clarification: after disposal raw-production Insiders
GUI passes both enabled lanes, rerun complete Insiders e2db integration with
the new disposal case (35 checks including cursor), local then Windows.
Prepared manifest `insiders-integration-with-disposal-gui.json` adds only the
pinned fixture to the existing e2db candidate. This gate precedes remaining
Stable GUI/backport integration work; previous34-case passes are historical.
TERRA-024 Windows controller3726149 was verified live11:31:54, prerequisite
smoke advancing. Local passed; worker retains ownership until terminal.

2026-09-13 11:27 UTC latest: disposal GUI scenario now wired through native
commands/trash button and compact visible reports. TERRA-023 passed runtime107,
4 positive/6 negative report controls, profile controls and syntax, packaged
fixture SHA317a96946966164488e87255238e93808f9d50832ab05f7010c6563ae2912f82.
TERRA-024 owns local Insiders run `disposal-insiders-local-20260913-r1`,
controller3722863, then Windows only after local PASS/cleanup. f7de0d02fd
packages have raw1512 production code (only tests/docs differ). Manifest:
`harness-candidates/pseudoterminal-disposal-insiders-gui.json`. No duplicate
monitoring/retry. Fixture test-only branch321d0ae5cfa; public-API fixture
self-test was added after dispatch and has not run yet. New full matrices now
require the pinned disposal fixture; update future integration manifests.

2026-09-13 11:16 UTC latest: H-032 qualified after parent review. TERRA-022
passed input15/syntax and Windows2600 preflight, smoke and native profile-focus
case11:15:04; controller3715685 gone. No live test now. Matching client/server
and native GUI selection/focus evidence verified; earlier failures preserved.
New canonical test-only branch `test/pseudoterminal-disposal-gui` at5bfbfa714ec
contains a public-API fixture and exact proposed GUI sequence, not yet run.
Next implement/qualify that GUI check on raw Insiders, raw Stable RED and the
independent upstream backport in both enabled lanes, then combined Stable
source/build/full matrices, fresh Windows freestyle and personal handoff.
LinuxRemote remains disabled. Arch free259168067584 bytes at last check.

2026-09-13 11:11 UTC: exact Dropbox obstruction is verified minimized, not
killed. Temporary diagnostic tasks removed. TERRA-022 owns H-032 qualification
with fresh Windows r3 native smoke/focused test and15 input controls. Root on
Arch: `stable-profile-independent-focused-windows-20260913-r3`. No duplicate
monitoring or acceptance retry; repair remains open until parent evidence review.

2026-09-13 11:06 UTC latest: H-032 formally triggered by the third actual
failure at10:56:03 (Dropbox occlusion), after10:37:51 and10:48:18. TERRA-020
is terminal; no product run is live. TERRA-021 passed15 input controls and
shell syntax. Parent is diagnosing welcome-window dismissal using a dedicated
native input task. Earlier dismissal claim below was not verified and is
superseded: the welcome remained visible. Do not resume product tests before
real GUI repair qualification. See `harness-repair-cycle-20260913-1056.md`.

2026-09-13 10:53 UTC latest: OS capture proved topmost Dropbox welcome window
occluding the test pointer target while VS Code DOM still reported focus.
Dismissed that welcome only. A subsequent capture hit the deliberate foreground
guard (second actual attempt10:48:18); diagnostic operator is terminal/cleaned.
Pointer helper now checks target root before input. TERRA-018 established2 REDs;
TERRA-019 passed14 input+106 runtime+profile controls. TERRA-020 owns fresh r2
focused Windows gate, controller3708265, root
`stable-profile-independent-focused-windows-20260913-r2` on Arch. Do not duplicate
monitoring or retry. Guard SHAde8201c635d32167ce5598281e52bbe4f5a06d621ad23f92608815cc3b72f4da.
Two actual recent failures retained; a third inside30min triggers formal repair.
See `harness-pointer-occlusion-20260913.md`. Product/integration gates remain open.

2026-09-13 10:41 UTC latest: TERRA-016 ended infrastructure_failure at
10:37:53 after its smoke passed. Case native-contributed-profile-focus could
not observe `Regression Bash Profile` after the native dropdown click.
Minimal fixture install/uninstall succeeded; original menu JSON is empty and
the retained original screenshot shows a normal bash terminal without an
observable menu. No profile terminal was created; this is not product RED.
Controller3697752 was confirmed gone at10:38:16. No job remains assigned/live.
Evidence: `evidence/stable-profile-independent-focused-windows-20260913-r1/`.
Parent inspected original profile-menu-1.png and source gui-terminal-profile.sh.
Next: diagnose native click/coordinate/foreground/menu-observation boundary
with OS capture and input receipt before changing code or retrying acceptance.
The current wrapper discards successful click receipts; CDP image alone cannot
prove whether an OS-native popup existed. Neither DPI nor a product cause is
established. This is one unexpected operational attempt after I-017; evaluate
recurrence against earlier input repairs once its mechanism is determined.
Do not silently retry, waive the gate or label this a new VS Code issue.

2026-09-13 10:33 UTC latest: H-031 and comprehensive I-017 qualified after
parent read of original Windows dispatch, GUI smoke, cleanup and screenshot
evidence. No unexpected operational failure in these recovery runs. TERRA-016
now owns independent Stable2600 Windows native profile-focus regression,
controller3697752, root `stable-profile-independent-focused-windows-20260913-r1`
on Arch. Do not duplicate its monitoring. Arch free259GB; LinuxRemote remains
user-disabled. Remaining upstream-disposal GUI qualification, combined Stable
gates, fresh Windows freestyle and exact personal handoff remain required.

2026-09-13 10:21 UTC: Windows recovery verified, host DESKTOP-V977O7C,
interactive Explorer session 1, no running scoped build tasks or Code/Node
processes. ArchSurface has 259,359,281,152 bytes available; Windows C: has
69,890,273,280 bytes. Resume H-031/I-017 real transport qualification under
TERRA-014 before GUI smoke/configuration and outstanding product gates.
Six retained literal/dependency controls are assigned, with original request
pins. No gate is waived or historical counter reset. Firmware now boots
Windows first; the accidentally omitted original PXE entry has been restored.

## Current outermost loop — automatic harness improvement (2026-09-07)

2026-09-13 10:27 UTC: TERRA-014's six actual Windows boundary checks passed
with three expected refusals and no unexpected failure. TERRA-015 configured
the retained Stable2600 package at 10:25:09 UTC; Windows GUI smoke controller
3693449 is live on Arch, root `h031-i017-windows-smoke-20260913-r1`.
The assigned Terra worker owns monitoring/cleanup. Do not duplicate or restart
this controller on quiet output. H-031/I-017 and product gates remain pending.

2026-09-09 14:02UTC: goal resumed with the user-approved connectivity wait
loop. Actual timer `vscode-windows-connectivity.timer` is active/waiting on
ArchSurface; its first probe is due14:23:51UTC and it has no results yet.
Parent now owns the timed wait/result review, not a product test controller.
H-031/I-017 and remaining product gates are still pending. The earlier BLOCKED
checkpoint below is historical, superseded by this explicit monitoring phase.

2026-09-09 13:48UTC: workflow BLOCKED on external Windows access after the
same outage persisted across three consecutive goal turns. Latest exact-host
SSH probe exited255 with `No route to host`; Arch's neighbor entry is FAILED.
The supplied connection file is unchanged and still specifies10.73.42.138.
Safe available dispatch/audit qualification is complete; required Windows
qualification cannot be replaced with local tests or bypassed. No test/build
job is live. Resume when that host is reachable or a new authorized address
is supplied, starting with the retained pinned fixture controls above the
product gates. This is not successful completion or a counter reset.

2026-09-09 13:46UTC: comprehensive I-017 is open alongside H-031. The broader
audit added upfront pins for private helper dependencies and bounded typed
hashtable arguments, removing another reason for nested inline maintenance
commands. Canonical tooling commit b3d67c4bcac is mirrored to Arch; no GitHub
push. TERRA-012 passed118 boundary tests per environment; TERRA-013 passed the
updated8 dispatch +106 runtime tests in Docker and Arch, completed13:41:47UTC.
Parent reviewed original logs/exits. Real Windows fixture/GUI qualification
is still pending, so neither repair/improvement is closed or counters reset.
Windows SSH still reports no route to10.73.42.138 at13:40 and13:46UTC. Arch is
reachable with285GB free. No build/test controller remains live, no package
configuration was attempted during this outage, and no new product defect
was found. Preserve the existing failed-attempt count; these polls are not
additional operational retries. Next: real pinned dispatch controls and scoped
Windows smoke, then independent2600 Windows GUI, separate upstream-disposal
GUI qualification, combined Stable gates and fresh Windows freestyle/handoff.

2026-09-09 13:22UTC: user approved a separate comprehensive IMPROVE trigger:
two repair cycles in one subsystem, or three cycles since the last qualified
comprehensive improvement. REPAIR's existing three-in30/recurrence trigger is
unchanged. Legacy IMPROVE labels are not automatically comprehensive passes.
H-029/H-030/H-031 already make a broader session due at the next safe checkpoint;
record scope/cycle tags and qualify before resetting counters. Measure actual
failures per comparable completed run, with maintenance failures separate.

TERRA-011's4 dispatcher and106 runtime tests passed13:16:50UTC; actual raw logs
are copied. Its local GUI smoke passed13:18:26UTC (74.6seconds), with four
reloads, mouse/keyboard, four normal closes/three reopens and scoped cleanup.
Parent read status/preflight/logs and original final PNG. H-031 remains open:
Windows10.73.42.138 was unreachable at13:13,13:15,13:18 and13:20UTC, with failed
neighbor resolution/SSH `No route to host`. No fixture upload, Windows package
configuration or GUI test happened. First failed staging adds one actual
attempt (today24); subsequent read-only connectivity polls do not add retries.
No live test controller remains. Windows qualification must not be waived.

2026-09-09 13:01UTC: H-031 reopens nested maintenance-dispatch quoting after
TERRA-006's inline observer wrapper and TERRA-009's literal-HOME precheck failed
before reaching Windows. The Windows2600 build itself passed12:47:20UTC;
its actual identity/cleanup receipt is reviewed. TERRA-008's local focused GUI
also passed12:47:38UTC with native input, no TS, and original PNG review.
TERRA-009 made no Windows configuration or GUI mutation. New file/data-based
dispatch has4 unit checks plus106 runtime checks passing under TERRA-010;
its unrequested missing-time-wrapper attempt is retained separately. H-031
still needs real dispatch and both GUI smoke qualifications before resuming
the Windows independent product gate. Today23 actual harness attempts/7 formal
activations, not new VS Code/TS defects. No live test controller remains.
See harness-repair-cycle-20260909-1301.md for scope and original timestamps.
The compact ledger now uses the user's colored whole-row HTML table with
Start/Stop/duration and ID last; missing historical times remain explicit.

2026-09-09 12:43UTC: TERRA-007 completed independent2600 Linux desktop and
server builds at12:33:32/12:37:53UTC (221/208.8seconds). Parent inspected both
actual terminal status/build-output/source-input receipts: commit2600,
version1.135.0, physical dependencies and canonical inputs verified. No other
Arch build controller remains. Desktop workbench SHA9d3960cca5ed7eb22ccb49977b8a7abba54567b23ef4873f21486adb2acd7409;
server pty SHAea405918dc97bae34e58ea81fcdf77796fbb4fe0f8261d2f45ab9677bdcc5b0b.
TERRA-008 will install the matching isolated server and run the native local
profile-focus GUI gate. Windows TERRA-006 still monitors its single S4U build
task, VSCodeRestoration-Build-StableProfile-20260909-r1, begun12:30:04UTC.
Do not restart on its quiet package log; authoritative task/process evidence
is required. The source-copy/stage tasks passed, all nine source pins matched.

The delegated synthetic-HEAD gate was an isolated orchestration failure,
not a source mismatch: parent canonical actual-file validation of the84b donor
passed before staging resumed. See harness-delegated-build-handoff-20260909.md.
After staging warmed cache pages, the read-only4096MiB plan correctly refused
the initial budget. Parent used the existing scoped file-cache helper:
489153 files advised, zero errors/no deletion, memory6.96GB→3.15GB. The changed
resource state then passed the same plan; no failed build was retried.
Disk remains roughly286GB available, above the latest100GB recovery threshold.

2026-09-09 12:16UTC checkpoint: TERRA-005 qualified the independent Stable
acknowledgement fixture after Insiders-first qualification. Raw5628 completed
12:11:42 with exactly three expected acknowledgement/identity REDs and no
teardown leak; fixed260074367b8bc1adbe79d6ca9c65cc39a527f17f completed12:13:47
with all six source stages passing (1190 broad+15upstream pending,10storage,
5API/registry). Parent read both full API logs and the final source identity
receipt. Controllers/children stopped; no new actual harness failure. Evidence
is in `source-stable-profile-ack-cleanup-{red,fix}-20260909-r1` under evidence/.
The distinct upstream disposal backport remains excluded from this profile fix.

ArchSurface and the container now report roughly300GB free. Latest user disk
policy replaces the absolute100GiB floor: below100GB (decimal), stop scoped
workflow jobs, autonomously reclaim verified safe artifacts, then poll every
60seconds if still below threshold and resume automatically once safe.
AGENT/WORKFLOW and HARNESS hold the full safeguards and budget requirements.
The compact ledger remains chronological without blank lines.

Next: independent2600 Linux/Windows packages and both focused GUI gates, then
remaining separate upstream-disposal qualification, combined Stable/source/full
matrices, fresh Windows freestyle and exact personal handoff. Canonical2600
archive is prepared; new Windows staging manifest preserves the84b cache and
pins all nine changed present source files (the removed cursor regression is
excluded by clean core inventory staging). No new package is accepted yet.

2026-09-09 11:53UTC: independent Insiders fixture update d466f45ec69a9e7c3a168bf3d4037a6033e78413
qualified in TERRA-004. Actual run11:49:06–11:50:21 (75.5s), all six stages PASS:
type/layers/transpile,1200 broad Electron+15upstream pending,10storage and6API
checks including all three acknowledgement/identity assertions and both
upstream controls. Parent read the actual terminal status/source receipt and
API log; no teardown leak or failing stage. Production is unchanged from8241;
the raw4a and fixed d466 test files are identical. It is now appropriate to
adapt this fixture to the independent Stable profile branch, retaining the
separate upstream-disposal fix and its RED evidence. No Stable fixture change
or new package has been made yet. No current test/build assignment is live.

User then asked about deleting the189GiB source collection. Read-only audit
confirms it; the three older highlighted roots total56.6GiB, while the14.5GiB
relaunch tree remains a current dependency/package donor. The old full-
integration root has a canonical-missing a20fd0e commit and modified ptyService
source; preserve/import before whole-tree removal. Report in
archsurface-source-disk-audit-20260909.md. No deletion or new harness failure
occurred; all du/source-status handles completed. Current free disk roughly9.7GiB.
Next safe master work remains Stable acknowledgement fixture/source validation,
then independent package/focused GUI and remaining integration/full/freestyle/
personal gates. Do not delete current donors on the basis of old directory names.

2026-09-09 11:43UTC: ledger reformatted per user clarification: one global
chronological list, no tables, aligned timestamp/ID/type prefixes and separate
rows. Rule added to AGENT/WORKFLOW and HARNESS. Three Terra assignments are
documented, including reuse of the original worker; no assignment left running
in the ledger after its verified completion.

TERRA-003 completed the prescribed one-time Windows84b configuration and
focused native-cursor-tab-list check. Configuration11:33:49.805UTC preserved
the original product backup and executable/workbench hashes from TERRA-002;
actual commit84b/version1.135.0 and official template hash matched. GUI dispatch
11:34:42, final PASS11:37:43 (181.3s), own smoke and scoped cleanup completed.
Parent read actual status, configuration and regression receipts and reopened
both original PNGs: full prompt present, cursor remains at its original prompt
end after the native list appears. OS capture SHA26411145d85f7ff287cd0dbf954a137120240e1ab22a281b675a83af384e0c58.
Evidence is copied under stable-tab-list-independent-focused-windows-20260909-r1.
This passes the independent cursor fix's remaining enabled focused GUI gate,
not a combined Stable full matrix or freestyle/personal handoff. No live test
assignment remains; next parent work is the Insiders acknowledgement-fixture
fixed-source qualification before adapting the fixture to Stable. No additional
actual harness failure or formal repair session was added.

2026-09-09 11:39UTC: user-requested compact session ledger added as
`master-workflow-log.md`, backfilled from automatic-loop adoption on September7.
It links all26 dated repair reports and the older-named sessions:30 formal
activations (3/21/6 by day), one retrospective missed trigger, isolated
improvements, Terra assignments and major product checkpoints. Unknown or
minute-only historical times are explicitly marked; failed retries are not
extra formal activations. Future sessions require start/end/outcome rows in
AGENT/WORKFLOW and HARNESS, not merely narrative chat updates.

Terra medium is now the standing prescribed-test executor; parent retains
design/diagnosis/research/repairs/freestyle and final evidence review. TERRA-002
verified the existing Stable84b Windows build terminal PASS (built11:23:07,
observed11:25:49; assignment11:25:46–11:26:48), exact commit/version and
exe/workbench hashes. Parent reviewed its actual receipt. TERRA-003 owns the
one-time checked compatibility configuration and fresh focused Windows native
cursor run; do not duplicate its GUI controller or routine monitoring.

Raw Insiders acknowledgement-fixture run4a285 completed11:22:07. Parent read
the full API log: exactly three intended acknowledgement/identity assertions
RED, registry and both upstream API controls PASS, no leaked-disposable or
afterEach error;1197 other Electron checks PASS/15pending. The generic runner
status stays `unresolved_failure`; evidence review classifies this as expected
product RED, not a new harness failure. Fixed-Insiders fixture qualification
still precedes adapting it to Stable. All remaining independent/combined
Stable, full GUI, freestyle and personal-handoff gates remain open.

2026-09-09 11:21UTC: resumed after cleanup. Windows independent Stable84b
package task `VSCodeRestoration-Build-Stable84b-20260909-r1` started11:07:11,
and remains verified Running11:19:26. Its Node4368 CPU counters advanced between
11:17 and11:19 despite a quiet packaging tail; do not restart it. Source-ready
and all28 changed-file pins were rechecked before dispatch, with no other
scoped task running and about73GB Windows free. No build-ready/GUI pass yet.

After exact PR qualification, canonical independent branch
`stable/fix-pseudoterminal-disposal-upstream` was created directly on raw Stable.
Runtimec107dba2e6cd7f1204941df141dd28bf0c0b81c7 is a faithful unchanged `-x`
cherry-pick of upstream481d87f, preserving author and separate test/diagnosis
branches. Its source gate passed11:14:09 (80.2s): type/layers/transpile,
1187Electron+15upstream pending,10storage,3API/registry. Source identity and
cleanup passed; workspace evidence retained. Documentation head6ea6fcadb8a
is local; runtime branch had already been mirrored to Arch before testing.

The profile acknowledgement fixture is being qualified with teardown-only
isolation from the independent disposal bug. All race stimuli and timing/id
assertions remain unchanged. After the assertions, its test-owned write/close
events are one-shot; teardown starts the real PTY, observes its open, emits one
data event and closes synchronously while that buffer is live. No internal
process-registration stub, leak-detector suppression or weaker assertion is
used. The unchanged ordinary-subscription/empty-buffer disposal regression is
retained separately. Original failed Stable fixture and its logs are preserved.

Insiders-first raw test branch `test/contributed-profile-ack-cleanup-current`
4a28591e50a1e05dfeab35cd4a41243d1118a67e is based directly on raw1512. Its
fresh source gate `source-profile-ack-cleanup-insiders-red-20260909-r1` is live:
controller2752882/start41643391, child2753071/start41644780 at layers11:21:09.
Expected RED must still demonstrate acknowledgement failure without teardown
leaks. No existing Insiders/Stable profile fix branch or integration has yet
received this fixture change. Qualify on Insiders before adapting Stable.
No new full integration/freestyle/personal handoff pass is claimed.

2026-09-09 11:04UTC: urgent cleanup completed with11084480512 available bytes
(10.3GiB/11.1GB, compared with786MiB before recovery). Additional removals
were the agent's re-downloadable npm content cache and three reinstallable
extension dependency directories in the already-inactive PR334344 build.
All source/history, current builds/dependencies, user profiles and logs remain;
historical packages have verified recovery archives. Exact removal/guard and
recovery/reinstall records are in package-archive-recovery-20260908.md.
No test/build controller is currently running; PR333397 r2 completed, not idle
or stuck. Resume at the remaining independent Stable gates, not by repeating
that passed source trial or declaring the whole master workflow complete.

2026-09-09 10:56UTC: exact upstream PR333397 source regression r2 passed at
10:52:26.5041842UTC. Terra observed Ready/result0 and no remaining scoped
source process; parent reviewed the receipt and Electron results:3passing
(clean-registry check and both named ExtHostTerminalService tests), no skips
or suppressed leak checks, all13 post-test input hashes matching. This is
source-only upstream qualification, not GUI/full-workflow acceptance. No
Stable disposal fix branch has been created yet. Model-routing trial evidence
and its scope are in model-routing-trial-20260909.md.

Urgent space recovery continues at the user's request. After the six verified
archive offloads and inactive PR334344 dependency cleanup, the obsolete
September5 ff52 package was archived/compared before removing its unpacked
copy. Its recovery archive hash is reverified; free space is6.3GiB at10:56:26.
Current builds, source, profiles and logs remain intact. See the recovery
document for exact targets, checksums, locations and reinstall requirements.
No new heavy build has been dispatched during this additional cleanup.

2026-09-09 10:48UTC: parent reviewed both repair1023 GUI smoke receipts and
original-resolution final images; local PASS10:41:52 (71.5s), Windows
PASS10:45:03 (135.0s), full scoped cleanup verified by Terra. Repair1023 is
qualified;19 actual failed attempts/6 formal activations today. Terra has now
dispatched the explicitly authorized fresh exact PR333397 source regression
task `VSCodeRestoration-Test-PR333397-20260909-r2` with RunName
`exact-head-20260909-r2` and the corrected r2 manifest. It passed preflight
and is running transpilation. Parent does not duplicate its monitoring.
No regression pass or new Stable disposal fix is claimed yet. Recovery/history
and repaired manifest are committed as toolingb5ca17afb12 and mirrored to Arch.

2026-09-09 10:40UTC: Terra trial r1 correctly stopped at a source-manifest
preflight mismatch before transpilation/tests. The canonical Git archive
materializes scripts/test.bat with committed CRLF attributes; the old manifest
incorrectly pinned LF blob bytes. Parent independently confirmed the cause and
added canonical-archive attestation plus3 passing fixtures. Corrected manifest
ee7c309b... and all13 live Windows raw source hashes now pass. Original failure
and manifest are preserved. This is harness preparation failure19 today and
formal repair6 (1023); no new product failure or competing disposal fix.

Terra's required disk check then found786MiB free and correctly did not launch
a GUI runner. Parent urgently reclaimed space at the user's request: six
verified package archives moved to Windows recovery storage, and approximately
3GiB of reinstallable dependencies removed only from the completed inactive
Arch PR334344 source. Source/locks/evidence/current packages/profiles are intact;
see package-archive-recovery-20260908.md. Free space rechecked5.26GiB at10:40:28.
Terra now owns fresh sequential local/Windows repair smokes
`harness-archive-pin-repair-{local,windows}-20260909-r1`; no source r2 dispatch
until parent reviews qualification. Exact PR333397 Windows build remains intact.
Tooling6fb8ca20ede preserves qualified repair0954; repair1023 changes are pending
commit. Full remaining Stable/freestyle/personal gates remain unchanged.

September 9, after the 10:20 checkpoint: the user explicitly authorized one
Terra-medium trial. Subagent `terra_pr333397_trial` now owns the existing exact
PR333397 Windows source regression and its monitoring; the parent must not
dispatch or monitor a duplicate task. See `model-routing-trial-20260909.md` for
the strict execution-only scope and acceptance review. No full model-policy
change, product edit or GUI test was implied. Parent is recording the qualified
repair and preparing documentation while the subagent runs the bounded test.

2026-09-09 10:20UTC checkpoint: repair0954 qualified. Windows smoke passed
10:17:53 (141.4seconds, all4reloads/4normal closes/3reopens and cleanup);
actual controller2695093/start41250993 and child are gone. Local smoke passed
10:08:21 (70.5seconds). Both final original-resolution screenshots were
inspected and selected evidence copied to workspace. Full corrected Windows
source staging r2 passed10:09:55, verifying all10390core paths and28changed-file
hashes for independent Stable84b. Previous failed source/baseline trees remain
recoverable. Counts remain18 actual harness failures/5 formal activations today.

The exact upstream PR333397 package task passed10:08:55, receipt pins481d87f.
Its source regression is prepared but not yet launched. Stable84b Windows
package/focused GUI, independent profile backport cleanup, any separately
qualified upstream disposal backport, combined Stable full34both-lane matrices,
fresh Windows freestyle and exact personal handoff all remain outstanding.
No personal install changed. The proposed Astra/Terra delegation split has
only been discussed with the user, not enabled; no subagent is running.

2026-09-09 10:07UTC: repair0954 is active (18 actual failed attempts/5 formal
activations today). Full Windows source staging failed09:53:49 at the complete
core inventory gate:10390files on both sides, one garbled Unicode search-fixture
path. This triggered the third-in30min rule with09:35/09:40. The expanded real
Windows USTAR/Unicode fixture reproduced RED with the old extractor. A UTF-8
reader corrected the filesystem path, but its first Windows qualification
also exposed PowerShell5's wrapped JSON-array pipeline (one object vs2names),
counted as another failed qualification. The parser is now corrected. Both the
complete Windows staging fixture and2 Python archive tests passed10:05:52.

The failed original/current core trees are being preserved under the candidate
root's `failed-staging-20260909-r1` before a fresh r2 staging task. Its intended
source remains independent Stable84b; no Windows candidate build has started.
Fresh local repair smoke is starting; Windows smoke follows sequentially.
The independent upstream PR333397 build is still Running10:05:52, packaging
the desktop after successful bundling; no source regression has run yet.
No new product issue or personal-profile change. Tooling checkpoint4ba5137fe2c
contains repair0940 and the earlier Stable evidence; the UTF-8 repair changes
are not committed there yet. All remaining product/freestyle/handoff gates apply.

2026-09-09 09:53UTC: repair0940 qualified. Windows smoke passed09:51:01,
387.1seconds, with all4reloads/4normal closes/3reopens and cleanup; the original
controller2680009/child are gone. Its final original-resolution screenshot
was inspected (hash37f9008b...); evidence is copied to workspace. Together
with local73.5second PASS and all preparation fixtures, resume product work.
Counts remain16 actual failed attempts/4 activations; no new product issue.

The new Stable84b server is installed at
`~/.vscode-server-oss-stable-tab-list-independent/.vscode-server/bin/84b23ed04cae9c3f41160b4448a9305d4c3de62c`;
version1.135.0 and fresh signing challenge passed. Stable84b Windows source
staging is being dispatched through verified helpers; full build has not
started. Its archiveSHA256aafeb04a6c2418ca301c4075fb8e2f67f637d32f7e0cb0630354afbce750684a
and explicit source/GUI manifests are retained. The exact upstream PR build
remains Running09:51:07, now esbuild-bundle-win32-x64. Its archive-only Git
date warning fell through to the existing build-date fallback; no task failure
or completed package is inferred. Exact PR regression is still pending.
No new disposal backport or combined Stable integration exists. Full Stable,
freestyle and personal handoff gates remain; personal profiles untouched.

2026-09-09 09:48UTC: automatic preparation repair0940 is in progress. The
missing staged installer failed before copying files at approximately09:40,
third failure in30min with09:10:52/09:35. Counts16 actual failed attempts and
4 formal activations today. New checked-helper dispatch fixtures pass on both
Linux hosts; Windows clean-core staging fixture passed, preserving legacy RED
and backups. Fresh local GUI smoke passed09:43:47 including cleanup; Windows
smoke2680009/start41065277 is live and has reopened/reconnected successfully.
Its final reload/cleanup are pending. See repair0940 for all qualification.

The existing PR333397 Windows package task is still Running; Node23884,
parent13920,Session0 is verified live and CPU times increased between09:44
and09:46 despite the quiet Copilot packaging log. No replacement build was
started. The Stable84b Windows archive was prepared and transferred with a
manifest, but no source preparation/build task has started. Its reused root
name contains `integration`; its manifest intentionally pins the independent
84b commit and removes old50fa core files, not a combined candidate. The local
Stable84b server was installed through checksum-gated dispatch in a fresh
root, with final version/signing observation still being collected. No user
profile or personal installation changed. Preserve all remaining product gates.

2026-09-09 09:37UTC: the prior user-answer turn was status-only. Existing
Windows PR333397 build was revalidated Running09:35:29, compiling Copilot;
it has not been restarted. An oversized supplementary observation that also
hashed all historical archives timed out; a bounded task-only recheck succeeded.
That observation timeout does not establish a failed/stopped build. Subsequent
hash checks were limited to the three intended archives and passed.

Stable84b server package passed09:35:43 (135.7seconds), controller2672712 and
child gone; source/output identity passed. Before starting, the existing scoped
cache-advice helper ran under the build lock after source validation, reducing
memory7.56GB→3.20GB (304681 files,0errors), then the fresh4096MiB plan passed
including its margin. No memory limits or source bytes changed. Matching server
installation and independent Windows GUI remain pending.

Three recovery archives are now verified read-only on Windows and redundant
Arch copies removed; see the recovery note. A supplementary fuser usage error
was incorrectly treated as unused during that deletion. Record one actual
orchestration failure at09:35UTC, taking today to15 failed attempts/3 formal
repair activations. It and09:10:52 are two failures within30min; no third or
demonstrated same-mechanism recurrence. The new guard's real Arch controls
pass and reject diagnostic errors. No product assertions were changed and
no personal installation/profile was modified. Exact upstream PR regression,
remaining independent/combined Stable tests, both full GUI lanes, fresh
freestyle and exact personal handoff remain required; goal incomplete.

2026-09-09 09:21UTC: Stable independent resize84b23ed source gate passed
08:56:38 (1193terminal/storage/extensions Electron tests,15pending,10separate
storage and2API tests); Linux package passed09:15:38,207seconds, output identity
verified. Local native cursor focused GUI passed09:18:14,98.3seconds, its own
smoke and cleanup. Original controller2667902/child are gone. Unchanged cursor
oracle44→44, prompt fits, same scale. The final original-resolution PNG was
inspected: two bash rows and complete prompt, cursor after the prompt; SHA256
0b3e31f5f72528c813152ec15b01c62d877f3dc22e6a8d4db7fbdb1b5f774a1b.
Source/build/focused evidence is copied to workspace. This is not a full or
Windows pass. The known upstream disposal issue remains an additional gate.

One actual source-staging failure occurred at approximately09:10:52 (see
stable-source-staging-audit-20260909.md): missing50fa in the chosen mirror,
followed by an incorrectly continued but recoverable core rotation. Original
tracked core and replacement core have since been verified before building.
Counts now14 actual harness failed attempts/3 formal activations today.
The inactivebea1 desktop was safely archived/removed; recovery documented.
Stable materialized cache now contains84b core;50fa src/out backups are retained.
Windows PR333397 task remains the sole build on that host, observed Running
09:17:38 while installing its own remote dependencies; do not restart it.
No new combined Stable branch or disposal backport exists yet. All remaining
focused/full/Windows/freestyle/personal gates apply unchanged.

2026-09-09 09:09UTC: both pending independent Stable regression branches
reproduced their intended source RED on unchanged08d4889 production. Cursor
backport84b23ed04cae9c3f41160b4448a9305d4c3de62c applied without adaptation
and passed all source gates08:56:38. Profile backport29516a11189 preserves
Stable's returned listener-disposable assignment; both acknowledgement cases
passed, but the source run failed08:54:14 in custom-PTY cleanup. A separate
raw-Stable test using upstream PR333397's unchanged regression now proves a
pre-existing disposal bug (09:05:25 RED: input still reaches a closed terminal).
This is not the old omitted-close fixture recurrence. See the new Stable
pseudoterminal observation note; harness counts remain13/3, with one additional
already upstream-known product issue observed. No new original fix or TS bug.

Exact upstream PR333397 head481d87fda375a8fb427c5cb79ad98bc1c965b968 is
building in a fresh Windows source with its own dependency locks under
VSCodeRestoration-Build-PR333397-20260909-r1. Last actual observation09:05:36:
task Running, Node26728/parent11132/session0. Do not restart on a quiet log.
No new combined Stable branch/disposal backport or personal installation exists.
Preserve all later gates. The inactive Insidersbea1 desktop recovery archive
was created/compared, but its original directory has NOT yet been removed.

2026-09-09 08:42UTC: the preceding user-question turn was answer-only, not
implementation progress. Revalidated final Insiders Windows full r1 directly
on ArchSurface: PASS08:33:33UTC,5148.6seconds, acceptance_passed=true; original
controller2572931 and dispatcher2575868 are gone. All33 dispatcher cases and
the unchanged native cursor gate passed, with its own smoke, frozen-input
verification and cleanup. Local full34 also passed07:02:06. Selected final
receipts/artifacts are in both workspace evidence directories. No new harness
or product failure; September9 remains13 actual failed attempts/3 formal
repair activations. Both enabled Insiders integration gates are complete for
runtimee2db3a2bc771fab9264e42e8dac669369c65b6fb. Proceed to two separate
raw-Stable-based backports, then combined Stable validation, fresh Windows
freestyle and exact personal installation/activation/rollback. No personal
installation or profile was changed, and the goal remains incomplete.

Final Windows initial-saved-workspace early-close frame and its no-input5s
frame have the same SHA256
4d7534c84e54cf74890073d81a6a20255cdc4cd7cf00acba6ed416ad162cc17a.
The original-resolution frame was inspected: rapid-close-c in the editor,
two panel terminals and complete prompts. Exact topology/session assertions
are separate evidence; cases without retained frames are not claimed image-
inspected. Full profile/frozen harness remains on the test hosts.

2026-09-09 08:29UTC: resumed with concrete prior-turn progress (scoped cache
repair/fixture and retained actual GUI evidence), not a restarted matrix.
Windows full r1 remains identity-checked LIVE2572931/2575868. Cursor plus31
dispatcher cases pass (32/34), through native reload/early close; mixed early
close is running. Corrected cache-copy r2 passed08:24:23, zero failures, with
only the two repaired directories/seven files added. The fixture, repair receipt
and copy logs are now copied into workspace. No new actual failure or formal
repair activation. The old Linux50fa desktop output is safely archived and
removed after both comparisons/executable-use guards; see archive-recovery note.
Free space3.7GiB; personal launcher/profile and current Insiders packages/server
are untouched. No new Stable source branch/backport exists before full Windows
acceptance and cleanup. Remaining Stable, freestyle and exact handoff gates
still apply without reduction.

Count audit September9,08:21UTC, against the last actual audit on September8
at19:22UTC (subsequent historical-answer repeats did not reset that baseline):
six additional formal harness repair activations, at September8 20:38/21:48/
23:29 and September9 02:10/03:58/05:35. Two newly diagnosed terminal-behavior
issues: contributed-profile acknowledgement/focus ordering in VS Code, and
the terminal-list transient resize that exposes a known Readline cursor bug
(mitigated in VS Code). No new Terminal Sessions bug. This is not a claim of
two new upstream VS Code root causes. Isolated repairs are not additional
triggered cycles; the latest broken-cache-junction repair is one such repair.
September9 retains13 failed harness attempts/3 formal activations so far.

At08:20UTC Windows full r1 had cursor plus27 dispatcher passes (28/34), through
native Save Workspace As panel layout, with mixed Save Workspace As reload
running. Existing controller2572931/dispatcher2575868 remains the sole owner.
The cache-junction fixture passed08:18:03 and the actual two-link repair task
passed after08:19:26, preserving original/new targets in its receipt. The
authentication mock's two file hashes match canonical50fa. Full corrected
cache copying has NOT yet been retried; new Stable source/backports remain
gated by the still-running full Windows matrix. See cache-directories note.

2026-09-09 08:10UTC: Windows full r1 remains LIVE2572931/2575868, cursor
plus22 dispatcher cases pass (23/34), including all3 Terminal Sessions normal-
close/reopen evolving rounds. Exact GUI workflow is running. Separately, the
Stable cache copy ended08:04:47 with Robocopy9/two failed directories, all
263375 files copied. Actual task terminal/result1 and original processes gone
confirmed; no retry. This is one actual setup failure:13 attempts/3 formal
cycles today, one failure in30min. Cause is pending, not yet a demonstrated
recurrence. A read-only `/L` diagnostic is tracked under
VSCodeRestoration-Inspect-Stable27-20260909-r1; see the new cache-directories
note. It cannot mutate source/cache files or affect the sole active GUI owner.
Insiders full acceptance and all Stable/freestyle/handoff gates remain open.

2026-09-09 08:05UTC: Windows full r1 now passes cursor plus21 dispatcher
cases (22/34), including all3 Terminal Sessions hard-evolving restarts. The
normal-close evolving case is running under the same live owner. Original
round1/round3 hard-restart frames were inspected with explicit native output
hints: panel workspace#1, editor workspace#3/#2 then added#4, complete prompts,
no misplaced duplicate. SHA256 values4b56bc128e56fec527384439a48980c2c1d62728499df9ded9a2098d139f76cf
and3bcf17ed189e1d87f00bff1913e3f4fe0ba6c87f1aaa0871922edd59be0f9e58.
Partial artifacts/logs are copied to workspace. Established Git-environment
warning icons remain visible; they are not lost names or a new observation.
No new product or harness failure. Remaining Windows cases, cleanup, Stable
backports, both Stable GUI gates, fresh freestyle and exact handoff are pending.

2026-09-09 08:04UTC: the inactivef884 server output is now removed only after
verified recoverable archival; see package-archive-recovery-20260908.md for the
exact target/hash and inspection limitations. Archive retained in the original
parent; free space2.7GiB. Current Windows controller2572931/dispatcher2575868
remain live, in the third hard-evolving Terminal Sessions restart round, with
no test failure. First two round topology screenshots now exist for inspection.
No new Stable branch or package, and no user-profile change.

2026-09-09 08:01UTC: resumed after the requested historical-count repeat
(answer-only, no workflow progress). Revalidated existing Windows full r1:
controller2572931/start40124284 and dispatcher2575868/start40141969 are LIVE.
Cursor plus20 dispatcher cases pass (21/34), including all3 mixed-ID repeats;
Terminal Sessions hard evolving is running. No replacement GUI owner started.
The unchanged50fa Stable integration cache copy is also live in Session0,
taskVSCodeRestoration-Prepare-Stable27-20260909-r1, Robocopy10376/parent18352;
see the Stable preparation note. It is not a backport or build. No new actual
test failure or repair activation; counts remain12 failed attempts/3 cycles.
The inactivef884 server packaging control passed physical/owner/no-portable-
data/commit/executable-use checks. A single-worker low-priority recovery
archive and comparison are running; no directory has been removed yet.
Only about2.1GiB was free before this operation. Current packages, installed
servers, profiles and source history remain untouched. Remaining Windows,
independent Stable, integration, freestyle and exact personal-handoff gates
stay open.

2026-09-09 07:36UTC: Windows full r1 controller2572931/start40124284 and
dispatcher2575868/start40141969 remain identity-checked LIVE. Thirteen main
cases plus cursor pass (14/34 checks), through all3 reopen-close timings,
causal missing-PTY title recovery, ordinary buffer revival and seeded overlap.
Post-revival editor/panel move is running. Original-resolution physical missing-
PTY and CDP buffer-revival screenshots were inspected with explicit original
output hints: both show complete prompts and the expected editor title.
Hashes74c2e7bad3b537f2c8de57fb6d7a93c164abf905c140441e54fe734dcf9e00bd
and173143915d904c18025c7bd296a59b24e20ebf7792d196885a89a281b3f00297.
Partial receipts/artifacts are copied to workspace. No new confirmed product
or harness failure; no gate or assertion was narrowed. The full Windows run
is the only GUI owner and must finish/clean up before subsequent GUI work.
Current disk2.2GiB. The inactivef884 server control was inspected read-only as
a possible later recovery target but was NOT archived or removed; its folder
still exists. No Stable implementation, personal installer or profile changed.
All remaining full Windows, Stable, freestyle and handoff requirements remain.

2026-09-09 07:31UTC: the same full Windows controller2572931/dispatcher2575868
remain live. Cursor and9 dispatcher cases pass through both0s and4s reopen/
close variants; settled control is running. Partial receipts/case artifacts
and cursor captures are copied to workspace. No test or harness attempt has
failed. Original frame inspections confirm the named reattached panel
(SHAe5717ef5e1b21417ab2e0d77c54990a979d700b5ebec25230594d945e56ac1c0),
selected new profile(SHA6036a8d6ab175eadc61a550a05c007634fcd297e1feff5714a19c3f673e9c65f),
and restored editor a with no panel duplicate
(SHA4350f0840d074369e6598c274b21643385fe9cda8fc7a8e3f094b88554676c82).

A preliminary suspicion of only two rows in the0s close frame was resolved
before classifying a failure: the exact2734x1728 PNG contains all three rows.
The view_image load requested original pixels, but its image output initially
omitted the original-resolution hint and was downscaled. Explicitly forwarding
`image(result.image_url, 'original')` exposed all three rows unambiguously;
the earlier profile/editor frames were also re-inspected that way. Frame SHA
a5ffde9e8dab7b36cf410f46bcf5621c9b605cfee57699486e3be6fd03ca3004;
original tab-list region1910,1175,215,135 has retained read-only receipt and
region SHA8394074fd32b457570446821ccd55b14f09b1a033b5df13577399ed203fd8cb0.
The region helper is not OCR or a pass assertion. Exact-name/client assertions
agree with the original screenshot. No missing-terminal defect or failed test
attempt was established; no product assertion or running harness was changed.
AGENT.md/HARNESS.md now explicitly retain the output-hint step. Keep this
resolved preliminary uncertainty distinct from a confirmed failed attempt.

2026-09-09 07:18UTC: full Windows r1 remains LIVE, controller2572931/
start40124284 and dispatcher2575868/start40141969. Own smoke, unchanged native
cursor gate and first3 dispatcher cases pass: packaged server, contributed
profile focus, and all3 hidden-client move/reload/normal-close/reopen cycles
with exactly one client. Native title/process reattachment is running. No
new product or harness failure;12 actual harness failed attempts/3 formal
repair activations today remain unchanged (last failure06:38:46).

Read-only next-Stable preparation is recorded in
`stable-next-backport-preparation-20260909.md`: exact matching42.8.1 Electron,
Stable typings and matching materialized dependency inputs; synthetic archive
HEAD is not a branch to reset/clean. No new Stable branch or product change
was made. Keep the current Windows owner running and inspect its later GUI
artifacts. Only after its full34 pass may both pending independent Stable
backports proceed, followed by their source/package/focused/full enabled
gates, fresh Windows freestyle and exact personal activation/rollback tests.

2026-09-09 07:08UTC: integratione2db focused Windows r1 PASS07:06:25,
229.4seconds, its own4-cycle smoke, both cursor/profile cases and cleanup.
Controller2568557/start40093452 and child2571735 are gone. Original physical
cursor PNG inspected (complete prompt/cursor after$), SHAf2ca778dc1472173fc29413a88923acb1fe426591aec6e7c54a0e503ac5dd839;
profile-created-2 original PNG shows the new third row selected with a complete
prompt, SHAdf68713836cc14014a38cce0f5c76ecf9ffdbcd8583c4bad134f47509baae0f2.
Focused evidence copied; native setup remains TS-free. Fresh Windows full34 r1
is LIVE, controller2572931/start40124284, smokechild2573010/start40125480.
Run`cursor-tab-list-integration-full-windows-20260909-r1` remains the sole GUI
owner. No new failures. Stable/freestyle/personal gates remain; do not relabel
focused success as full acceptance. Two966 recovery archives moved safely to
the Windows archive directory, with both destination/source hashes verified
before removing only the redundant Arch copies; disk2.4GiB. See recovery note.

2026-09-09 07:03UTC: integratione2db full LOCAL PASS07:02:06,2000.3seconds,
all33 dispatcher cases plus mandatory native cursor stage and own GUI smoke.
Final cleanup/frozen-input verification passed; controller2496143 and child
2499006 are gone. Selected complete case artifacts/receipts and cursor evidence
are copied into workspace (full profiles/frozen harness retained on Arch).
No command-log HARNESS FAIL/Traceback/timeout markers found. The final mixed
saved-workspace early-close image was inspected at original resolution:
two panel terminals and one editor terminal, complete prompts; immediate and
no-input5s PNGs have matching SHAc34a8b6099ac79e0a3799dc8840c1f0e4b1a4ad49fe672c7ff4d45b9e133a19e.
That is visual evidence in addition to exact title/session/topology assertions,
not a claim that every phase retained a screenshot.

Windows focused r1 is LIVE, controller2568557/start40093452, smokechild2568648/
start40094626, exacte2db client/server. Native-only preflight passed and no TS
setup is required for these two regressions. Windows full34 remains next after
focused cleanup. No new failure; all Stable/freestyle/personal gates stay open.

2026-09-09 06:58UTC: resumed after the historical-count repeat answer (that
answer-only turn made no workflow progress). Revalidated the existing local
full run: controller2496143/start39890482 and dispatcher2499006/start39900870
are both live. Cursor plus28 dispatcher cases now pass; mixed Save Workspace
As normal-close/reopen is running. No duplicate matrix was started. Original
final TS hard/graceful evolving PNGs were inspected: panel workspace#1,
editor workspace#3/#2/#4, complete prompts in both visible terminal canvases.
Their SHA256 values are11c10a895190b99c892a3257a039b5f3d017594b553f89db5706d24074784155
and22a7f2933594ee99828467f9e2ba340fb334de7e7edb8ae70f5709bdd166c8f6;
copies are in the current full-local evidence/inspected-frames directory.
No new product failure or harness attempt failure. Existing counts remain
12 actual harness failures/3 formal repair activations for September9.
Windows focused/full GUI still follows local cleanup, before Stable changes.

2026-09-09 06:49UTC: local full matrix remains live2496143/2499006. Cursor
and20 dispatcher cases pass through native hard/graceful evolving topology
and all3 mixed-identity repetitions. TS hard evolving is starting. No new
actual failure since06:38:46; disk2.2GiB. Native evolving cases retain topology
and process assertions but do not write success PNGs; no screenshot inspection
of those completed phases is claimed. The explicitly listed title/editor PNGs
above were inspected. Windows build/preflight ready; focused/full GUI must
still run after local cleanup, then all pending Stable/freestyle/handoff gates.

2026-09-09 06:45UTC: local full controller2496143/dispatcher2499006 remain
live;15 dispatcher cases plus cursor passed, through native drag-location-race.
Hard evolving topology is running. Missing-PTY and buffer-revival original
screenshots inspected: correct editor titles, complete prompts, no extra panel
terminal. PNG hashes76dde14dc720de1858ea2bce4e80804ce8843c8a57615cf122f53c5dccec6218
and ae81e5461ae49d045cde3e2a1c027f84ffdb359440eacde460f5b5bfd26826b4,
copied into full-local evidence/inspected-frames. Disk2.3GiB. No further harness
failure since06:38:46; no new product issue. Windows source/package/preflight
are ready, but actual focused/full GUI gates await this local owner completing.

2026-09-09 06:42UTC: Windows setup corrected with explicit pinned VSIX0.22.2
installation under the newe2db server data root; installed main hash matches
c778f1c18411c5410e5a87809815183d162cf2fb9c3add1f1833f90e9b834ec0.
Fresh read-only Windows preflight r2 PASS06:42:06, exact client/server/signing
and installed-code checks. Both preflight attempts are copied into workspace.
No further failed attempt; r1 remains one retained omission (12today/3cycles).
Local full matrix continues, eleven dispatcher cases passed through missing-PTY
editor title plus the cursor stage; buffer revival is running. Windows focused
and full GUI await the shared lock's release. No new product issue found.

2026-09-09 06:40UTC: Windows preflight r1 FAILED06:38:46, controller2510409
gone, no GUI started. I omitted TS installation in the new server's extension
directory. The guard correctly rejected full readiness; this is one actual
setup failure, not a product failure. Totals12attempts/3formalcycles today,
one failure in30min; prior wrong-CLI repair is a different demonstrated cause.
See harness-remote-extension-prerequisite-20260909.md. Install/check only the
pinned VSIX in this new root and rerun a fresh preflight; keep r1 evidence.
Local full matrix's frozen inputs are unaffected and its live owner continues.

2026-09-09 06:38UTC: Windows integration build PASS06:35:59, actual task
Ready/result0 and Node22004 gone. Shared explicit-Insiders compatibility
configuration passed06:38:09, preserving production bytes: workbench SHA
7d57bb2c53877844bbc9272506b6b160cc89f5439685b8437d33596a4809e008;
product SHAe2ea6ebbacae2c171213661d7895b2bda5413d0353a9fa67c00e41b81049a1a3.
Source/build/configuration receipts and build log retained in
`cursor-integration-windows-build-evidence-20260909`. Read-only Windows
preflight is running; no Windows GUI owner or acceptance yet.

Local full matrix remains live2496143/2499006, six dispatcher cases passed
through restored-terminal-relaunch in addition to cursor. Original process-title
reattach and restored-editor screenshots inspected; names and placements correct:
SHA69f49c34817a0e3282d734e5f6bf2000a25d2d428e2d6ca04d03197fb3191a8f and
3379e177967b39da7d15099f00d2695111ecd7d1517a2d78bb74d102bf5222bd.
Copies are in full-local evidence/inspected-frames. No new actual failure.

2026-09-09 06:36UTC: full LOCAL matrix is LIVE, controller2496143/start39890482,
dispatcher2499006/start39900870. Own smoke and mandatory cursor stage pass;
four dispatcher cases pass through native-title-process-reattach, including
all3 hidden-client reload/normal-close/reopen cycles with exactly one client.
Restored panel-to-editor case is running. This is partial evidence, not a
full pass. Windows package task is now Ready/result0, completed06:35:59 under
S4U; actual Node22004 is gone. Its previously advancing counters correctly
distinguished active packaging from the quiet deprecation-warning tail.
Configure/verify the completed package before Windows GUI gates. No new actual
failure; disk2.6GiB. Continue the existing local matrix, not a replacement.
All remaining integration/Stable/freestyle/handoff gates stay.

2026-09-09 06:29UTC: integratione2db focused LOCAL PASS06:26:58,141.7seconds
with its own smoke and cleanup. Unchanged cursor44→44 and contributed-profile
creation/focus both pass. Original final screenshots inspected: cursor
SHAf7fd0e64b85b3df3cacc879483a2cec213d2569f22cb7f34769231376973f215;
selected new third profile with complete prompt,
SHAaa64f05e18cc2998b532d5c4a3f5c0ff612852bbb88d827eb992e8861f6918f0.
Controller2492079/start39865473 and children gone. Selected receipts/artifacts
copied into workspace; original full profiles stay on Arch to avoid duplication.

Fresh full LOCAL run `cursor-tab-list-integration-full-local-20260909-r1` is
starting via the same frozen runner; must pass cursor plus all33 dispatcher
checks. Do not start Windows GUI concurrently. Windows build remains Running,
packaging Node22004 emitted a deprecation warning, not a terminal failure.
Task/result observation remains authoritative; do not restart on warning/quiet
logs. No new harness failure; all Windows/Stable/freestyle/personal gates open.

2026-09-09 06:25UTC: matching integration server PASS06:21:38; installed in
fresh `.vscode-server-oss-terminal-tab-list-integration` and CLI/hash checks
passed. Full server evidence copied. Additional inactive966 desktop archived
with two comparisons, recovery archive retained; disk2.7GiB before GUI launch.
Local focused run `cursor-tab-list-integration-focused-local-20260909-r1`
controller2492079/start39865473 is LIVE, smokechild2492143/start39865801,
preflightPASS06:24:39. It must pass both unchanged native cursor and contributed
profile focus cases, then all34 full checks in a fresh run. Windows e2db build
still Running; bundle completed at06:23:50 observation, packaging pending.

Canonical integration documentation head7a84368370b retains package provenance;
runtime/source-tested/package commit remains e2db3a2bc771 (docs-only delta).
Toolingacd33377c81 preserves current evidence. No new harness or product failure.
Do not start a second GUI lane until this owner finishes. Stable/freestyle/
personal gates remain open; no installation handoff implied by package passes.

2026-09-09 06:18UTC: Linux integration desktop PASS06:16:20, exacte2db/1.138.0
and packaged entries verified; evidence copied. Controller2482521/start39793268
and child2482656 gone. Matching server is starting after a4096MiB memory plan
passed; scoped inactive cache advice reduced memory to2.65GB, no limit changes.
One additional inactive966 server output archived recoverably to maintain disk
headroom, with two tar comparisons; installed966 andbea1 servers are untouched.

Windows S4U copy Ready/0 completed06:13:33; source task Ready/0, exact canonical
archive/core hashes verified06:16:16. Build-e2db3a-r1 is starting with the shared
builder (Resume/RebuildCoreOnly, verified unchanged dependency/build inputs).
Do not relaunch it on a quiet log. No integration GUI test yet, no new harness
failure;11actualattempts/3formalrepaircycles today. Full34 and all Stable/
freestyle/exact personal handoff gates remain open.

2026-09-09 06:13UTC: integratione2db source gate PASS06:11:37; controller2480843
and children gone. Typecheck/layers/transpile,1265Electron tests (15pending),
11storage and6API checks passed. Full source receipts copied to workspace.
Linux package runner is starting after a4096MiB plan passed with1.78GB current
account memory. Windows cache task still Running06:12:02, actual robocopy10484
has copied6.24GB in Session0. No replacement tasks or limit changes. Recovery
archives are verified/read-only on Windows; removing only redundant Arch copies
leaves4.1GiB free. Matching server/full34 local+Windows gates remain required.

2026-09-09 06:10UTC: new canonical Insiders integratione2db3a2bc771 combines
966 and independent cursor fixbea1 (documentation head92948f96054),27 logical
fixes. Its production delta from966 is only terminalTabbedView.ts. Source gate
controller2480843/start39773780 is live: typecheck PASS06:09:45, layer checks
running. Actual bare Electron42.10.0 verified; explicit1024MiB plan passed
after scoped inactive-cache advice (250991files,0errors). No limit increase.
Windows S4U cache taskPrepare-e2db3a remains Running since06:06:02. Canonical
archive/source manifest and new exact integration manifest are staged.

Tooling12371d766da commits the mandatory unchanged cursor full-runner stage,
qualified S4U repair and evidence.106 boundary tests passed again. Full matrices
now require cursor plus33 dispatcher checks; no integration GUI gate has run.
Inactive f884/8241 desktops are recoverably archived on the Windows VM after
double tar comparisons and complete destination hash verification; only their
unpacked directories and verified redundant Arch archives were removed.
Both actual Windows fixed Bash processes2477048/2477111 map original system
Readline; no private library. No new harness/product failure. Stable/personal
installation unchanged; pending backports/full matrices/freestyle/handoff open.

2026-09-09 05:57UTC: resumed after the count-answer turn (no goal progress).
Independentbea1 automatic Windows GUI PASS44→44, final cleanup05:53:04;
controller2474422/start39658581 and child gone. Original physical fixed/raw
PNGs inspected: full prompt/correct cursor versus known44→36 raw RED. Both
controls use native input and no Terminal Sessions. Repair0535 QUALIFIED:
actual S4U probe r2 Session0 parent/child/cache/HTTPS200 ran05:48:12–05:53:12,
overlapping the complete fixed GUI run; task Ready/result0. See repair note.
No new actual harness failure; totals11attempts/3formal cycles today.

Windowsbea1 package configuration was completed05:49:05, verified exact
1.138.0/commit and unchanged payload hashes. Local/source independent gates
also pass. Next: commit evidence, combine the independent fix with966 in a
new canonical Insiders integration branch, then its source/package/full34
enabled GUI gates. Stable/backport/freestyle/personal gates remain open.
Disk1.1GiB requires recoverable inactive-package archival before new builds;
only two validated inactive f884/8241 desktop controls are being archived.

2026-09-09 05:42UTC: automatic repair0535 OPEN. Raw Windows automatic cursor
r1 failed during smoke05:32:23 and cleanup05:32:43, before the regression.
Read-only desktop observation proves the background build's elevated hidden
console7356 still owned the foreground (`npm ls`). Same mechanism as the
claimed03:04 repair: immediate recurrence trigger,11actualattempts/3formal
activations today.106 runner tests and automatic local cursor PASS remain
valid, but Windows/full qualification is incomplete. See repair0535.

Windowsbea1 build completed05:35:49, Ready/0. Exact failed desktop cleaned
using original frozen tasks once its interfering build console exited;
tasks removed, failure not relabeled. S4U wrapper candidate passes the real
Windows boundary fixture after an expected old-wrapper RED. A real Session0,
subprocess/cache/HTTPS coexistence probe is starting; do not resume product
gates on the mocked scheduler fixture alone. No user profile or Stable change.

2026-09-09 05:28UTC: independentbea1 local GUI PASS44→44, original screenshot
inspected; normal close/finish completed05:20:07 and both processes gone.
Windows build task remains Running, progressing through packaging after the
desktop bundle completed. No Windows package/GUI pass yet. Server package
PASS05:15:36 and new scoped installation/version checks passed.

The unchanged cursor reproducer is now wired into the shared full runner as
a required stage before the existing33-case dispatcher. Native-only preflight
and actor cleanup remain separate from the full matrix's TS facts.106 boundary
tests PASS Docker/Arch, plus5 cursor and11 protocol tests. Fresh automatic
local qualification is starting; do not count unit tests as GUI qualification.
No actual failed attempt or repair activation added. Prior PR archives moved
to the Windows VM with hash verification; exact Arch copies removed, recoverable
there. Disk1.3GiB. No integration or Stable/personal installation changed.

2026-09-09 05:14UTC: independentbea1 Linux desktop package PASS05:12:12,
actual1.138.0 commit/entry hashes verified and evidence copied. Workbench hash
46a20e8baad8c866d4a54e346fb8d9dedbca60be8e80113c81df3537d4f1f5b1.
Matching server controller2456625 is live after a4096MiB-heap plan passed.
No GUI is live yet. Windows cache-copy task remains Running; actual robocopy
PID21988 had read/written7.37GB at05:13:24, not a stopped or restarted build.
Tooling81f15091ac2 is committed canonically and mirrored to Arch, not GitHub.
Preserved966 package paths and new canonical Windows source hashes are in
terminal-tab-list-package-controls-20260909.md. No new failed test attempt.

2026-09-09 05:08UTC: resumed after the requested historical-count answer;
that answer-only turn made no goal progress. Source r2 is terminal RED at
04:48:23 with exactly six intended resize-vector assertions,1197PASS/15pending.
Independent raw-based fixbea1e03ff38b passed all source stages04:54:04,
1203PASS/15pending plus storage/API suites. Evidence copied into the workspace.
No new harness failure or repair activation; totals remain10attempts/2cycles
for September9. Native packaged GUI gates have not yet run for this fix.

No build or GUI controller is live. The old archive handle is missing;
revalidated and compared its completed archive twice. Two inactive PR334344
desktop controls are now recoverable archives, with exact directories removed
only after checks. Disk3.7GiB; details in package-archive-recovery-20260908.md.
Preparing independent Linux/Windows packages; no Stable/personal changes.

2026-09-09 04:47UTC: source r1 stopped04:44:03 in the new fixture setup:
TestInstantiationService.stub cannot assign the getter-only config property.
1197 other checks PASS/15pending; six setup errors are one failed attempt,
not six product failures or an established source RED. Original logs retained,
controller/child gone. This is one failure in30minutes and no identified
recurrence of a previously repaired mechanism: total10attempts/2formal cycles.

Test commit55e1ceb6744 uses TestTerminalConfigurationService.setConfig instead,
preserving exact resize assertions and unchanged raw production. A fresh r2
source run is live after a passing1024MiB-heap memory plan (1.55GB current
usage): controller2447344/start39280964, layerschild2447528/start39282463.
Preflight and typechecking pass; do not infer the layout result from this note.

2026-09-09 04:43UTC: isolated test branche8c47d5d35d adds six source cases
covering the full terminal width sequence when the native list appears.
No production changes: its only src diff from1512 is terminalTabbedView.test.ts.
Diagnosis5d9231b6e19 records actual upstream Readline GUI success. Both branches
are retained canonically and mirrored to Arch, not GitHub.

Source RED gate is LIVE: `~/source-cursor-tab-list-red-20260909-r1`,
controller2446184/start39253697; typecheck, layers and transpilation PASS,
Electron regressionchild2446700/start39260673 running. No GUI matrix or other
heavy build overlaps. Reused idle `~/src/vscode-contributed-profile-focus-current/src`:
its production exactly matched1512; the sole prior difference was the f7 API
test, hash52bc87ed, backed up to`~/cursor-source-reuse-20260909/` before replacing
only that file and adding the new test from the pinned canonical archive.

Initial planning lacked the512MiB margin. Scoped file-cache advice over the
idle source/dependency donor, then the completed PR334344 build source,
reduced account usage from8.53GB to6.27GB; the final1024MiB-heap plan passed
with its unchanged1GiB native reserve and512MiB margin. No limit changes,
global cache drops, process kills or failed build attempts were used.
Actual preflight validated source and dependencies. No RED or fix is claimed
until the live test run completes; all release/freestyle/handoff gates remain.

2026-09-09 04:26UTC: repair0358 QUALIFIED in both real GUIs. Tooling commit
e017ddb8778 preserves unit coverage, shortcut normalization and qualification
receipts; mirrored to Arch, not GitHub. Local cleanup04:13:11 and Windows
cleanup04:25:37 are terminal, controllers/children gone. No new actual harness
failure occurred in either qualification; September9 stays9attempts/2cycles.

The unchanged cursor regression on raw-production Windows with the privately
built upstream Readline head is GREEN44→44 at04:23:38. Actual Bash processes
2441258/2441322 mapped the fixed library; system Bash/Readline remain unchanged.
Original physical PNG43ed94c7 was inspected and confirms the complete prompt
and cursor after `$`. Full diagnosis/control evidence is copied to workspace.
This establishes the known external Readline defect and its upstream repair;
it is not another Terminal Sessions defect or a new accepted VS Code build.

Next: extend the isolated cursor test branch with a source invariant against
the unnecessary transient half-width allocation when revealing the terminal
list, then consider the narrow independent VS Code-side fix. Test using the
original system Readline in both enabled GUIs, not a dependency override.
The existing26-fix integration's full33-case passes remain recorded, but all
pending cursor/Stable/freestyle/exact personal handoff gates remain required.
No GUI or heavy build is active; personal profiles/installations unchanged.

2026-09-09 04:10UTC: resumed after the count-repeat answer; that answer-only
turn made no workflow progress. Revalidated the failed Windows operator r1
as terminal infrastructure_failure, controller/child gone since03:58:27.
Repair0358 is OPEN: third failure in30minutes, second formal activation today;
nine actual attempts remain in the history. No product defect is added.

Shortcut validation now has11 passing operator tests on Docker and Arch,
11 Windows-input tests and100 runner tests on Docker. Staged script hashes
match. Fresh local native GUI qualification is LIVE:
`~/harness-shortcut-local-20260909-r1`, controller2431925/start39057941,
smokechild2431983/start39057964. Its own smoke precedes Settings→esc and
cleanup checks. Windows qualification and the private Readline GUI control
must follow sequentially; do not resume product gates on unit tests alone.
No heavy build or second GUI owner; disk1.5GiB, personal profiles unchanged.

2026-09-09 03:51UTC: exact Readline parent1e751ba private build r3 PASS03:48:31,
headb72c50e PASS03:49:14, loader/ELF identities verified. Parent reproduces8
backspaces at1ms/50ms; head has0 in all24 controlled cases. Diagnosis4a38307ca0b
records upstream research and actual dependency comparison. The earlier two
build failures remain failures; isolated linking repair now qualified by both
real builds and controlled Bash execution. No extra formal repair activation.

Fresh raw-production Windows operator is LIVE:
`~/native-cursor-readline-head-windows-20260909-r1`, controller2425305/
start38944918, smokechild2425391/start38945862. Wait for its own smoke and
operator readiness; then set terminal.integrated.env.linux.LD_LIBRARY_PATH
to the private fixed Readline prefix through native Workspace Settings only,
close Settings, run the unchanged cursor regression, inspect original physical
capture and loaded child library, then finish/verify cleanup. This is a
dependency diagnosis control, not a new VS Code fix or acceptance candidate.
No other GUI or build active; disk1.5GiB. User profiles/system libraries intact.

2026-09-09 03:47UTC: shell-only reduction now reproduces exactly eight
backspaces with en_US.UTF-8, correctly bracketed OSC633 prompt markers and
the43-column intermediate size, including50ms inter-resize delays. C-locale,
unmarked prompts and nonwrapping width controls do not reproduce. Arch Bash
5.3.15 dynamically loads system Readline8.3.003. New diagnosis commit85c5ed6b1bd
records the source path, probes and matching upstream Readline report/fix.
Testing exact upstream Readlineb72c50e and parent1e751ba privately before
considering any VS Code-side mitigation. No system/profile changes.

One actual control-build qualification failure03:45:54: upstream shared
Readline was built without a declared termcap dependency and could not load
into Arch Bash (undefinedUP). Compiler/install completed, but original overall
exit127 retained. The first attempted repair misspelled configure's option
as--with-shared-termcap; r2 correctly fails the new ELF check rather than
qualifying a library without the dependency. Use the actual documented
--with-shared-termcap-library and fatal unknown-option checking. This remains
an unqualified isolated repair; both original failures are retained. Fresh
private control builds must qualify; no old result relabeled. September9
total8actual harness failures,1formal trigger-driven activation; two new failures in30min,
not a recurrence of the previously repaired foreground/memory mechanisms.

2026-09-09 03:39UTC: resumed after the requested historical-count answer;
that answer-only turn made no workflow progress. Revalidated no live GUI/build
controller and pristine new diagnosis worktree at966d6805. Exact PR334344 base
Windows completed RED03:25:22,44→36, with final cleanup03:26:13. All six raw,
PR-head and PR-base local/Windows controls are complete; PR not adopted.

Existing base/head remote ptyhost traces both contain resize85→43→75 followed
by eight backspace bytes in Bash prompt redraw output. Passing local trace
contains89→45→79, with no trailing backspaces. The prompt occupies44 columns.
TerminalTabbedView._refreshShowTabs adds its list with Sizing.Distribute before
resizing to the stored list width; TerminalResizeDebouncer immediately forwards
all resizes for small buffers. Investigating transient prompt wrapping and
shell redraw on the separate diagnosis branch before any production fix.
Disk1.6GiB; no new actual harness failure. All Stable/freestyle/handoff gates
remain open; personal installations unchanged.

2026-09-09 03:22UTC: Windows base build completed03:19:09, task Ready/result0
and packaging PID13868 gone. Shared configurer verified4e7455b0774/1.137.0,
configured03:20:19, unchanged production payloads recorded in
`evidence/pr334344-base-windows-build-evidence-20260909-r1/package-qualified.json`.
Do not configure it again; inspect the receipt. Both source-ready and explicit
removed-head-test receipts are retained alongside build-ready/log evidence.

Final PR control is now the sole active GUI owner:
`~/native-cursor-tab-list-pr334344-base-windows-20260909-r1`, controller2409547/
start38764112, smokechild2409646/start38765023. Connected remote-ready and
initial smoke reloads are advancing. No Arch or Windows build remains live.
Wait for its operator state, run the frozen unchanged cursor regression once,
inspect the physical final PNG, finish and verify cleanup. Then the upstream
head/base comparison gate can be documented and a new diagnosis branch opened.
No new harness failure since02:54:44; six failed attempts today, one formal
repair activation, background-console isolated repair qualified. Disk1.6GiB
before launch. Personal profile/build and all pending Stable/freestyle gates
remain unchanged.

2026-09-09 03:08UTC: PR334344 exact head **does not fix the cursor regression**.
Head Windows r2 native regression RED03:03:29,44→36, unchanged fitting prompt
and scale. Original physical PNGec15c756bc1149d299f785e28bcc1ef2
inspected; SHA3598b478ae029a39db18171cc89cc6bd3fb3ab8b8a6c8b4fbd5d2187ce339a73.
Own4-cycle smoke passed and native input/cleanup worked while hidden base build
was live. Finish03:04:33, final cleanup03:04:45; controller2400091 and child gone.

Base local r2 native regression PASS03:07:20,44→44; original PNG3c5cef7da0f6438abd31be1d83b8fd47
inspected, SHAc33fd63b180b10f07168e552ad8307f0b7546c5405eb765406848a7b6febe339.
Own smoke and final cleanup03:08:01 PASS, controller2404626/start38670074 and
operator2406633/start38677134 gone. Both head/local and base/local pass; Windows
head reproduces raw1.138 RED. Full details in cursor-tab-list-upstream-search.

**Only base Windows build is live**, task
`VSCodeRestoration-Build-pr334344-base-20260909-r1`, started02:58:46. Core bundle
completed214.4s; packaging Node13868/creation1788923236490 replaced generation
Node6312 normally. Observe this same task; do not restart. Once Ready/0 and
build-ready matches4e7455b0774, configure through shared helper with explicit
ExpectedVersion1.137.0/Qualityinsider, then fresh Windows native operator and
unchanged cursor regression. Matching base server already separately installed.
Disk1.6GiB; check again before launch. No other GUI or Arch build remains active.

Background-console repair has real overlapping-build GUI qualification and
cleanup; six actual harness failed attempts today, one trigger-driven repair
activation.100 runtime,11 input and7 lifecycle checks PASS. Original failures
and archive recovery paths remain recorded. No new own cursor diagnosis/fix
branch, Stable backport, accepted freestyle or personal replacement yet.

2026-09-09 03:00UTC: exact PR-head Windows build PASS02:44:29, package
configured02:45:17 with explicit1.137.0/634 identity and unchanged JS hashes.
Base Arch desktop PASS02:47:00 and server PASS02:53:19, both exact4e7455b0774;
retained base desktop control and separately installed base server qualified.
Source inputs for PR head/base differ only in remotePty.ts and the head-added
remotePty.test.ts; dependencies/build/extensions match. Base Windows source
staged and head-only test moved recoverably outside source, receipt retained.
Windows base task `VSCodeRestoration-Build-pr334344-base-20260909-r1` is live,
started02:58:46 with Resume/RebuildCoreOnly and the unchanged checked builder.

Two additional actual harness failures: Windows head operator r1 input failure
02:46:50 (same-attempt cleanup failure02:47:14), and base local r1 disk preflight
02:54:44. Six actual failures today, one trigger-driven repair activation.
Details/qualification in `harness-background-console-20260909.md`. The foreground
owner was the elevated copy task, not a locked desktop; new background tasks
hide their console. Wrapper fixture expected RED then real Windows GREEN;
100 runtime+11 input checks pass. Original copy finished02:54:19 and exact
leftover desktop was cleaned through native GUI helpers, preserving r1 failure.
Two more historical archives offloaded recoverably, leaving1.7GiB after server
installation; recheck disk after all future install/copy operations.

Fresh head Windows r2 controller2400091/start38625058 is the sole live GUI
owner, child2400169/start38625928 in its own smoke. Input-free desktop snapshot
r2 shows VS Code foreground and no console while the hidden base build is live.
Finish smoke, run the unchanged frozen cursor regression, inspect original
capture and clean up. Base local needs a fresh r2 after its preflight failure;
base Windows needs completed/configured build before its same regression.
No PR acceptance, new diagnosis/fix, Stable progression or personal handoff yet.

2026-09-09 02:43UTC: resumed after the requested historical-count repeat
(that narrow answer was no progress toward the goal). Verified original
Windows task `VSCodeRestoration-Build-pr334344-20260909-r1` still Running,
same Node19536/creation1788919845212 with advancing CPU/I/O, now packaging.
Do not restart it or copy its source cache before completion.

Exact PR-head local native cursor regression PASS02:26:04, column44→44;
final original screenshot SHA256
`d96024dc925810c6afcaf2f298978eb43c7f427b78132bede0c4e7811c22fb73`.
Root `~/native-cursor-tab-list-pr334344-local-20260909-r1`, own smoke passed,
finish/cleanup PASS02:27:52; no active GUI. This is a control result, not a
Windows fix claim. Raw local also passed. Head Windows remains required.

Canonical PR base4e7455b0774 is staged in the shared Arch source. Head-only
remotePty.test.ts was moved recoverably outside source; base remotePty.ts hash
verified53c4097a09169cc3ea5fa4d8c85f7829efd063aa45771f76045f05a64c55081f.
Additional historical archives moved recoverably to Windows, freeing1.04GiB;
see package-archive-recovery. Source manifest names actual package output.
Read-only3GiB plan now passes its advisory512MiB margin; starting base desktop
r1 through guarded runner. Head installed server and retained desktop unchanged.
No new actual harness failure or diagnosed product defect; September9 remains
4 failures,1 repair activation. All remaining product/release/handoff gates open.

2026-09-09 02:23UTC: repair0210 qualified and resuming. Desktop r3's compiler
exited0 at02:19:21 with3GiB heap, but the final path check failed because a GUI
control manifest was supplied to a build. Retained as fourth actual harness
failure during the same repair. A source manifest now names the real output;
early path validation and all100 runtime checks pass on both hosts. Separate
read-only output revalidation verifies unchanged634 source and packaged1.137
payload, retaining r3's failed status/compile exit rather than relabeling it.
Evidence: `~/pr334344-desktop-output-revalidation-20260909-r1/result.json`.

The completed desktop is retained at `VSCode-linux-x64-control-6343813675`.
Fresh native PR local operator r1 is starting through the shared runner, with
its own smoke gate. Run the frozen minimal cursor test after operator readiness.
The original Windows task remains live; do not start its base cache copy until
it actually completes. September9 count:4 actual harness failures,1repair
activation, no new diagnosed product defect. All PR/base, diagnosis/fix,
Stable/freestyle/personal-handoff requirements remain open.

2026-09-09 02:16UTC: automatic repair triggered02:10:30 by the third actual
harness failure in30minutes (01:54:40 observer,02:02:07 memory,02:10:30 memory).
This is September9's first actual repair activation. See
`harness-repair-cycle-20260909-0210.md`. The read-only budget planner and four
new fixtures now pass;99 runtime checks PASS in Docker and on ArchSurface.
The unchanged guard retains1GiB native reserve and the10GiB hard cap. Explicit
3GiB heap passes its512MiB advisory planning margin; it is not silently clamped.

Actual desktop qualification r3 is LIVE, controller2378800/start38370778,
child2378880/start38371108, after successful preflight02:15:32. Do not claim
the repair qualified until the real package completes and its identity is
verified. Windows PR task remains the original live task, now compiling after
fresh dependency installation. No new GUI or base-build task was launched
during repair. PR/base head refs remain pristine; personal profiles untouched.

2026-09-09 02:06UTC: exact PR634 server build PASS01:58:14; controller2371939
and child are gone, package/source hashes verified. Installed separately under
`.vscode-server-oss-upstream-pr334344`, CLI reports1.137.0/6343813675e.
Windows original build task remains Running, last verified02:05:59, through
fresh remote and extension dependency installation; do not restart it.

Linux desktop r1 never compiled: memory preflight refused02:02:07 after its
bounded candidate cache advice, current6683725824bytes with4GiB heap+1GiB
native reserve. Controller2376616/start38288921 is gone; failed evidence copied.
Investigating remaining file-cache/kernel usage before a fresh attempt; no
limit/guard/heap reduction, no broad process termination or global cache drop.
The01:54:40 UTF16 log-tail observation failure was separately reproduced and
fixed; real Windows fixtures and same-task poll pass (see
`harness-log-tail-encoding-20260909.md`). These are2 actual September9 harness
failures, not product failures. The memory failure's relationship to the earlier
cache repairs is still being diagnosed; no retry or passed gate is inferred.

Two already compressed historical package archives were checksum-verified and
moved to the Windows test host, reclaiming1.79GiB on Arch; recovery locations
are recorded in `package-archive-recovery-20260908.md`. No active installation,
source/history or personal profile was removed. Exact PR head/base GUI gates,
diagnosis/research/fix, Stable and final freestyle/handoff remain pending.

2026-09-09 01:53UTC: resumed after repeating the historical counts (that turn
was no progress). Verified all previous GUI/build processes had ended; no
duplicate controller was started. The minimal cursor/list test is now RED on
raw Windows (44→36) and PASS on raw local (44→44), with original final images
inspected. Both operator controllers/children completed cleanup. Details are
in `cursor-tab-list-regression.md`; the new case is not in the completed33-case
integration matrices yet.

First upstream research found credible open PR334344, exact head6343813675e,
base4e7455b0774, source1.137.0 with different dependency locks from raw1.138.
Both refs now have clean canonical test branches/worktrees. No own diagnosis
or production fix yet. Windows taskVSCodeRestoration-Build-pr334344-20260909-r1
is verified Running (started01:50:12), installing the exact source archive
SHA02f2ade978f842c3c00ca74f163175c16c71ea1893e2c11fdfb5f19b2f426ad8.
Matching fresh Arch dependency installation is live in
`~/src/vscode-upstream-pr334344/src` (tool session60126), with2native jobs and
2GiB Node heap. Prior inactive966 file-cache pages were advised only, not
deleted (291077files,0errors); all earlier packages/profiles remain intact.

The shared Windows package configurer gained an explicit pinned version input
for this PR; its real Windows fixtures PASS, including wrong-version refusal
and unchanged defaults. Fixture evidence is under VMLOCALAPPDATA
`vscode-package-fixture-f7df18b1d8fe4dab873537b8d6190719`. This is planned
version support, not a harness failure/repair activation. September9 actual
failure/repair counts remain0. Next: exact PR head/base GUI regression before
own diagnosis/fix; all remaining Insiders/Stable/freestyle/handoff gates stay open.

2026-09-09 01:30UTC: native rawf7 Windows operator r1 confirmed the cursor
component of the retained hint anomaly without TS, a profile fixture, tmux,
shell input or process restoration. Ordinary sash drags60/120CSS pixels and
back preserved column44. Native + revealed the tab list and moved the original
terminal cursor to36; reselecting it shows the cursor inside the unchanged
prompt. Physical OS PNGf191d6cc338bb9a651909371ef8f61f7c0b6a43f6bb8b4a3f94226b78c5750c9
inspected at original resolution. DPR2/cell7.5 unchanged; prompt still fits.
Evidence and read-only geometry are preserved under
`evidence/native-cursor-resize-upstream-windows-20260909-r1`. Finish/cleanup
PASS01:24:43, both controller2351338/start38003182 and child2353766 gone;
operator success is not product acceptance. Root cause/layer is not yet diagnosed.

Isolated direct-raw test branch `test/terminal-cursor-tab-list-resize-current`
at0b2d4a45814 contains only the minimal native GUI script,5passing oracle tests,
and documentation. No production change. It removes exploratory sash drags.
Fresh Windows raw operator `~/native-cursor-tab-list-upstream-windows-20260909-r1`
is in smoke, controller2357966/start38092005, child2358041, both live. After
smoke, run its FROZEN `harness/cursor-tab-list-regression.py RUN_ROOT`, inspect
the final original image and classify its result, then the local raw control.
First/second upstream research and diagnosis/fix gates remain required; do not
implement another fix from a guessed hint/resize mechanism. No September9
harness failure/repair activation. Full966 local/Windows33 passes remain
valid but cannot close this newly reduced anomaly or accept a personal handoff.

2026-09-09 01:14UTC:966 full Windows33 PASS01:13:15,4776.6seconds with own
smoke and final cleanup. Controller2272167/start37519685 and child2274707/
start37538277 both gone. All33 explicit case passes verified; no harness-failure
markers in case command logs. Final evidence copied to workspace, original
host profiles preserved. Profile-dropdown normal-reopen original screenshot
inspected: three panel rows and complete prompt, SHA8741f00c1e61736417381f216cb249a93cf4730caa81941a6c10daa86e156a36.
Exact full names/tmux identities pass independent assertions. Cases without
success PNGs are not claimed manually image-inspected. Full LOCAL33 is already
PASS on the same966 candidate. No new September9 repair/product failure.

Next native rawf7 Windows operator is STARTING at
`~/native-cursor-resize-upstream-windows-20260909-r1`, through the shared runner
with no TS setup/activation. Require its own smoke before real mouse/keyboard
width-change investigation of the retained hint/cursor observation. Do not
conflate this remaining anomaly with the separately fixed focus race or the
corrected blank-panel inspection error. No Stable focus branch or personal
replacement yet; remaining Stable/freestyle/exact-handoff gates stay open.

2026-09-09 00:49UTC: resumed after the historical-count repeat answer
(answer-only/no workflow progress). Revalidated the SAME full Windows966
controller2272167/start37519685 and child2274707/start37538277 against live
kernel state;22/33 cases now PASS. All native mixed cases and both Terminal
Sessions evolving restart cases passed. Exact GUI workflow is running.
No new actual harness/product failure or September9 repair activation.
Do not restart or overlap this GUI owner. After its final result/cleanup,
reduce the retained native hint/cursor observation; source and GUI evidence
must determine whether it is independent before Stable/backport acceptance.
The required full LOCAL33 pass is unchanged; personal profiles untouched.

2026-09-09 00:24:30 UTC: same966 Windows full33 reached13/33 explicit PASS.
Missing-PTY recovery, ordinary buffer revival and overlapping revival claims
passed; post-revival move is running. Both recorded handles remain live
(controller2272167/start37519685, child2274707/start37538277). No new actual
failure or repair trigger. Missing-PTY native physical capture inspected at
original resolution: retained missing-pty-title-marker editor and complete
prompt, SHA91c8282692adc3b971fc6371d8c1bcf835aabb90ad91ab6cb1dea1bd50be70cc.
Keep that visual evidence separate from its causal oracle, which also passed
original command/shell, failed-attachment/relaunch and exact tmux checks.
Do not call the still-live full matrix accepted. Next gates remain its final
result/cleanup/evidence, direct hint/cursor GUI reduction, then the applicable
Stable/freestyle/permanent-command handoff workflow. Personal profiles untouched.

2026-09-09 00:19UTC: same966 Windows full33 run reached10/33 PASS, including
panel/editor relaunch and all0s/4s/settled reopen-close variants. Missing-PTY
editor-title case is running. Controller2272167/start37519685 and child2274707/
start37538277 remain live; no new actual failure/repair cycle. Original-resolution
editor-relaunch image inspected (SHA570c68ef92378f426884205409d9b79ee78b222a3c749ae6ecd673fec204877c):
terminal a in editor with full prompt/cursor. Settled-after-second-close image
inspected (SHA66993301052378ece63d626ac1c90fd7a217a9a836771ee1892ccd8c5826e4a7):
three panel rows, full active prompt, saved workspace. Exact full names/identities
passed the case's independent GUI/process assertions; visible truncation of
long row labels is not name loss. Partial evidence resynced without touching
the active frozen harness/profile. All remaining gates unchanged.

2026-09-09 00:09UTC: same966 Windows full33 run remains LIVE, controller
2272167/start37519685 and matrixchild2274707/start37538277 revalidated. Six
explicit cases PASS: packaged server creation, contributed focus, hidden tmux
client, title/process reattach, restored panel→editor, restored panel relaunch.
Editor relaunch is running. Hidden-client case completed all3 move/reload/
normal-close/reopen cycles with one client; no new harness/product failure.
No OOM/max events; last measured cgroup8.12GB below hard10GiB. The current
wait is verified against live kernel handles, not merely the status journal.

Partial evidence copied; original-resolution restored-title image inspected
(SHAc816f33ff6ad2a972d89ffbd3c276e1d78c266be44985e25f847d2cbf2078424),
custom name/full prompt present. Restored editor roundtrip image inspected
(SHAe636848ba4624d8f7c4298a887d141c2a96fce694b03200e3fa7bccf51581c46),
terminal a in editor, full prompt, no panel duplicate. These do not certify
unrun cases. Full source ancestry/diff rechecked:966 containsf884 and exactly
the new fix's8 source/test files relative to it.

Supplemental hint/cursor research saved in the contributed-profile upstream
search note and canonical tooling aef2ae692fb (pushed only Arch mirror).
Strongest additional candidate is open zoom/DPR PR309165, exact head
d8d5dd833e7e8ee09744d49865749f650c755b08; NOT tested or established as our
bug. Issue291679 is explicitly distinguished as process-revival cursor drift.
No competing resize fix implemented; next direct GUI reduction remains gated
on current GUI owner finishing. September8 repair total remains21actual+1
retrospective; no new September9 failure/repair activation so far. Stable focus
backport, full gates, fresh freestyle and personal handoff remain incomplete.

2026-09-08 23:54UTC: integration966 Windows focused GUI r1 PASS23:52:18,
187.5s with its own4smoke and cleanup. Controller2268547/start37492904 and
child2271062 verified gone. Final image reopened at original resolution:
new third row selected, complete prompt/cursor, SHA
df73d51bc44e1be8a81b1eab3d7783d26e5284aef6c19ca55eb909895ba25f38.
Full33 Windows r1 is LIVE, controller2272167/start37519685, smokechild2272252/
start37520776, exact966 client/server and TS0.22.2 validated in preflight.
No new failure since repair2329. The local full33 PASS remains separate.

After the full Windows run completes, inspect its evidence, then directly
reduce the already-recorded hint/cursor-resize observation on the preserved
rawf7 Windows package in a fresh native operator (no concurrent GUI owner).
The original pre/post images were reopened at original resolution this turn:
the post-profile-creation cursor and hint really overlap the old prompt end,
unlike the corrected blank-panel claim. No cause, new fix or standalone
regression is asserted yet. Prefer a simple native width-change reduction
before requiring the contributed-profile fixture; preserve before/after GUI,
canvas/DOM geometry and actual output evidence. Keep the historical hint-PR
gate if diagnosis establishes it as a candidate solution. Do not declare this
resolved merely because the focus fix selects another terminal. Stable focus
backport and final freestyle/personal handoff remain unstarted and gated.

2026-09-08 23:49UTC: independent824 Windows native-focused GUI PASS23:48:41,
186.8s, own4smoke and fixture uninstall/cleanup PASS; controller2264828/
start37471344 and child2267507 gone. Both new profiles were correctly selected
and keyboard-focused without corrective input. Final original PNG inspected,
SHAc518ac955e4d21e2c527d414a9915b0d8718f63708d09ca7de6279c71bfafc25;
three rows and complete prompt. Native preflight has extension:null/no TS
setup. Independent raw Windows RED versus independent fix GREEN is established.

Integration966 Windows compatibility configuration PASS23:45:23, no production
payload changed; productSHA6164ab25d2802b833bc073e12c7fe9a663ed3c3020a6d81630c02e5fcbd5fde5.
Build/source/configuration receipts and log copied to workspace evidence. This
cached build uses source-ready.json (no separate core-source-ready.json exists;
an attempted optional copy reported that missing file, not a build/test failure).
Integration focused Windows r1 is STARTING through the shared runner; only one
GUI run at a time. Repair2329/tooling073144c7dd3 committed in canonical repo,
staged and pushed only to Arch mirror. No new harness or product failure.
Full Windows, separate hint/cursor investigation, Stable and fresh freestyle/
personal handoff remain open; don't start Stable before Insiders gates.

2026-09-08 23:44UTC: resumed goal after answering the user's historical-count
repeat request (that answer-only turn made no workflow progress). Repair2329
is QUALIFIED: blank-panel claims were misread screenshots, not product defects.
Original-resolution images show full prompts; new read-only region helper
passes12/12 tests on Arch (Docker9PASS/3explicitSKIP), with actual Linux,
physical-display, Windows and uniform-negative receipts preserved. This is21
actual repair activations today plus1 retrospective trigger. Historical errors
are retained with explicit correction; no production or GUI assertion changed.

Integration966 full LOCAL33 passed23:21:09, elapsed2144.4s, cleanup and frozen
inputs verified by the runner; controller2178554/start37110334 and child gone
on recheck. Native observation operator passed smoke and normal GUI close/
reopen with a complete physical-screen prompt; ended23:29:24 and both handles
gone. Neither record substitutes for Windows/freestyle acceptance.
Windows966 build task Ready/result0, completed23:26:21; revalidated23:43:12,
Node19108 gone, no package-qualified receipt yet. Independent824 Windows
build/config already PASS, focused GUI still pending. Next: canonical repair
sync, Windows966 compatibility configuration, independent824 focused GUI,
then966 focused/full Windows. No Stable focus backport/personal changes yet.
The separate hint/cursor-resize/PR gate remains unresolved; do not conflate it
with the corrected blank-panel interpretation.

2026-09-08 23:12UTC: independent Windows8241 build PASS22:56:55; taskReady/0
and original Node21988 gone. Shared explicit-Insiders package configuration
PASS22:57:57, no production payload modified, productSHA
c6f5694c5e065d8a5b72324d4ab487550f544d842207888f6f87279eff967cdc.
Read-only native Windows/server preflight also PASS (no TS setup dependency),
including exact8241 client/server and fresh signing challenge. Receipts/build
log/native-preflight.json copied into
evidence/contributed-profile-focus-independent-windows-build-evidence-20260908.
No independent Windows GUI GREEN yet; this is configuration, not GUI acceptance.

Integration Windows copy taskPrepare-966d68 Ready/0,264393files/7.045GiB,
finished23:06:07. Source-966d68 preparation Ready/0, all37 canonical core hashes
verified after archive extraction, receipt completed approximately23:07:08.
TaskVSCodeRestoration-Build-966d68-20260908-r1 is LIVE, started23:08:37;
last observed23:09:54 compiling generated resources with no errors. Root is
vscode-contributed-profile-focus-integration, explicit commit966/Qualityinsider,
Resume+RebuildCoreOnly with verified unchanged build/extension/dependency inputs.
Poll that exact task with query-windows-build-task.ps1; do not restart it.

Integration local full33 remains LIVE: controller2178554/start37110334 and
matrix2181013/start37117782.26 cases passed through TS profile-menu panel
restarts and hard/graceful panel-name retention; native Save Workspace As
panel-layout is running. No new failed
attempt since22:39. Both TS evolving-layout cases passed their topology/client
assertions. Their current/old-control images also show a blank inactive panel;
both original full frames were inspected and hashes retained in
inactive-panel-restoration-observation-20260908.md. This is an open direct-GUI
rendering check, not an established new defect or a reason to weaken assertions.
No final acceptance while it or the existing hint/resize observation is unresolved.

Next GUI owner, only after the local matrix completes and the Windows builder
is terminal: independent8241 Windows focused native-contributed-profile-focus,
then integration966 focused/full Windows. Configure966 using the same explicit
Insiders helper and verify its matching server first. No Stable focus backport
until both Insiders independent/integration gates pass. The new current matrices,
Stable backport/matrices, hint/PR and inactive-panel checks, fresh Windows
freestyle and exact permanent-command personal handoff remain required.

2026-09-08 22:55UTC: integration local full33 matrix is LIVE, controller2178554/
start37110334 and matrixchild2181013/start37117782,7 cases passed through
restored-editor relaunch; immediate close/reopen timing is now running.
Its own4-cycle smoke passed. The source, desktop/server package, local focused
and raw/independent controls are copied into workspace evidence. Local focused
r2 PASS22:44:34, controller2174974 gone; final full frame inspected, SHA256
aa64f05e18cc2998b532d5c4a3f5c0ff612852bbb88d827eb992e8861f6918f0.
Full-matrix restored-editor and panel-relaunch frames were separately inspected:
named `a`, correct placement and complete prompt. This is partial evidence,
not full acceptance. Server966 is installed with TS0.22.2 in its own data root.

Windows independent8241 build task remains Running, packaging Node21988 with
stable creation identity; its read/write/CPU counters progressed between probes
(read2.34→3.01GB), despite a quiet log after a nonfatal deprecation warning.
Integration966 Windows source archive/manifest are staged in VM Downloads;
no copy/build started yet. Dependency/build/extension parity is verified, and
37 changed core hashes come from canonical Git objects, not sparse files.
After independent package completion, integration packaging may proceed in its
separate root while the local matrix runs; this does not bypass the independent
Windows GUI gate or accept either package. GUI lanes remain sequential.

Tooling/documentation commitscf37ad24312 ande7d5e16bc44 are retained in the
canonical repo and pushed only to the Arch mirror. WORKFLOW/AGENT now clearly
distinguish the historical20-fix inventory,25-fix completed inner matrices and
pending26th focus candidate. Two invocation/setup failures22:38/22:39 remain
recorded; no further actual failure, repair count20+1retrospective. No Stable
focus backport or personal installation change. Windows/full/Stable/hint-PR/
fresh freestyle/exact permanent-command handoff remain open.

2026-09-08 22:41UTC: integration-local focused r1 preflight failed22:39:46
because its declared packaged-server probe requires the966 server product,
which was still building/not installed. No GUI scenario or smoke started;
preserve the failed root. This is a second actual orchestration failure in30min,
not a product failure. The preflight correctly rejected incomplete inputs;
do not remove the probe or change assertions to pass. Wait for the existing
server build's terminal PASS, install/verify its separate root, then use fresh
focused r2. Windows independent build task is verified Running with pinned
builder5a7b6149 and source8241. No other GUI owner exists.

2026-09-08 22:40UTC: resumed after the count-repeat answer (that answer was
status-only, not workflow progress). Revalidated actual task/process identities:
integration Linux package966 PASS22:32:13, controller2163269 gone; Windows
independent source-cache task Ready/result0, copied264392files/7.045GiB, ended
22:32:25. Its separate source-preparation task Ready/result0, prepared22:38:16.
Starting the independent8241 Windows core build and integration local focused
GUI; verify their new receipts rather than assuming launch means completion.
Matching integration server controller2169023/start37068158 is LIVE with
child2172458/start37071112 at server-copilot. Arch memory3.56GB, max/oom/kill0.

Raw-upstream Windows GUI r1 completed22:22:46 with the expected product RED:
regression-bash-1 exists but the old bash remains selected/focused for30s.
The screenshot was inspected and its hash retained in the package-controls
note. This independently reproduces the focus bug on unmodified1512 production
(test branchf7); it is not a harness failure. Native preflight records no TS
requirement, no VSIX snapshot/environment export, and no installed TS needed.
Independent local native-only requalification r2 PASS22:26:15; its final full
image was reopened22:39, showing the new third row selected and a complete
prompt/cursor. No Windows independent GREEN or full integration pass yet.

One new harness invocation failure22:38UTC: used --heap-mib instead of the
runner's --heap-mb; argument parsing stopped before creating a controller/root.
Corrected after checking the parser; the server controller above passed
preflight. Retain this one failed attempt (not a product failure). No third
failure in30min or established recurrence of a previously repaired mechanism;
repair count remains20 actual plus1 retrospective. Personal profiles unchanged.

2026-09-08 22:20UTC: raw upstream Windows GUI r1 is LIVE, controller2156248/
start36954460, smokechild2156356/start36955348. Preflight verified exactf7
desktop/server, branded bootstrap and a fresh signing challenge. It is the sole
GUI owner. Continue this run; a raw Windows RED has not yet been observed.
Windows build task completed successfully22:12:37, package configuration
PASS22:16:11 with original metadata retained and unchanged production hashes.

Integration966 source checks PASS22:14:59, all six stages;1259Electron+15pending,
storage/API gates passed. Controller2154252 gone, evidence copied. Independent
local GUI8241 PASS22:06:19 (own smoke, both creations, cleanup); screenshot2 is
byte-identical to the visually inspected raw-local control, SHAaa64f05e18cc...
and exact named selection/focus observations passed. Independent server build
PASS22:10:36, controller2149720 gone; server installed separately at
~/.vscode-server-oss-contributed-profile-focus-independent/.vscode-server-oss/bin/8241f4027d6d00e2f5b7886b8276c24d9fe9160d.

Audit correction: common native preflight still required/inspected a TS package
and, remotely, its installation, despite all native GUI actions disabling it.
That setup-only dependency is removed for native-only focused/operator/smoke
scope, without changing full/TS checks or product assertions.95 boundary tests
PASS in workspace and Arch (four new tests). Real raw Windows preflight now
records terminal_sessions_required=false/extension=null, with no installed TS
needed in this new server. This is proactive independence coverage, not another
failed attempt/repair activation. Local native requalification remains to run
under this frozen-input change. Do not overstate older native setup independence.
Raw/fix Windows GUI, integration packages/matrices, Stable, hint/PR and final
freestyle/handoff remain open. No source build is live now; TS code unchanged.

2026-09-08 22:04UTC: independent Linux package8241 PASS22:03:27;
controller2142077/child2142180 gone. Starting its focused local GUI check in
contributed-profile-focus-independent-local-20260908-r1; verify the new handle.
Raw Windows build taskVSCodeRestoration-Build-f7de0d-20260908-r1 remains live,
started21:55:35, core bundling; no log warning from repaired observation helper.
Its raw core replacement/archive hash receipt is retained, old core backed up.

Canonical integration branch integration/terminal-restoration-contributed-profile-focus-current
created at966d68056426fd743750419c9b876f13e4422486, mergingf884+independent8241.
Only test imports conflicted, both old/new tests retained; no integration source
or GUI pass yet. Independent branch and integration pushed to the actual Arch
build mirror, with no GitHub push. No Stable backport.

The shared Windows metadata configurer now accepts explicitInsiders1.138.0,
keeping Stable1.135.0 as default. Its real Windows fixtures PASS for both lines,
including wrong-line refusal, backup/hash preservation and Insiders server
bootstrap identity. No production payload changed by those fixtures. Actual
Windows package configuration waits for its existing build's terminal result.
Repair2148 remains qualified,20actual cycles+1retrospective, no new failed
qualification. Another inactive2.8GiB package was archived/compared twice and
removed recoverably; see recovery note. Current disk7.2GiB. Goal remains open:
independent Windows RED/GREEN, integration/full matrices, Stable, hint/PR,
fresh freestyle and personal handoff all remain required.

2026-09-08 21:53UTC: repair2148 qualified: six actual Windows observer fixtures
PASS, real copy task Ready/result0 (completed21:50:27), no log warning. New
explicit Bash server installation PASS and fresh vsda challenge validated `ok`.
No controller/build/GUI is live at this instant. This is20 actual repair cycles
today plus1 retrospective; see repair2148 for all retained timestamps. No new
VS Code or Terminal Sessions defect was inferred from these infrastructure
mistakes. Resume Windows source preparation in its existing scoped new root;
do not recopy into a second candidate merely because an earlier poll failed.

Raw server package completed21:46:19, controller2135457 and child gone; build
and local GUI receipts copied into workspace. Installed matching server:
~/.vscode-server-oss-contributed-profile-focus-upstream/.vscode-server-oss/bin/f7de0d02fdfb66cf37722476a2cbfc97a4c4ff3a.
Its branded CLI and signature module are valid. Windows raw-upstream build/GUI
remain pending, as do independent fix GUI, integration, Stable and hint/PR gates.
Disk2.1GiB; preserve/reclaim inactive artifacts before another large Linux output.

2026-09-08 21:46UTC: resumed after answering the user's count-repeat request;
that status-only turn made no workflow progress. Revalidated the existing raw
upstream Linux build: controller2125581/child2125662 gone, package PASS21:36:12,
exactf7de0d02fdf source (unmodified1512 production plus regression/docs).
Raw upstream local GUI r1 PASS21:41:24, own4-cycle smoke and both contributed
profile creations; controller2130285 gone. Evidence copied and second-created
full screenshot inspected: new row active, complete prompt and input cursor.
The raw upstream Windows GUI baseline is still pending; no independent GUI RED
is claimed from the source-only assertion or the earlier f884 integration RED.

Raw matching server build is LIVE:2135457/start36740218, last observed child
2138835/start36743232, server-copilot stage. Windows source-cache copy task
VSCodeRestoration-Prepare-f7de0d-20260908-r1 is being polled; VM has no other
builder and178GB free. Exact new root vscode-contributed-profile-focus-upstream
preserves existing f884 and Stable clients. Do not restart either live handle.

One failed test-launch attempt at approximately21:39 used the workspace's
scripts/ prefix on Arch's flat staging directory; no controller was created.
Corrected to the existing flat entry point and the same fresh run root passed.
Retain this startup mistake as a harness failure, not a product failure or a
whole-scenario retry. With21:23:36 there are two failures in that rolling30min;
21:05:59 is outside it. No third-failure or proven repaired-mechanism recurrence
triggered another cycle. Count remains19 actual cycles plus1 retrospective.

Reused build-source and preserved control package paths are documented in
contributed-profile-focus-package-controls-20260908.md. Personal profiles and
permanent launchers remain untouched; no Stable focus backport yet.

2026-09-08 21:30UTC: source fix8241 r3 PASS21:28:26, all six stages;
1200 Electron+15pending,10 storage,6API including shell/customPTY/reversed
concurrent IDs. Controller2123953/finalchild2124831 gone. Fixture cleanup
qualified; source-input identity and memory guards passed, no OOM/max events.
Evidence to copy, then independent packaged GUI baseline/fix and integration
gates. No new accepted GUI candidate or Stable backport; hint/PR gate pending.
Archived exact inactive pre-pending-persist package recoverably; disk5.4GiB.
Plan to reuse the idle, materialized Insiders build worktree after preserving
its generated Copilot manifest and currentf884 desktop output. Do not duplicate
its7GiB dependency tree or overwrite the acceptedf884 package in place.

2026-09-08 21:26UTC: independent fix source r1 stopped21:20:03 on TS7030
(new error branch omitted an explicit return); corrected inecb24. R2 compiled,
passed layers/transpile,1200 other Electron tests+15pending, and the original
shell acknowledgement assertion is GREEN. The new custom-PTY assertion also
passed, but its fixture missed the normal renderer-close notification; a
process-listener DisposableStore leaked at afterEach21:23:36 and aborted the
remaining API suite. Count this as one fixture/harness failed attempt, not
two for its secondary unexpected-console diagnostic. Fixed in8241f4027d6 by
closing the created terminal through $acceptTerminalClosed in finally; no
product assertion weakened. R3 remains to run/qualify. Together with21:05:59,
there are two actual harness failures in the rolling30-minute interval; the
compile error is product implementation work, not a harness failure. This is
not recurrence of07:11's direct-console logging mechanism. No extra repair
cycle triggered yet. Both original runs/logs retained, no source job live now.

2026-09-08 21:18UTC: new automated plain-bash contributed-profile GUI case
PASS locally21:10:22 and RED on Windows→SSH21:14:07, same unchangedf884.
Windows retains bash active and new regression-bash-1 inactive; exact input
and readonly samples/screenshots preserved and visually inspected. Both own
smokes PASS; controllers2113267/2116597 and children gone; fixtures uninstalled.
Full suite now requires this new invariant plus a manifest-pinned fixture.

Independent Insiders fix branch exists on direct1512; commitb33242b55dd joins
creation acknowledgement and returns exact instance ID, including custom PTY,
default/fallback/AgentHost providers. Original regression is preserved/strengthened;
new tests cover reverse-order concurrent completion and target identity.
Source-fix run `~/source-contributed-profile-focus-fix-20260908-r1` starting;
verify its live controller before proceeding. No other GUI/heavy build active.
No Stable changes or personal handoff. See contributed-profile-focus-fix.md.

One authoring/qualification check at21:05:59 found the new fixture preflight
guard shadowed the existing server-required error assertion; fixed guard order
and added its own missing-fixture coverage.91 runner tests now PASS locally
and on Arch, plus new observer/scenario failure-injection checks. Retain the
failed attempt; no third-in-30-minute or same-repaired-mechanism trigger arose.
Today's actual repair-cycle count remains19 plus1 retrospective old trigger.

2026-09-08 21:04UTC: revalidated diagnostic run2106400/child2108005 terminal,
completed20:52:14. Trace proves profile caller resumes before main-thread
terminal creation; exactly one intended API assertion RED,3 API controls and
1256 other Electron checks PASS+15pending. Evidence copied to workspace.
Second upstream search documented; no credible claiming profile-focus PR found.
No GUI/build active at this checkpoint. Next extend exact dropdown GUI coverage
and establish raw-upstream GUI baseline before independent focus fix acceptance.
Separate hint-overlap/PR gate remains pending. No personal installation changes.

2026-09-08 20:46UTC: source r2 completed20:41:16; exact new terminal-profile
ordering assertion RED (true!==false),3 API controls PASS,1197 terminal/storage/
extension tests PASS+15pending,10 storage tests PASS, compilation/layers/transpile
PASS. Controller2101961 and final child2103171 gone. Source-memory repair2038
QUALIFIED;89 runner checks plus real default1GiB source run, no OOM/max events,
memory returned to1.64GB. Both original failures retained,19 actual repair
cycles today plus the existing1 retrospective trigger (one new cycle since
the19:22 count report). No GUI or heavy build currently active.

First upstream research is documented in
contributed-profile-focus-upstream-search-20260908.md: strong historical issue
#125125, both of its closure commits already included in the unmodified base;
no separate credible profile-focus PR found. Open#319855 is disposed-instance
cleanup, not this failure. Separate hint report#286080 has historicalPR286392;
its specific hint-reduction/PR gate remains pending before any hint fix.
Next: isolated profile diagnosis and second research gate, independent fix,
both enabled integration matrices, then Stable workflow and fresh freestyle.
Keep independent baseline GUI verification explicit; current direct-upstream
RED is source-level, actual Windows GUI RED used f884 without TS. No source
fix or accepted new freestyle. Personal installation remains unchanged.

2026-09-08 20:40UTC: minimal ordinary-bash contributed profile reproduced
the new selection anomaly twice on Insiders f884 Windows→SSH with TS disabled
and no tmux invoked. Second creation selects previous contributed terminal#1,
not new#2. Native OS/no-input screenshots and exact receipts are preserved
in contributed-profile-focus-observation-20260908.md. R2 operator ended cleanly
20:34:23, controller2092370/child2096085 gone; test fixture uninstalled.
Isolated direct-upstream test branch now7d2f097409d with a source acknowledgement
ordering assertion. No sourceRED/diagnosis/fix claimed yet.

Automatic harness repair reopened20:38:02 when source runr1 requested default
6GiB heap and was refused safely. See harness-repair-cycle-20260908-2038.md.
Source-check default now explicitly1GiB, packaging unchanged;89 runner tests
pass. One earlier rejected overlapping observation at~20:28 is retained too.
Fresh real qualification/sourceRED run
`~/source-contributed-profile-focus-red-20260908-r2` is LIVE at typecheck:
controller2101961/start36357271, child2102042/start36357526. No GUI owner or
other heavy build. Verify these identities/current output before continuing.
Both original complete matrices remain passed, but new inner iteration,
fresh freestyle and personal handoff are pending. No new confirmed upstream
defect number until independent baseline and diagnosis distinguish the cause.

2026-09-08 20:21UTC: Insiders native control with built-in JavaScript Debug
Terminal selected the newly created terminal correctly; NOT RED. Its r1 GUI
operator finished and controller2081229/child2083765 are gone. Canonical
isolated test branch `test/contributed-terminal-profile-focus-current` now
has test-only minimal bash/tmux profile fixture641add7e11c on direct upstream
1512d0c4bf14ee644cf3e8617930beae20999e00. No production changes/diagnosis yet.
VSIX0.0.1 hash and dedicated-server temporary installation are documented in
contributed-profile-focus-observation-20260908.md. Native Windows operator
`~/contributed-profile-focus-insiders-windows-20260908-r2` is starting via
the shared runner; verify its exact controller/smoke before GUI actions.
Do not call the fixture an independent failing regression before observing it.
Both full Stable/Insiders matrices remain passed; freestyle and handoff remain
unaccepted. No new harness failure or confirmed upstream/TS bug number.

2026-09-08 20:01UTC: fresh Stable Windows freestyle found a repeated active-
selection anomaly. Native dropdown→Persistent Session creates workspace#1
but keeps bash active; after manually selecting#1, another dropdown creation
creates#2 but keeps#1 active. Both new tmux sessions have one client and normal
shells. A separate initial Copilot hint overlaps the narrowed old bash prompt;
it is not a second terminal canvas. Original/no-input/native-OS captures and
pre-selection SQLite snapshot are preserved. See
contributed-profile-focus-observation-20260908.md for exact input/capture IDs.
This freestyle is NOT accepted. No production change or new confirmed upstream
defect number yet. Preserve/finish its scoped owner, reduce without Terminal
Sessions on Insiders, and enter the independent regression/research/diagnosis/
research/fix workflow if confirmed. Do not hand off merely because both full
matrix lines passed. No actual input/harness failure was observed here.

2026-09-08 19:47UTC checkpoint: full Stable Windows r1 PASS19:46:21UTC,
all32 cases plus own4-cycle GUI smoke,4685.5seconds. Identity checks and ps
confirm controller1990585, matrixchild1992893 and smokechild1990669 gone.
No recorded harness failure or command-log harness/traceback/timeout marker.
Final evidence copied; final profile-dropdown, hard/graceful TS evolving and
all three early-close frames inspected, plus earlier title/location/relaunch/
causal-fallback frames. Full-prompt saved-workspace first/no-input5s images
matchSHA694df75a8ec6415cd1b3a5d102a064ab3c500d484c1e6226680328ab8a9095ac.
Both enabled full Stable gates and both Insiders gates now pass. No new bug.

Fresh Windows freestyle operator is STARTING via the same qualified runner:
`~/stable-verified-backports-freestyle-windows-20260908-r1`, unchanged50fa
client/server and VSIX0.22.2. Verify its live controller and own smoke before
interacting. It must remain the sole GUI owner. No exploration script was
prewritten; use recorded native mouse/keyboard operator actions and inspect
after each. Include Reload and full normal close/reopen, explore beyond the
existing regressions, and preserve every unexplained anomaly. Manual mode's
clean exit is not acceptance; document the actual observations separately.
After a no-new-issue round, exact personal installation/upgrade/rollback and
permanent-command GUI tests remain required before handoff. Personal setup
is unchanged. Disk4.0GiB after recoverable archival of two more inactive
controls; see package-archive-recovery-20260908.md. No build is active.

2026-09-08 19:24UTC checkpoint: full Windows r1 has22/32 explicit case
passes, now including both Terminal Sessions evolving restart cases and the
exact GUI workflow. Controller1990585/start35567413 and matrixchild1992893/
start35580837 remain identity-checked LIVE; profile-dropdown panel restarts
are running. Continue that exact owner, not another GUI session. Final hard
and graceful evolving screenshots were inspected: panel workspace#1 and
editor workspace#3/#2/#4, complete prompts, no misplaced duplicate. Their
final per-session client oracles both PASS with empty mismatches. Existing
yellow Git environment warnings retain the separately established explanation.
Partial evidence copied; final Windows/freestyle/personal-installation gates
remain required. Disk1.7GiB; no build active, no new failed test attempt.

Count audit requested19:16UTC, answered19:22UTC: prior answer13:53:50UTC
reported11 actual repair activations plus1 retrospective missed trigger.
Seven subsequent activations are documented at14:04,14:30,14:47,14:50,
15:13,16:01 and16:45: today's total18 actual plus the same1 retrospective
trigger. Failed qualification retries within an already-open cycle are
retained failures, not extra activations. Since that prior answer there are
two confirmed defects in our own Stable backport/composition (nonpersistent
neighbor and cancelled paired snapshot), no additional upstream VS Code bug,
and no Terminal Sessions bug. Last actual test/harness failure17:03:33;
repair1645 qualified17:09:59. Ordinary missing-file inspection attempts are
not failed GUI/harness qualification attempts.

2026-09-08 19:08UTC checkpoint: full Windows r1 is halfway through,16/32
explicit case passes. Native overlap, post-revival move, drag-location race
and hard/graceful evolving layouts have passed after the first11 cases below.
Both evolving cases end with four editor terminals and verified expected
tmux clients. Controller1990585/start35567413 and matrixchild1992893/
start35580837 remain LIVE on native-hard-mixed-1. Continue that exact run;
do not start a second GUI owner. No new failed attempt or product anomaly.
Current memory about7.0GB/10GiB cap, anon1.5GB/file4.9GB, recent pressure0
and max/oom/oom_kill counters0. Disk about1.8GiB, no build active.
Partial evidence refreshed in workspace. Source50fa, VSIX0.22.2 and frozen
harness code are unchanged; remaining full Windows/freestyle/exact personal
installation gates remain required. Local and both Insiders full passes
remain valid. Personal installations/profiles have not been replaced.

2026-09-08 18:54UTC live update: Windows full r1 now has11/32 explicit case
passes, adding causal missing-PTY fallback and ordinary buffer revival to the
nine below. Same controller1990585/start35567413 and child1992893/start35580837
are alive on native-overlap-revival. Settled timing, missing-PTY CDP/native-OS
and ordinary-buffer final screenshots were also copied and inspected: expected
editor/panel placement and complete shell prompts, no anomaly. Source/harness
code/VSIX unchanged; no new failed attempt. Disk about1.8GiB. Continue this
run, never another simultaneous GUI owner; full Windows/freestyle/personal
handoff gates remain outstanding.

2026-09-08 18:50UTC checkpoint: same Windows full r1 controller1990585/
start35567413 and matrixchild1992893/start35580837 are LIVE. Nine of32 cases
now PASS: packaged server, hidden-client3cycles, title/process reattachment,
restored panel→editor, panel/editor explicit relaunch, and0s/4s/settled close
timings. The causal missing-PTY editor-title case is running. No new product
anomaly or harness failure is recorded. Final reattachment, panel→editor,
both relaunch and0s/4s screenshots have been copied and inspected: expected
names/placement/visible terminal counts and complete prompts, no duplicate or
error dialog. Long panel labels are visually truncated by the normal UI;
their full exact names and tmux identities are checked separately by the
regression assertions. Earlier smoke frame4 was also inspected: the real
remote README is open and connected. Partial evidence is copied to workspace;
keep original profiles on hosts and recopy final results after completion.

Disk is steady at about1.9GiB, no build or second GUI run is active. Both full
Insiders lanes and the full Stable local lane already passed; do not rerun
them without a change that invalidates their evidence. Remaining: finish this
full Windows suite, inspect final artifacts/cleanup, fresh Windows freestyle
on unchanged50fa+VSIX0.22.2, then exact personal installation/rollback/permanent
launcher tests. The manual operator protocol has been reviewed for that later
round; no exploration script or parallel operator was started. The goal
remains active and the personal installation is unchanged.

2026-09-08 18:31UTC live update: Windows full r1's own GUI smoke PASS18:30:29
(all4 Reload/native-close cycles,3reopens, keyboard/mouse/screenshots).
The full matrix started18:30:30: child1992893/start35580837 beneath the same
live controller1990585/start35567413. Smokechild1990669 is no longer the
active child. Continue polling this exact run; Windows full is not yet a pass.
No new failure. Partial evidence copied; original Windows profile remains on
the VM. The detailed18:28 checkpoint and remaining gates below still apply.

2026-09-08 18:28UTC checkpoint: full Stable local32-case r1 PASS18:22:19,
1951.0seconds, including its4-cycle GUI smoke. Identity checks and ps confirm
controller1918710, matrixchild1920810 and smokechild1918771 gone. No new
harness failure, unresolved product issue or command-log failure/timeout
marker. Terminal evidence copied to workspace; final missing-PTY/buffer,
timing, relaunch, profile-dropdown and hard/graceful Terminal Sessions layout
screenshots inspected. Final mixed early-close first/no-input5s frames are
identical df7cc4ac955abe926647ccba729cc4d966b2ff0cbf7dcda4e65b3d3ef14dbf77,
with both editor and panel prompts complete. The original complete profiles
remain on ArchSurface. See the release checklist for precise evidence scope.

The full Stable WINDOWS32-case r1 is now LIVE:
~/stable-verified-backports-full-windows-20260908-r1,
controller1990585/start35567413, smokechild1990669/start35568292.
Preflight and Windows frozen snapshot passed; its own GUI smoke is running.
This is the sole GUI owner; do not launch another matrix/operator. Same50fa
client/server and VSIX0.22.2; no production/harness-code change in this turn.
Repair1645 remains qualified; no new failed test attempt since17:03:33.

Disk fell to1.4GiB, so the inactive cd2813 server packaging output was archived
with two successful full ACL/xattr comparisons, then only that exact unpacked
copy was removed. Recovery archive/hash/instructions are recorded in
package-archive-recovery-20260908.md; current installations, source, profiles
and evidence are unchanged. Free space recovered to2.0GiB before Windows
preflight. Keep monitoring it; no heavy build is active. Remaining gates:
finish full Windows, fresh Windows freestyle on unchanged50fa+0.22.2,
then exact recoverable profile-preserving personal installation and permanent
command tests. Linux→SSH remains skipped by user request. Goal not complete.

2026-09-08 18:10UTC checkpoint: full Stable local r1 remains LIVE on the same
identity-checked controller1918710/start35336657 and matrixchild1920810/
start35344005. Twenty of32 cases now explicitly PASS, including all three
mixed-ID repetitions, native hard/graceful evolving layouts and Terminal
Sessions hard evolving. Terminal Sessions graceful evolving is running.
No new product or harness failure is recorded. The existing missing-PTY,
buffer-revival and zero-delay second-reopen screenshots were copied and
visually inspected: correct named editor / three panel terminals, complete
prompts and no unexpected duplicate or dialog. Cases without saved final
screenshots are not claimed visually inspected; their GUI/topology and exact
tmux-client assertions remain separate evidence. Partial run artifacts are
copied to workspace; recopy terminal results after completion.

Disk2.4GiB free; no concurrent build or second GUI lane. Matching50fa package,
server and VSIX0.22.2 identities verified in this run's preflight. Windows full
must wait for local completion and cleanup. Exact personal-handoff script
audit is saved in personal-handoff-audit-20260908.md (toolingb4add757e77,
canonical and Arch mirror only). This is preparation, not installation;
historical installers still do not install50fa. Remaining gates are unchanged:
full local, full Windows, fresh Windows freestyle on this same candidate,
then exact recoverable profile-preserving personal installation/launch tests.

2026-09-08 17:50UTC checkpoint: Windows focused11-case run PASS17:48:48,
1673.7seconds, including GUI smoke and successful scoped cleanup. Controller
1893887/start35163254 and matrixchild1896301/start35179908 are gone. All11
selected cases explicitly passed; evidence copied to workspace (original
profiles retained on hosts). Final placement, panel/editor relaunch,0s/4s/
settled timing, causal missing-PTY (including OS capture), buffer and initial-
workspace early-close frames were inspected, with no anomaly observed.
The early-close first and5s no-input frames are identical SHA256
c5cebc43af7e86ce00b945e9be4fa0c733cc768378729c31b02196cd80f43cd9 and show
both panel and editor prompts. All11 local focused cases plus both native
neighbor controls already pass. Candidate50fa and VSIX0.22.2 are unchanged.

Full32-case Stable LOCAL matrix is now LIVE:
~/stable-verified-backports-full-local-20260908-r1,
controller1918710/start35336657, smokechild1918771/start35336681.
It is the sole GUI owner; no build is running. Windows full matrix must wait
for this run and cleanup, then use the same manifest in a fresh Windows root.
Repair1645 remains qualified; no additional harness failure since17:03:33.
Disk2.9GiB free. Keep bounded live-process polling, inspect completed GUI
evidence, preserve any failure before classification, and do not restart a
quiet live run. Next gates: finish full local, full Windows, fresh Windows
freestyle on this candidate, then exact profile-preserving personal
installation/rollback/command handoff. Linux→SSH remains user-disabled.
The master goal is not complete; no personal installation was replaced.

2026-09-08 17:21UTC checkpoint: Stable50fa native neighbor control PASSED in
both enabled GUIs. Local r2 finished17:14:09 (controller1883472 and child
1885705 gone), Windows r1 finished17:20:41 (controller1888135 and child
1890475 gone). Both retained exactly panel a,b and the original panes/shells/
cwd with one client each after Reload and normal close/reopen. Final screenshots,
including the real Windows desktop capture, were inspected; evidence copied.
No new product anomaly observed. Repair1645 remains qualified, no additional
harness failures since17:03:33. Actual Windows build task is Ready/result0
and a process audit finds no remaining build process; receipt copied.

Windows focused11-case run is now LIVE:
~/stable-verified-backports-focused-windows-20260908-r1,
controller1893887/start35163254, smokechild1893964/start35164110.
This is the sole GUI owner. It mirrors the11 already-passing local cases:
packaged server, hidden tmux client, panel→editor, panel/editor relaunch,
0s/4s/settled early close, causal missing-PTY fallback, buffer revival and
initial-workspace editor early close. Complete this run, then both full32-case
Stable matrices and fresh Windows freestyle on unchanged50fa+TS0.22.2;
exact personal installation/rollback/profile-preserving handoff remains last.
Do not hand off the historical989 installer or mark the full goal complete.

2026-09-08 17:10UTC checkpoint: repair1645 QUALIFIED. Windows smoke r3 PASS
17:09:59,135.4seconds, all4 Reload/native-close cycles,3reopens, GUI keyboard/
mouse/file opening and cleanup. Controller1879563 and child1879687 are gone;
final screenshot inspected, evidence copied. Both signing and bootstrap
preflight guards passed against the actual50fa client/server. The retained
failed timestamps are16:45:55,16:55:28,17:03:33; passing does not erase them.
Tooling40aab5d7f18 is canonical and pushed to the Arch mirror (not GitHub).
Local native neighbor operatorr2 is starting as the next product gate; then
Windows focused11cases+neighbor, both full32-case matrices and fresh Windows
freestyle/exact personal installation remain. All previous local focused r2
final editor/missing-PTY/early-close frames have now been inspected with no
anomaly observed. Candidate50fa and VSIX0.22.2 are unchanged.

2026-09-08 17:08UTC checkpoint: repair1645 remains OPEN after two failed
Windows qualification attempts. R1 failed16:55:28 because Remote-SSH expected
bin/code-server but the copied OSS server only had code-server-oss; private
commit download returned404. R2 failed17:03:33 after Reload: the server also
lackedvsda, so handshake validation rejected it. Quick Open was the first
failed visible assertion, not a demonstrated keyboard failure. Both attempts
and original timestamps are retained; all their controller/child processes
are gone. Only exact failed-test server PIDs1876453/1876443 were stopped before
adding the working612 Stable compatibility module, without changing any
server production bundle or product metadata. New launcher-contract and real
packaged-Node signing guards pass88 runtime tests. Quick Open failure evidence
capture is strengthened. Details: harness-repair-cycle-20260908-1645.md.

Fresh Windows smoke r3 is live: controller1879563/start35084226,
child1879687/start35085122, root
~/stable-verified-backports-windows-setup-smoke-20260908-r3. First initial
connection reached ready; qualify all4 Reload/normal-close cycles and cleanup
before resuming the product matrix. This remains the sole GUI owner. No build
is running. Disk3.2GiB free, memory6.6GB/noOOM events. Windows build/source/
configuration receipts and both failed smoke evidence sets are now copied to
workspace. Source candidate remains50fa and Terminal Sessions0.22.2.
Local focused r2 relaunch, zero-delay and buffer-revival final screenshots
were inspected17:03: named editors, three panel terminals and complete prompts
are visible, with no anomaly observed. Local/Windows neighbor controls,
Windows11 focused cases, both full32-case Stable matrices and fresh Windows
freestyle plus exact personal handoff remain required. Linux→SSH is skipped.

2026-09-08 16:52UTC checkpoint: Stable50fa local focused r1 PASS16:36:10,
4cases+smoke,487.6s; r2 PASS16:43:04,7cases+smoke,366.7s. Both controllers and
children gone; full evidence copied. R1 includes hidden-client3cycles, restored
panel→editor, explicit panel relaunch and saved-workspace immediate close.
R2 includes packaged-server, editor relaunch,0s/4s/settled early close, causal
missing-PTY editor fallback and ordinary buffer revival. Final r1 screenshots
were inspected: names/placement/prompt correct; first+no-input5s frames are
identicalSHA256df7cc4ac955abe926647ccba729cc4d966b2ff0cbf7dcda4e65b3d3ef14dbf77.
These are focused passes, not either full32-case matrix or freestyle acceptance.

Windows50fa build PASS16:44:03.997UTC, taskVSCodeRestoration-Build-50faeb-20260908-r1
Ready/result0, correct build-ready sourceCommit. Core/package stages completed;
deprecation warnings were nonfatal. The next oversized inline configuration
request was rejected locally before SSH at~16:45:55. This repeats the0506
transport-size mechanism, so repair1645 reopened immediately. No Windows
package had been mutated by that rejected request. Local neighbor operatorr1
was finished normally16:47:01 before its control actions; it is NOT a neighbor
pass. All earlier focused passes remain valid.

The configuration is now a staged reusable script with real Windows refusal/
backup/unchanged-payload/BOM tests PASS. Actual50fa configured16:50:26.183UTC;
original product retained, main/workbench/executable hashes in package-qualified.json
under%LOCALAPPDATA%/vscode-stable-verified-backports-current. Main ./out/main.js;
productSHA4952e29feb4c528d156b32bc7a7995beba5a37ef4744677e8fe18be93c36f006.
No build is active. Repair1645 is awaiting actual Windows GUI smoke+cleanup:
~/stable-verified-backports-windows-setup-smoke-20260908-r1, controller1872252/
start34984777, child1872345/start34985677, smoke live16:51:48. This is the sole
GUI owner. Do not start a local or other Windows matrix until it finishes.
No personal installation/profile changed; Linux→SSH remains skipped.

After smoke qualifies, run fresh neighbor GUI controls (local r2, Windows r1),
all required Windows focused cases (mirror the11 local cases), then full32-case
Stable matrices on both lanes and fresh Windows freestyle. No initial-paint
investigation is pending: that original screenshot allegation was withdrawn
after exact-hash verification. Exact personal installation/handoff remains last.
Windows full source/package evidence receipts still need copying into workspace.
Toolingbcb28b9c0a1 contains new configurer/tests; this checkpoint and qualification
notes must be synced/committed. All normal build/test sources remain50fa.

2026-09-08 16:34UTC checkpoint: Linux50fa desktop PASS16:20:20 and server
PASS16:26:22, with complete package-output/commit/payload receipts copied into
workspace evidence. New matching server installed under
~/.vscode-server-oss-stable-matrix/.vscode-server/bin/50faeb0d141850041688e5fc8f8f97bc05938517;
declaredCLIcode-server-oss resolved, entry-point hashes recorded. No personal
installation/profile replaced. Four clean completed local linked worktrees
became sparse, reclaiming1.1GiB; all Git history/source remains recoverable.

Windows build LIVE: taskVSCodeRestoration-Build-50faeb-20260908-r1, started
16:27:44UTC. Interactive builder1068 runs from the new verified root with
Qualitystable/Resume/RebuildCoreOnly. Resource stage completed16:30:22; desktop
core bundler29128 active,23377 localization strings emitted. Poll this exact
task/process; quiet output is not failure. No ArchSurface build is active.

Local focused GUI r1 LIVE: ~/stable-verified-backports-focused-local-20260908-r1,
controller1840997/start34846091, matrixchild1843885/start34853257. GUI smoke
passed16:29:14; native-hidden-tmux-client passed all3 reload/close cycles by
16:34:14. Current restored-panel-to-editor, followed by native panel relaunch
and initial-workspace early close. Run-specific frozen scripts/payloads unchanged.
After this run, additional focused server-probe/editor-relaunch/missing-PTY/
earlyclose-timing cases are required, as are native neighbor GUI controls and
both full32-case Stable matrices, Windows focused/full/freestyle/personal gates.

IMPORTANT correction16:25: the original alleged blank-panel screenshot was
reopened and its unchanged hash verified on both machines. It already shows
the complete panel prompt. The allegation is WITHDRAWN, not a new rendering
bug or an unresolved acceptance blocker. See corrected observation note.
The added5s no-input screenshot is supplementary future evidence, not a fix.
No additional actual harness failure since16:01; repair1601 remains qualified.

Independent paired/live-process/pending-editor branches now have documentation-only
heads c19a2826d7c/c9d44a0da59/3a8f12c426f; tested source commits remain3a4/3c540/ecc747.
Integration/package remains50fa; docs commits were not substituted for binaries.
These newest documentation branch heads still need pushing to Arch mirror.
Workspace/canonical tooling docs latestef7ee224b43 plus this pending checkpoint;
Arch flat corrected visual-observation docs synced, master checkpoint needs sync.

2026-09-08 16:20UTC checkpoint: integration50fa full source PASS16:05:57
(1250Electron/15pending+11storage), independently restored live-process3c540
PASS16:08:44 (1194/15+10), pending-editorecc747 PASS16:10:46 (1195/15+10).
All three also pass type/layer/transpile; all source controllers/children gone
and complete evidence copied. Repair1601 QUALIFIED by actual integration r2.
No additional harness failure occurred afterward. See stable-verified-backports-integration-20260908.md.

Linux desktop build is LIVE: ~/build-stable-verified-backports-linux-20260908-r1,
controller1827426/start34771507, child1827544/start34771857. At16:19:45 its
core/extension compilation completed and package-linux-x64 began. Exact source
~/src/vscode-stable-complete-current-server/src is50fa with materialized Stable
dependencies. Old desktop5c2 and historical server-output0246 are fully compared,
read-only recovery archives in that parent; unpacked old outputs were removed
after physical path/owner/no-user checks. Installed control servers and all
profiles/logs remain. Disk about6GiB after cleanup; memory4.7GB/noOOM.

Windows source50fa is staged and source-hash verified in the fresh root
%LOCALAPPDATA%/vscode-stable-verified-backports-current/src. The old inactive
Stable source cache was moved there from src-current-stable-integration; its
dependency inputs exactly match. No source deletions/build/extensions/lockfile
changes occur between5c2 and50fa. The old Windows packaged5c2 control/profile
remain in vscode-terminal-restoration-insiders-test. New build not started;
use the shared build-hidden-client-current-windows.ps1 with explicit Quality
stable, Resume/RebuildCoreOnly and SourceCommit50fa via start-windows-build-task.
Updated shared builderSHA5a7b6149 is in the Windows source manifest/receipt.
The new Windows app path is pinned in stable-verified-backports-current.json;
it is not built or configured for Remote-SSH yet.

Next: finish Linux package, matching server package/install, then Windows
package. Verify all identities. Focused local/Windows regressions and complete
32-case matrices, native neighbor GUI controls, initial panel-paint follow-up,
fresh Windows freestyle and exact personal handoff remain. The rapid-reopen
script now preserves a second no-input5s capture after its original first
frame; no race stimulus/assertion changed. Use it for a fresh Insiders paint
probe (f884 package unchanged) and final Stable coverage. Tooling66fec4fbe08
is pushed to Arch mirror, workspace/Arch script copies synced. Personal
installers/builds remain untouched. Linux→SSH skipped by user.

2026-09-08 16:04UTC checkpoint: clean Stable integration50faeb0d141850041688e5fc8f8f97bc05938517
is assembled from accepted612 plus independent live-process3c540, pending-editor
ecc747, corrected paired3a4, RPC8b689 and launch-metadata6f6d. The latter passed
all source gates15:44:11 (1198Electron/15pending+10storage). Missing live-process
and pending-editor source tests were restored on their independent Stable
branches and merged; existing remote launch-details and editor-title assertions
were restored too. Production paths match tested Insidersf884 apart from the
upstream Stable deltas. The Insiders generated Monaco declaration is unrelated
to terminal restoration. Old5c2 branches/packages/evidence remain available.

Reused Stable materialized source now matches50fa, but r1 preflight failed at
16:01:16 because this package source had no generated Electron declaration.
This repeats a previously repaired staging omission and immediately opens
repair1601. All83 boundary tests pass with explicit checksum-verified cached
declaration preparation. Live qualification is source-stable-verified-backports-20260908-r2,
started with --electron-typings-from; inspect its exact controller next.
No GUI or other heavy build is active. Do not count preflight as a product pass.
Stable packages/focused/full enabled GUI gates, initial panel-paint probe,
fresh Windows freestyle and exact personal installation remain required.
Additional independent live-process/pending-editor coverage needs its own
fresh source runs as well as this integrated source gate. Disk about5.2GiB;
preserve the10GiB memory ceiling and sequential builds/matrices.

2026-09-08 15:43UTC checkpoint: independent Stable paired-publication
correction3a4f4d2c825674b8d2e8702fa8479826daf619b8 PASSED source checks15:38:31:
1200Electron/15pending+10storage, type/layer/transpile. It restores the original
Insiders optional-layout API/call sites and missing real-backend tests. Separate
diagnosisfe39 passed15:34:34; both paired upstream research gates found no exact
solving PR. No new Insiders production fix was required: equivalent Insiders
control8996 passed on existing f884 behavior. Old Stable branches retained.

New independent Stable RPC backport8b689c1eb5079280f601ba483846dae8705b3a64
passed full source checks15:41:17. It directly bases on stock08d, cherry-picks
Insiders regression/fixce83/dae0, and reuses the now-inactive original Stable
source-control directory with guarded source identity. Metadata backport
6f6df950064cd3e343b0773b847ffe35d49d4bca also directly bases on08d, retains all
Insiders test commits and48c8 fix. Fresh source staging/checks are starting at
~/source-stable-launch-metadata-fix-20260908-r1; verify live PID/stage next.
Only that source job may be active, no GUI/build matrix. Packages unchanged.

Next rebuild clean Stable integration from accepted612 plus the independent
live-process97671, pending-editor81b1, corrected paired3a4, RPC8b689 and metadata
6f6df branches. Exclude the unaccepted ordinary-readiness experiments, not the
legitimate existing fixes. Add neighbor regression alongside original restored
attachment coverage. Full final source/GUI matrices, initial-panel-paint probe,
fresh Windows freestyle and exact personal handoff still pending. Disk4GiB
before fresh metadata staging; preserve10GiB memory cap and one-heavy-job rule.
No new actual harness failure since the15:17 fixture retry; repair1513 qualified.

2026-09-08 15:29UTC checkpoint: paired Stable backport source RED is now
qualified, test0a15df3e5ef on independently based a413. R3 completed15:27:54:
type/layer/transpile pass,1194 Electron passes/15pending/one intended assertion.
Cancelled shutdown retains old processes5/6/7 but publishes layout8/9/10.
The earlier two runs had fixture errors and remain invalid RED attempts.
Repair1513 qualified by this complete suite; its15:17:02 failed retry remains
counted within the same cycle. Controllers/children are gone. No GUI/build
active at this checkpoint. No production change or personal installer change.

Next: first paired upstream research, separate diagnosis, second research,
and Insiders paired control8996b69016b (test-only on accepted integrationf884).
The source control will temporarily reuse the inactive f884 source directory
to avoid another large archive with only5.2GiB disk free; only the canonical
test file changes, guarded source identities are checked, and packaged runtime
payloads remain f884. Restore the source test file afterward. All remaining
Stable composition/RPC/metadata/full matrices/freestyle/personal gates remain
required, as does the separate initial-panel-paint observation below.

2026-09-08 15:11 UTC checkpoint: neighbor regression fully diagnosed as a
downstream Stable composition defect. SourceRED467e0fa completed14:59:19,
1213PASS/15pending/one intended assertion failure. Separate diagnosisa1beeaa
passed15:03:10,1214PASS/15pending+11storage: removing only the deliberately
nonpersistent neighbor unblocks the same layout publication. Unmodified
Insiders203a260 source control passed15:05:47 (1198+10storage); unmodified
Stable771040 control passed15:08:15 (1188+10storage), both15pending and all
compile/layer/transpile gates. Both upstream research gates documented; no
credible solving PR. All four source runs terminal, evidence copied. No fix
has been implemented and no personal package changed.

Reopened cache repair1450 is QUALIFIED by actual sourceRED execution and
subsequent successful diagnosis/controls. R1/R2 headroom failures retained;
1GB source heap preserves the same1GB native allowance and10GB limit. No OOM
or max events; normal source work reclaimed inactive cache. New preflight
requires explicit donors for source-only dependency symlinks;80 unit tests pass
both machines. Repair1447 optional-argument/download changes also retained.
No new actual harness failure after14:53:44 qualification failure.

Starting the separate paired-snapshot audit source regression4d13e988 on the
existing independent Stable backport a413 (not combined5c2):
~/source-stable-paired-snapshot-red-20260908-r1. It requires cancelled shutdown
serialization to retain the prior matching client process/layout pair.
Verify this exact live handle/status next. No GUI owner or other heavy build.
After its regression/diagnosis/Insiders-control gates, correct the independent
backport faithfully and rebuild Stable integration without the unaccepted
ordinary-persistence guard experiments. Still required: local initial-panel
paint observation, independent RPC/metadata backports, complete final Stable
source/focused/full enabled matrices, fresh Windows freestyle, exact personal
handoff. Linux→SSH remains skipped by user. Goal remains active.

2026-09-08 14:50 UTC checkpoint: actual Stable5c2 native persistence-neighbor
GUI control is RED in both local and Windows→SSH; corresponding Insidersf884
controls passed both. Windows shows only bash after Reload, losing a/b while
original remote tmux clients still exist. Local original clients were gone;
both retain original tmux shells. Full captures inspected and retained. This
is a downstream Stable backport/integration regression, not another upstream
bug or a Terminal Sessions failure. Windows operator cleanup14:47:32; no GUI
owner remains. See stable-nonpersistent-neighbor-regression-20260908.md.

Isolated test branch test/stable-nonpersistent-neighbor-current now467e0fa
contains the new source assertion and existing test-only fixture compatibility;
production exactly5c2. Guarded source RED run is starting at
~/source-stable-nonpersistent-neighbor-red-20260908-r1, heap4096. Verify its
live controller/stage before relying on this note. First upstream research
found no exact candidate PR and is documented. No diagnosis/fix branch yet.

New harness repair1447 handled retained14:30,~14:46 download404,~14:46–14:47
optional-argument parser failure. Four parser tests and79 runtime tests pass
locally/Arch; actual Windows traces collect and actual Stable Electron types
match the pinned hash. Qualified14:49:41, resumed automatically. No input code
or product assertions weakened. Retain history; do not recount a handled
trigger merely because its old timestamps remain. Stable paired API audit,
local panel-paint observation, independent RPC/metadata backports, full Stable
gates, fresh Windows freestyle and exact personal handoff remain required.

2026-09-08 14:24 UTC checkpoint: label-observer repair1404 QUALIFIED in both
enabled GUI lanes. Insiders f884 native persistence-neighbor controls pass
Settings→old nonpersistent bash→tmux a/b→Reload→normal close/reopen, with
original shell identities and inspected full-prompt screenshots. Windows
finished14:19:55 and cleanup14:23:16; local completed14:14. No new product bug.
Retain13:56,14:04,14:12 failed invocation history. The yellow Git environment
warning is explained. The supplementary hidden-bash revival allocation never
started an OS process; live inventory contains only the original tmux shells.

Actual Stable5c2 local native operator is now starting at
`~/persistence-reload-control-stable-local-20260908-r1`, controller1780219.
It owns the sole GUI job; no build is live. Verify smoke/operator readiness,
then run its frozen persistence-neighbor-control.py. Stable Windows follows
sequentially. Additional source audit found the Stable paired-snapshot interface
plumbing was omitted and replaced with separate calls despite identical upstream
interfaces; see stable-paired-snapshot-backport-audit-20260908.md. That source
finding is not a newly reproduced GUI defect, but must be resolved before
Stable acceptance. The local early-close panel-paint observation, independent
RPC/metadata backports, full Stable gates, fresh Windows freestyle and exact
personal handoff also remain pending. Product/source packages unchanged.

2026-09-08 14:11 UTC checkpoint: reopened harness label-observer repair after
an ad-hoc native control repeated the known raw-row whitespace assumption at
approximately14:04, before Reload. See harness-repair-cycle-20260908-1404.md.
Original localr1 is preserved, controller/child gone14:04:43; no product RED.
The new control uses the shared label observer and recorded native operator
requests in both lanes. New focused units/DOM fixtures pass here and on Arch;
fresh localr2 smoke is starting, Windows qualification follows sequentially.
Retain the13:56 failed helper invocation too. This recurrence triggers repair
immediately regardless of the count, and is not a new product issue.

2026-09-08 13:59 UTC checkpoint: Windows warning control finished and cleanup
passed13:57:46; controller1736879 and child1740370 gone. Native mouse hover
plus inspected capture161c53f1b4f94d7db434b163a24bd5de identifies Git's request
to relaunch for its authentication environment. Original tmux client/pane/shell
identities remain intact. See terminal-environment-warning-observation-20260908.md.
No new product defect. One supplementary invocation failed around13:56 before
GUI input by treating a helper's string result as a process object; corrected
invocation qualified. Retain as one failure, below the frequency trigger.

Fresh native Insiders local Settings→Reload control is starting in
`~/persistence-reload-control-insiders-local-20260908-r1`; do not overlap GUI
runs. Both full32-case Insiders matrices remain PASS. Also retain the separate
unclassified local early-close panel-paint frame in
local-panel-initial-paint-observation-20260908.md; it needs first/later-frame
verification, not an assumed new rendering bug. Stable composition controls,
independent backports, Stable gates, fresh Windows freestyle and exact personal
handoff remain required. Personal installers and product code unchanged.

2026-09-08 13:39 UTC checkpoint: both expanded Insiders full matrices PASS.
Localr2 finished13:37:35,32/32 plus smoke,2783.5seconds; controller1637599
and child1640193 gone, cleanup passed. Complete artifacts/controller/status
copied to workspace; no recorded harness failure and no failure/timeout
markers found by command-log scan. Windowsr1 remains32/32PASS12:50:07.
No source/package changes or Stable backports have been made in this interval.

Started isolated Windows TS operator run
`~/terminal-warning-windows-20260908-r1` to identify the yellow terminal-tab
warning tooltip through the actual GUI. Controller1736879/start33830194,
smoke child1737005/start33831175; not yet ready for operator input. This is
the ONLY active GUI job; no build active. After smoke/operator readiness,
recreate the panel/editor hard-restart situation in that fresh profile,
inspect the tooltip using the existing native Windows hover adapter (CSS
coordinates, not scaled screenshot coordinates), retain evidence, and finish.
This is a controlled warning check, not final freestyle acceptance. Then run
the stronger native Settings→Reload persistence-neighbor controls on f884
and actual Stable5c2 in both enabled lanes before resolving Stable composition.
Independent Stable RPC/metadata backports, full source/GUI gates, final Windows
freestyle and exact personal handoff remain required. Never bypass the audit
or call an icon harmless/a new defect without evidence. Personal installers
unchanged. Last qualified harness repair1109; no new actual failure.

2026-09-08 13:11 UTC live checkpoint: local full32-case f884 matrix
`~/launch-metadata-full-local-20260908-r2` has passed14cases plus smoke.
Controller1637599/start33545015, matrix child1640193/start33552514 are live;
current native-hard-evolving has completed its first restart and fresh GUI
command/profile artifacts show the next creation steps advancing. No failed
case or harness failure reported. Native causal fallback screenshot inspected:
correct title/full prompt, actual failed attachment for oldID1/PID1661239,
one replacementclient1662143 on original pane%1730/shell1661241/start33624172.
Ordinary revival, overlap, restored moves, relaunches and drag race passed.
Workspace evidence refreshed. No other GUI/build job active. Windows full32
pass12:50:07 remains valid; pending readiness/Stable/warning/freestyle/personal
gates are unchanged. Never restart this run just because a phase is quiet.

2026-09-08 12:52 UTC checkpoint: full Windows f884 PASSED32/32 plus smoke,
final12:50:07 UTC,4768.2seconds. Controller1548694 and child1551158 both gone;
cleanup passed. No recorded failure, and retained command-log audit found no
hidden harness failure/timeout markers. All case evidence, preflight identities
and controller/status logs are copied to workspace. Final mixed/editor timing,
profile panel close/reopen, missing-PTY and ordinary-revival images inspected.

Started the sequential expanded local full matrix
`~/launch-metadata-full-local-20260908-r2`: controller1637599/start33545015,
currently smoke child1637680/start33545193. Same f884 candidate and matching
server probe, no source/package changes. This is the ONLY active GUI job;
no build active. Continue monitoring this exact controller, then stronger
Settings→Reload readiness controls on Insiders/actual Stable in both enabled
lanes, independent Stable RPC/metadata backports and source/focused/full gates,
fresh final Windows freestyle, exact personal handoff. The yellow terminal
warning-tooltip follow-up below remains open; do not call it harmless or a
new defect without inspection. Disk9.5GiB; recovery archives retained. Last
repair1109 remains qualified, no new actual harness failure since. Rule copies
unchanged and previously verified identical. Personal installers unchanged.

2026-09-08 12:21 UTC checkpoint: full Windows f884 run remains live under
the same controller1548694/child1551158.20/32 cases passed, including native
hard/graceful evolving layouts, all3 mixed-layout repeats and Terminal Sessions
hard evolving3rounds. Current case terminal-sessions-graceful-evolving.
No failed attempt in this full run; no other GUI/build active. Workspace
evidence refreshed. About9.9GiB free after the two verified recovery archives.

Visual follow-up remains required: the TS hard round1 screenshot
`matrix/terminal-sessions-hard-evolving-state/artifacts/round-1-after-restart-settled-topology.png`
shows correct names/placement and full prompts, but yellow warning triangles
on two editor terminals. This was also noted in historical September6 evidence;
no tooltip explanation was found in the current notes. Do not infer a product
defect or harmlessness from the icon. Inspect its native GUI hover after the
matrix, without interrupting the scripted input sequence. This is separate
from the previously explained extension-view registration badge. The remote
matrix's printed structural IDs are derived from UI counts; tmux client
oracles provide the process-identity checks, not those synthetic labels.
All local/readiness/Stable/freestyle/exact-handoff gates remain pending.

2026-09-08 12:06 UTC checkpoint: the same full Windows f884 run is live,
controller1548694/start33061764 and matrix child1551158/start33080500.
14/32 cases passed; current native-hard-evolving has preserved its mixed
panel/editor layout through its second restart. No run failure reported.
The causal missing-PTY fallback, ordinary buffer revival, overlap arbitration,
post-revival move and drag-location race passed. Retained fallback OS/CDP and
ordinary revival screenshots were inspected: expected title and full prompt.
No other GUI or build active. Two inactive historical Linux control packages
were losslessly archived and their exact unpacked copies removed after full
tar comparison and process checks, recovering about2.3GiB; see the recovery
note for hashes/paths. Source, profiles, logs and current controls unchanged.
All remaining local/readiness/Stable/freestyle/personal-handoff gates below
remain open. Workflow rule copies are still byte-identical in workspace,
canonical tooling and ArchSurface. No additional actual harness failure.

2026-09-08 11:50 UTC live checkpoint: same full Windowsf884 controller1548694
and matrix child1551158 are active;7/32 cases passed, no reported failures.
Passed packaged server, hidden-client3cycles, native title reattachment,
restored panel→editor round trip, panel and editor relaunch, and immediate
reopen-close0. Current case native-reopen-close-4. The panel/editor round-trip
final screenshots were inspected and show one terminal`a` in the expected
location with a prompt. Evidence incrementally copied to workspace; never
modify frozen run files. No other GUI/build active. Continue this run, then
expanded local full matrix and the remaining readiness/Stable/freestyle/
personal-handoff gates. Last source-fixture repair1109 remains qualified;
there has been no new actual run failure.

2026-09-08 11:40 UTC live checkpoint: full Windows32-case f884 run
`~/launch-metadata-full-windows-20260908-r1` is active. Controller1548694
(start33061764), matrix child1551158 (start33080500). Smoke passed11:33:45,
packaged-server creation passed, and native hidden-client case passed all3
reload/normal-close cycles. It has advanced to native-title-process-reattach.
No run failure reported; no other GUI or build job active. Monitor this exact
controller rather than starting another lane. Available disk~7.7GiB. Staged
and canonical toolinga8795d92596 (latest change documentation only), independent
testbranch92c9e2592c8. Both focused2-case qualifications and original-frame
interpretation correction remain as documented below.

2026-09-08 11:30 UTC checkpoint: strengthened focused native GUI qualification
PASSED in both enabled environments. Windowsr1 finished11:28:52,2/2 plus smoke,
controller1543314/child1545664 gone. Both ordinary-revival before/after frames
and fallback OS/CDP frames inspected; original shell and causal warning verified.
Local2/2 finished11:19:45. The causal coverage gap is addressed; full32-case
acceptance remains separate. No new actual failure since repair1109 qualified;
the retrospective r2 interpretation error is corrected from original hashes.

Started full Windows f884 matrix`~/launch-metadata-full-windows-20260908-r1`
with the shared runner and matching server. This is the only active GUI job;
no build is active. Next: monitor to completion, then full32-case local rerun,
stronger native Settings→Reload readiness controls on Insiders and actual
Stable (both enabled lanes), independent Stable RPC/metadata backports once
Insiders gates pass, full Stable source/GUI gates, fresh Windows freestyle,
and exact personal handoff. Do not change personal installers or count
Linux→SSH as passed (it remains user-disabled).

2026-09-08 11:28 UTC checkpoint: Windows focused causal regression has passed
the strengthened missing-PTY case; ordinary buffer-revival control is still
running. Controller1543314/start33021159, child1545664/start33034165,
run`~/missing-pty-causal-windows-20260908-r1`. Actual warning13:27:17.716 ties
failed attachment tooldID365/PID1546026. Exactlyone replacement1547070 on
unchanged pane%1671/shell1546028/start33036259/cwd. Before and reopened OS images
plus reopened CDP image inspected: complete prompt and one correctly named
editor, no panel duplicate. Local focused2/2 already passed11:19:45 and its
fallback images/evidence inspected too. No new failure since repair1109;
the retrospective r2 interpretation correction is documented separately.

Next after Windows focused completion/image inspection: start full32-case
f884 Windows matrix, then full32-case local rerun, sequentially. The stronger
readiness-composition controls are still required before Stable backport
acceptance. No source build or other GUI run is active. Toolingeeebb2a5864,
testbranch92c9e2592c8, staged case scripts unchanged since Windows started.
The workflow rule requested by the user remains identical in all3 copies,
SHA57104bd9acb3daadc1ed97a1cfddc3cfc959c37d51c2f100e87f4c4f11be860f.

2026-09-08 11:21 UTC correction/checkpoint: the original r2 screenshots were
misread. Re-opening retained50b858... and5bbaada... shows the complete prompt;
their SHA256b71102... matches Arch originals. Post-click/post-Enter frames are
identicalff549c... and also show the complete prompt. No initial-output product
defect is established. See the correction at the top of the observation note;
it supersedes historical unresolved/blank descriptions below. Original error
time10:13:26 is retained as one evidence-interpretation failure, reclassified
now; its original rolling-window trigger is acknowledged retrospectively.
Primary images/hashes verified and documentation correction underway; do not
modify rendering to fix an interpretation error.

Fresh local causal GUI run`~/missing-pty-causal-local-20260908-r1` PASSED
11:19:45: smoke plus both missing-PTY and separate ordinary-revival cases.
Controller1538090/start32983701 and child1540158 are gone. Inspect its captures
and stage the sequential Windows focused run. Tooling155d668a9fa, test-only
branch8393de070f2; current productf884 unchanged. All6new evidence/scenario tests
and78runtime tests pass locally and on Arch (known two SQLite ResourceWarnings).
Full Windows, stronger readiness composition, Stable backports/matrices,
freestyle and exact personal handoff remain pending. No current build/GUI job.

2026-09-08 11:16 UTC checkpoint: source-fixture repair1109 qualified locally
and on ArchSurface (3 real temporary-Git tests). Test branch
`test/missing-pty-editor-gui-current` corrected to f2a1a609956 directly on1512;
source subtree exactly unchanged. Invalid empty-index commit retained only
on evidence branch. See repair1109 note; retained failure times are~10:50,
11:08:57,11:09:53, not reset by qualification. No GUI/build currently running.

Windows missing-PTYr4 unmarked repeat passed actual fallback and initial
display, OS and CDP captures agree; r3 marked control also passed. r2 remains
an unexplained intermittent blank observation, not a newly classified defect.
r4 finished11:05:14, all owned processes gone11:05:22; evidence copied.
The stronger automated GUI case is implemented, with5 evidence checks and
1 scenario test including7 success/failure-injection subcases passing locally.
It separates ordinary buffer revival from failed-attachment fallback and
requires native Workspace Settings, old-client disappearance, durable launch
identity before reopening, exact warning, same original shell/pane/cwd and
one correctly named editor. Source/candidate fixes are unchanged. Stage and
qualify fresh focused local and Windows runs next; keep open anomaly/Stable
composition/full Windows/backport/freestyle/personal-handoff gates explicit.

2026-09-08 10:52 UTC checkpoint: Windows native operatorr3 is running,
controller1516534/start32694947, operator1518904/start32708223, port19527.
The OS-level no-focus capture qualified on the actual empty workbench10:32:54
and healthy terminal content10:51:05; both compared visually with CDP captures.
The terminal contains visible `OS-CAPTURE-MARKER`, exact native tmux session
`native-handoff-19527-038023d0728bf66d824ce9fc-1`. It is being renamed
`fallback-a` and moved into an editor before the native Settings/close/reopen
probe. Capture OS pixels before any post-reopen focus/input. No other GUI or
build is running. The r2 initial-display anomaly remains unclassified.

One additional harness-side diagnostic invocation failed around10:50UTC:
an ad-hoc read-only command used nonexistent `cdp-driver.mjs`, exit127 before
any GUI action. The inspected scenario actually configures `cdp_driver.py`;
using that existing driver returned the focused xterm textarea successfully.
This is an invocation/path mistake, not the earlier Settings geometry/quoting
mechanism or a product failure. It is the only new actual harness failure
after repair0948 qualified10:05:32; retained historical failures are not reset.
No third-in30min trigger or established repaired-mechanism recurrence.

2026-09-08 10:28 UTC checkpoint: Windows missing-PTYr2 reached the real
fallback path. Old client1508721/start32565139 gone after normal GUI close,
saved editorID192/name`fallback-a`/original tmux command retained, warning
explicitly tied to that old ID, replacement client1511752 on unchanged
pane%1666/shell1508723. However, initial editor content was blank until further
GUI input. Name/location/session recovery is demonstrated, but this is NOT
an unqualified pass. See `missing-pty-initial-output-observation-20260908.md`.
No additional logical product defect or harness failure is classified yet;
distinguish real rendering/output from CDP screenshot/canvas readback first.

Operatorr2 finished10:21:38; controller1504165 and operator1506540 are gone.
Evidence copied including before/closed/after snapshots and blank/later frames;
full profiles remain on Arch/Windows. No GUI/build job is currently running.
New diagnostic-only `capture-os` operator action is implemented but NOT yet
qualified on Windows: it uses existing interactive pythonw worker, captures
physical screen pixels without focus/resize/redraw, checks PID/creation/app
against the existing scoped process token, and refuses another foreground
window.4 PNG/scope tests,11 native-input tests and8 operator tests PASS locally.
Stage and qualify on a fresh Windows operator before relying on these pixels.
Do not modify old frozen runs. Repair0948 remains qualified10:05:32; there has
been no new actual harness failure since qualification. Product acceptance and
Stable backport/handoff remain on hold for the open coverage/anomaly controls.

2026-09-08 10:06 UTC checkpoint: repair0948 QUALIFIED10:05:32. Local and
Windows real GUI smoke/off-on Workspace Settings probes passed; screenshots
inspected, workspace JSON confirmed, no qualification failures. See the0948
note for receipts. Retained actual history is09:25:01,09:47:55,09:48:25,
09:50:53, not reset by qualification. Current Windows native operatorr2 is
live and owns the shared lock: controller1504165/start32529228,
operator1506540/start32543079, port19527. Settings has been closed with native
Escape; captureecbc76dbf08a429d90b6e43f9b98e628 confirms an empty workspace.
The next action is explicit Matrix native tmux1 creation for the missing-PTY
probe, not a final freestyle round. Use the validated `workspace-setting`
operator request for settings, browser/client coordinates for clicks and
Windows `enter` for prompts. No builds or other GUI lanes are running.
Full localf88431/31 is preserved, but stronger missing-PTY coverage, full
Windows, readiness composition controls, Stable backports/matrices and outer
freestyle/exact personal handoff gates remain open. Available disk~7.9GiB;
personal installations unchanged. Local Settings operator finished10:01:36.

2026-09-08 09:57 UTC checkpoint: paused product work for harness repair0948.
Retained diagnostic failure09:25:01 plus wrapper quoting09:47:55 and wrong
Settings click09:48:25 reached the third-in30min trigger. It was assessed late;
a further inline-JS observation failed09:50:53 before the actual pause. See
`harness-repair-cycle-20260908-0948.md`; keep all timestamps, not just the latest.
Windows operatorr1 finished09:51:35; controller1485541/child1488039 are gone.
No Windows missing-PTY close/reopen occurred and no product failure established.

Canonical tooling regression checkpointef6d1c5607a preserves new Settings
helper expectations. Shared read-only DOM observer and single-dispatch native
Settings helper now pass5 Python scenarios (including failure subcases) and4
JavaScript observer controls locally. Operator uses a validated
`workspace-setting setting.id=false` request, not nested ad-hoc source strings.
Pending: full harness units, Arch qualification and fresh local/Windows smoke
plus real Settings probes before automatic product-workflow resumption. Original
Windows profile/evidence is preserved. Personal installs unchanged.

2026-09-08 09:35 UTC live checkpoint: fresh Windows smoke PASSED09:32:24,
qualifying the reopened collector repair. Native operator is ready:
`~/missing-pty-setting-windows-20260908-r1`, controller1485541/start32339284,
operator1488039/start32352424, port19527. Selected Matrix native tmux1 through
the native profile picker; inspected screenshot941e030f32894afd89a33fa3657ddf38.
Pressed Windows shortcut `enter` (not local-X11 `Return`), receipt4250de1faadc4632978b6e9cfd653666.
Capture d519e7ac557a4eb8afb97287174a2cb1 at09:35:21 was visually inspected:
one panel terminal `tmux - workspace`, SSH:archsurface-test. No request remains
pending. Next rename it `fallback-a`, inspect, move into editor, inspect,
disable persistence using native Workspace Settings, and normal close/reopen
with actual client disappearance/saved-ID/failed-attachment evidence. Use
Windows `enter` for prompts. Do not repeat terminal creation.
All other jobs are terminal, and this run owns the shared GUI lock. Continue
the Windows counterpart of the successful local probe, then strengthen the
regression and finish remaining gates. Repair history is retained.

2026-09-08 09:30 UTC checkpoint: native local missing-PTY GUI reduction
SUCCEEDED. `~/missing-pty-setting-local-20260908-r1` completed09:25:03,
controller1475854/start32247837 and operator1478211 gone. Ordinary bash was
default; explicit tmux1→rename`fallback-a`→editor→disable persistence through
Workspace Settings→normal close/reopen retained one editor and original tmux
shell. Closed-state evidence proves old client1479144 gone and serialized ID1
still present; reopened terminal.log explicitly records failed attachment to
ID1, replacement client1483001 on unchanged pane%1664/shell1479146. No buffer
revival/storage mutation/Terminal Sessions. Screenshots inspected, evidence
copied. See `missing-pty-gui-coverage-audit-20260908.md` for exact receipts.

At09:25:01 the newly qualified collector omitted that actual `[warning]`
record. Immediately reopened its repair cycle under the recurrence rule;
see `harness-repair-cycle-20260908-0925.md`. Original fake fixture used `[warn]`;
Windows qualification had checked file keys, not actual record retention.
Real-prefix fixture RED preserved, filter corrected,78 units PASS local/Arch,
actual local warning and the same record on Windows retained exactly at
09:27:59. Latest collector SHA2f8ee19a771ec7a3412a718da0d989e0f43d96aa1a7e6de2b3a14f9992c4550f.
This is one actual diagnostic failure, not a product failure; intentional
fixture REDs do not increment the retained frequency history.

Fresh Windows native operator now starting for smoke qualification and the
same real-GUI reduction:
`~/missing-pty-setting-windows-20260908-r1`, controller1485541. Check its actual
smoke/operator state before input. No other GUI/test/build job is live.
Full local31/31 remains preserved but missing-PTY regression strengthening,
Windows full matrix, stronger readiness controls (include Reload Window),
Stable backports/full matrices, fresh Windows freestyle and exact personal
handoff remain pending. Do not start another GUI lane while this operator owns
the lock. No personal installation changed.

2026-09-08 09:15 UTC checkpoint: f884 full local matrix completed09:13:45,
31/31 cases PASS,1890.9 seconds. Controller1401410/start32051275 and its child
are gone. Evidence copied to `evidence/launch-metadata-full-local-20260908-r1`,
with full profiles/extensions retained on Arch. The runner's mechanical
acceptance flag is true; overall release acceptance remains OPEN because the
missing-PTY case still lacks causal coverage (ordinary revival seen in its
logs), Windows full testing, composition controls, Stable and outer gates.

Native local operator probe now starting:
`~/missing-pty-setting-local-20260908-r1`, controller1475854. Check its live
identity and smoke/operator state before sending input. Use the source-guided
GUI sequence in `missing-pty-gui-coverage-audit-20260908.md`: create explicit
tmux with persistence enabled, rename/move editor, disable persistence via
Workspace Settings, normal close/reopen, and require actual failed-attachment
evidence plus original session/title retention. It is not final freestyle.
No other GUI session is active. Windows full is still pending.

Future-run collector now includes bounded terminal/PTY diagnostics;77 units
PASS locally/Arch and actual Windows read-only profile collection PASS. See
`harness-terminal-log-coverage-20260908.md`. Frozen full-run files unchanged.
One inactive failed package backup was archived, compared byte-for-byte and
its unpacked copy removed, freeing about2GiB. Recovery instructions/checksum:
`package-archive-recovery-20260908.md`; latest available space8.4GiB. No current
control, source, logs or personal profile removed. No confirmed new harness
failure since08:01:35 repair qualification; deliberate collector RED is a unit
fixture, not a failed GUI attempt. Stable remains untouched.

2026-09-08 08:43 UTC checkpoint: the Windows focused GUI run
`~/launch-metadata-focused-windows-20260908-r1` PASSED at08:40:24. Mandatory
smoke and all three native cases passed: restored panel→editor roundtrip,
restored panel Relaunch, and restored editor Relaunch. Controller1390257 and
its child are gone. This matches the local focused pass, not full acceptance.

The f884 Windows package completed08:20:57 and its isolated test identity was
verified08:22:20. The Insiders local persistence-setting control also PASSED
at08:31:53: old intentionally non-persistent bash disappeared, while `a`/`b`
returned with unchanged tmux shells and exactly one client each. See the
composition-audit note; Windows and actual Stable controls remain open.

Full31-case Insiders local matrix is now running:
`~/launch-metadata-full-local-20260908-r1`, controller1401410/start32051275;
smoke child1401470/start32051389 verified live at this checkpoint. No other
GUI matrix/operator is running. Check this run before scheduling the next lane.
The existing missing-PTY case's tolerated/no-op detach does not establish the
fallback path; its coverage audit remains a separate acceptance gate even if
this frozen matrix passes. No new harness failure since08:01:35 qualification.
Stable backports/full matrices, Windows comprehensive testing, remaining
controls, fresh Windows freestyle and exact personal handoff remain pending.
The rule copies match SHA57104bd9acb3: third failure in30min or immediate
reopening on recurrence of a previously claimed repaired mechanism.

Historical checkpoints below describe state at their own timestamps, not
currently live jobs or the latest candidate.

2026-09-08 08:19 UTC live-job checkpoint: Windows build task
`VSCodeRestoration-Build-f88496-20260908-r1` is still Running, not failed.
Bundling completed08:09:34; it is now packaging. Node14052, creation
1788854951098ms, remains live; I/O counters increased to3.038GB read/2.092GB
written at08:19:01. The useful progress log is
`Downloads/restoration-build-launch-metadata-20260908/build-task-r1.log`;
the nested transcript `build.log` can omit redirected normal stdout. The
archive HEAD-date fallback warning is explained in the fix note; the later
fs.Stats deprecation is not a failed task. No build-ready receipt yet.

While that runs, the pending Stable-guard audit has an active Insiders local
native GUI control: `~/persistence-setting-control-insiders-local-20260908-r1`,
controller1370476/start31855535, operator1372833/start31862912, port19527.
Smoke passed08:10:50. This is a controlled audit, not the final freestyle gate.
Using GUI Settings, switched to Workspace scope (a workspace override exists),
unchecked enablePersistentSessions; workspace JSON confirms false. Closed
Settings and created one ordinary default bash terminal through the native
command. GUI printf confirms PID1377740 and TMUX=unset; screenshot
operator-23c979c975254328a649aa76bd52337f-capture.png inspected. No tmux terminal
has yet been created for this control, and no restart/outcome is claimed.

Latest operator action is reopening Settings and selecting the same setting
in Workspace scope to enable it. Check the pending receipt/screenshot before
any new input. Next enable it through the checkbox, keep the old bash open,
create/rename two explicit native tmux profiles, normal GUI close/reopen and
inspect the restored names/process identities. Compare Stable later; do not
assume its extra guard is a confirmed bug. Operator owns the shared GUI lock;
finish it cleanly before starting Windows focused GUI cases. Windows build can
continue because it does not drive a GUI. All broader gates remain unchanged.

2026-09-08 08:01:35 UTC checkpoint: reopened file-cache repair QUALIFIED;
see `harness-repair-cycle-20260908-0741.md` for every retained failure, including
schema, Windows task-identity, stale-helper and evidence-copy setup failures.
76 unit cases and the real Windows task fixture pass. Windows source taskr2
passed08:01:35.3898835Z with canonical archive/six changed-file hashes and the
correct builder. A fresh Windows build task is being started:
`VSCodeRestoration-Build-f88496-20260908-r1` under
`%LOCALAPPDATA%/vscode-launch-metadata-current`. Verify task/CIM/log evidence
before retrying; no Windows package pass is claimed yet.

Linux f884 desktop PASS07:50:04, matching server PASS07:54:35; receipts copied
to workspace evidence. Server is installed under
`~/.vscode-server-oss-launch-metadata-current` with TS0.22.2. Local focused
run `~/launch-metadata-focused-local-20260908-r1` completed07:59:44:
smoke and all3 native panel-roundtrip/panel-relaunch/editor-relaunch cases PASS.
Controller1360451/start31773380 and child are gone. Final panel/editor images
inspected, exact original tmux session retained, panel client PID replaced by
Relaunch. Full profiles retained on Arch; other evidence copied locally.
No local GUI or Arch build is live at this checkpoint. Both full31-case
Insiders matrices, Windows focused tests, coverage/composition audits, Stable
backports/full matrices, fresh Windows freestyle and exact personal handoff
remain OPEN. Stable and personal installations untouched. Linux→SSH disabled.

2026-09-08 07:33:46 UTC source-gate checkpoint: the new Insiders integration
`f884968bbeeffc1c7bc850ff14c5b2d1a0393ce7` passed typecheck, layers,
transpilation, 1256 Electron tests (15 pending), and 11 desktop-storage tests.
`~/source-launch-metadata-integration-20260908-r1` is terminal PASS, with
controller1344635/start31628289 and its child gone; evidence is copied locally.
It combines the retained cd2813 stack and independent launch-metadata fix
`48c8f985e1132fd2ab7a42e97052a6ed185a8f05`, not diagnosis logging.
The independent fix already passed 1208 Electron tests/15 pending and 10
storage tests at07:27:06. Upstream source r5 established all four RED assertions
at07:22:13; both research gates found no credible solving PR. See
`restored-terminal-relaunch-diagnosis-20260908.md` and
`restored-terminal-launch-metadata-fix-20260908.md` for the full causal evidence.

The07:11 harness repair qualified at07:19:17; its trigger and retained history
are in `harness-repair-cycle-20260908-0711.md`. No new harness failure is
established since qualification. The same-mechanism recurrence rule is now in
all three workflow copies. Missing read-only inspection paths are not failed
test attempts. The previous rule-only goal turn also verified the completed
integration run, changing the next action from waiting to packaging.

Now preparing isolated f884 Linux desktop/server and Windows packages. Manifest:
`harness-candidates/insiders-launch-metadata-current.json`. The inactive Arch
source-check tree is being given materialized, lockfile-identical dependencies;
the old cd2813 source/packages remain unchanged controls. Check live copy/build
identities before retrying. No new GUI package or GUI acceptance is claimed.
Next: matching package identities, focused panel/editor relaunch GUI tests in
both enabled lanes, full31-case Insiders matrices, remaining missing-PTY
coverage and Stable composition audits, independent Stable backports and full
matrices, fresh Windows freestyle, then exact personal handoff validation.
Stable/personal installations are untouched; Linux→SSH remains user-disabled.

Historical checkpoints below describe state at their own timestamps, not
currently live jobs or the latest candidate.

2026-09-08 07:01 UTC checkpoint: no build or GUI run is live. Source regression
r2 at e6740231c6c completed06:52:05: typecheck/layers/transpile PASS, 1197 Electron
tests PASS/15pending, exactly the new original-launch-property assertion RED.
It returns undefined instead of the original config on unchanged upstream
1512 production code. Evidence copied locally; this API test does not alone
establish the entire GUI cause. r1's06:46:27 compiler failure was an incomplete
new test fixture, corrected in e674; retained as one test-setup failure, not
product RED and not a new three-in30min trigger.

Windows panel-only operator reduction completed06:44:55; controller1319312
and operator1321832 gone. Create explicit native tmux profile→renamea→Reload
Window keeps the same client1323179; native Relaunch leaves labela but zero
original clients, focused GUI printfTMUX=unset. No editor/TS used. Screenshot
operator-4463965c92f543fd9a19a697865e335f-capture.png inspected and copied under
evidence/native-panel-relaunch-reduction-windows-20260908-r1. Both prior full
editor-sequence GUI REDs remain preserved. Shared GUI harness now retains
separate panel-only and editor-relaunch cases (31-case matrix); ten deliberate
relaunch fixturevariants and ten labelvariants pass, not product acceptance.

First post-upstream-RED issue/PR research is saved in the relaunch failure note.
No credible solving PR; nearby276420 already merged,312482 is a different
daemon terminal mode,123959/123188 concern early default-profile discovery.
Diagnosis branch diagnose/restored-terminal-relaunch-profile-current created
from cd2813 in canonical repo, worktree/home/dev/vscode-restored-terminal-
relaunch-diagnose. No production fix yet. Continue consumer-boundary diagnosis,
secondresearch, independentfix and remaining gates. Stable composition audit,
missing-PTY coverage audit, fullmatrices/freestyle/personalhandoff stay OPEN.

2026-09-08 06:30 UTC: Windows focused run has completed, NOT live. Existing
native-restored-panel-to-editor PASSED on cd2813, so the RPC correction now
has matching local+Windows focused GUI passes. New native relaunch regression
then produced the same product RED as local: originaltmuxclients0 while editor
`a` remains. Final screenshots inspected, evidence copied into workspace.
Windows controller1312690 and child1315092 are gone; no build is running.
The06:11 harness repair cycle qualified06:28:50 and is handled, history retained.
This does not resolve the separately uncovered missing-PTY coverage gap.

Next reduce relaunch to panel restore→Relaunch without editor moves if possible,
to isolate it from previous editor fixes; establish an actual upstream-based
regression, then formal firstresearch, separate diagnosis, secondresearch and
independent Insiders fix. No production change for this invariant exists yet.
Do not mistake test-only branch0a1bed8daeb for an upstream tested RED. A fresh
Windows operator reduction is being started; check its actual launch receipt
and `~/native-panel-relaunch-reduction-windows-20260908-r1` status before input.
All full matrices, Stable audit/backport, freestyle and personal handoff remain.

2026-09-08 06:26 UTC checkpoint: all three matching cd2813 packages are now
built, but no full new-candidate matrix is accepted. Windows r2 finished
06:04:34.654 UTC (task0); exact source/product/payload receipts are copied to
`evidence/build-revival-workspace-windows-20260908-r2-evidence`. Test metadata
and VSDA are prepared, unsupported versioned updater disabled; unbranded and
previous product files preserved. Do not rebuild these packages unnecessarily.

The05:26 harness repair qualified06:07:36, then a conservative new retained-
history trigger followed the06:11 exploratory fault precondition (see
`harness-repair-cycle-20260908-0611.md`). Local normal GUI close had already
detached tmux, so no missing-PTY fault was injected. The old missing-PTY GUI
case's tolerated no-op detach needs a coverage audit; do not silently treat
ordinary buffer revival as a verified fallback-path pass.

The manual native local GUI exposed the metadata loss without that assumption:
after panel restore→editor move→second close/reopen, native Relaunch Active
Terminal retains label `a` but launches bash, original tmux clients0, focused
GUI printfTMUX=unset. Local operatorr1 evidence/screenshot preserved; operator
finished06:15:37, all scoped controller/child processes gone.

New isolated test branch `test/restored-terminal-relaunch-profile-current`
atb5f6e290a25, worktree `/home/dev/vscode-restored-terminal-relaunch-test`, direct
upstreambase1512d0c4bf1. Only test-only GUI reduction/docs so far; no independent
upstream RED or production fix yet. New harnesscase
`native-restored-terminal-relaunch` port19529 adds native Relaunch to the
existing round trip. Tooling5bb3ac5c399; five deliberate fixturevariants pass,
existing ten labelvariants pass. Full matrix now30cases. Local automated
`~/native-restored-relaunch-local-20260908-r1` produced intended productRED
06:22:14 (all initial roundtrip checks pass, then0/1 originaltmuxclients).
Source/GUI metadata diagnosis, both formal research gates and independent fix
remain. Initial research found PR276420/issue228359 related but different;
PRmerge is already in upstreambase. No historical-head run claimed.

Windows focused run is LIVE: `~/native-restored-relaunch-windows-20260908-r1`,
controller1312690/start31215449, child1315092/start31228672 at06:25:38.
Fresh Windows smoke PASSED; firstcase is native-restored-panel-to-editor to
qualify the RPC correction, followed by the new relaunch regression. Inspect
actual status/logs, don't start a concurrent GUI lane. Local focused RPC-case
alreadyPASS06:03:12 (`~/native-panel-roundtrip-fixed-local-20260908-r1`).
The latest repair cycle remains open through Windows scenario qualification;
product RED is not product acceptance. No build is running. Stable composition
audit/backport/fullmatrices/freestyle/exact personal handoff remain OPEN;
Stable and personal installations are untouched. Linux→SSH stays user-disabled.

2026-09-08 05:52 UTC: Windows build r2 is genuinely LIVE and has advanced
past dependency loading/generated resources into the desktop bundle. Task
`VSCodeRestoration-Build-cd2813-20260908-r2`, started05:49:27.083Z, PowerShell
PID21532; current Node child7440 created05:51:03.263Z, command
`build/next/index.ts bundle --nls --target desktop --out out-vscode`. CPU and
I/O counters show activity. The extension-point generation took90.6 seconds;
the quiet transcript was not a stopped build. Check fresh task/CIM/log receipts
before acting. No Arch controller is live. Disk has21 GB free; keep resource
checks before further packages. Current tooling/source tree is clean;
all branches remain in the canonical repository and are pushed only to Arch.
Latest logs/qualification evidence are now copied into workspace evidence/.

2026-09-08 05:48 UTC checkpoint: latest toolingf7acbed14b9;71 runtime tests and
real Windows copy-fixture pass. The05:26 repair cycle remains open for Windows
build qualification; see `harness-repair-cycle-20260908-0526.md` for ALL retained
failures, including legacy server-task selection, Windows bare-out exclusion,
and the later30s task-registry diagnostic timeout. No full product matrix is
live. Linux cd2813 desktop package PASS05:24:00 and matching server PASS05:42:23.
Server installed into new `.vscode-server-oss-revival-workspace-current` root,
TS0.22.2 installed/verified. Old08c61 packages/server remain untouched controls.

Windows source repair task r2 PASS05:43:45.635Z, archive/source hashes match;
old receipt/build transcript preserved. Windows build r1 failed05:33:00 before
compilation due omitted dependency out directories; no build-ready.json exists.
New tracked build task `VSCodeRestoration-Build-cd2813-20260908-r2` is being
started against the repaired source. Check its result/build.log under
`%LOCALAPPDATA%/vscode-revival-workspace-current`. Do not rerun the completed
source recovery or the timed-out task-registry diagnostic. No such probe Node
process remained05:48:13. No Arch build/GUI controller remains live. Next finish
Windows build/identity configuration, qualify/resume, then new local/Windows
focused regression and full matrices. Remaining metadata/fallback, Stable
composition/backport, freestyle and personal handoff are unchanged and open.

2026-09-08 05:24:02 UTC: the05:06 harness repair cycle QUALIFIED and is handled.
Linux cd2813 package r3 PASS05:24:00 with exact payload/commit receipts;
Windows GUI smoke on old08c61 PASS05:24:02. Both controllers/children gone.
Source preparation in Windows PASS05:18:25.534Z, task0, canonical hashes.
The source-only symlink cache remains valid for source checks; packages now
use copied roots and contained production paths. Toolingb0323c13cb8 contains
the guard/transport fixes and their67 passing units;7 lifecycle fixtures pass.
Automatically resumed at new matching server/Windows package preparation,
then focused/full GUI gates. No new GUI product acceptance yet; preserve
old08c61 controls, metadata/audit questions and all retained harness history.

2026-09-08 05:19 UTC: a NEW three-failure trigger at05:06:56 entered automatic
harness repair. See `harness-repair-cycle-20260908-0506.md`; do not treat the
earlier repair as covering this cycle. Two further qualification/setup failures
are retained there. Linux r2 failed packaging because symlinked root dependencies
produced376 external npm paths; its source compilation was successful, but no
package pass. Root dependencies are now physically copied (old link preserved),
and new package preflight confirms232 contained paths before compiling. The
fresh guarded Linux qualification r3 is LIVE: controller1277357/start30833045,
child1277438/start30833363, memory4.09 GB at05:19:45. No full matrix is live.

67 runtime tests and7 process lifecycle tests pass; Windows long compressed
command/Unicode/intentional-error propagation qualifies. The rejected stdin
prototype's exact leftover process17224 was stopped after identity checking.
Local GUI smoke passed05:15:41 on unchanged08c61. Windows file-based source
preparation task `VSCodeRestoration-Source-cd2813-20260908` is active; query
its result/source-ready.json before starting a build or Windows GUI smoke.
Its generic helper and input manifest are in workspace scripts/ and
harness-candidates/. The oversized inline registration never executed.
Remaining qualification: Windows GUI smoke, actual new Linux package, and
source preparation receipt. Then resume the product gates automatically;
do not call this cycle or cd2813 accepted yet. The Windows new package and
new remote server remain unbuilt, Stable unchanged, metadata/audit unresolved.

2026-09-08 04:57 UTC: preparing the new cd2813 integration packages under
separate paths. The old08c61 packages are untouched failing controls. New
manifest: `harness-candidates/insiders-revival-workspace-current.json`.
Linux r1 refused compilation at04:53:24 because staging filled filesystem
cache (8.56 GB cgroup usage). This is a retained harness preflight failure;
two failures in the rolling30m, below the new trigger. Scoped file-cache
release lowered usage to1.78 GB without deleting data/changing limits. Fresh
guarded package r2 is LIVE: controller1264588/start30688664, child1264666/
30688954, memory4.37 GB at04:57. Check identity rather than this old timestamp.
Windows source-copy task `VSCodeRestoration-Prepare-cd2813-20260908` started
04:57:09 into `%LOCALAPPDATA%/vscode-revival-workspace-current`, preserving
the baseline. Source archive SHA256
`6a09723aab3de392dc99f6065bed651b10a0dcffc0d08396be276eb6c6ddfae7`.
No Windows build or new GUI gate has passed yet. Source dependency reuse
verified261 manifests, excluding only Copilot's documented generated
buildType/isPreRelease/version fields; canonical old/new build/extensions
sources are unchanged. Remaining metadata/Stable/full/freestyle/handoff gates
are unchanged. See the updated release checklist and retained repair ledger.

2026-09-08 04:44:25 UTC: new integrationcd2813d0f10 completed its guarded source
gate: typecheck/layers/transpile,1245 Electron tests/15 pending, then the desktop
storage regression. Controller1259333 and its child are gone; no build or GUI
job is currently live. Evidence is in
`evidence/source-revival-workspace-integration-20260908-r1`. Next prepare the
isolated new integration packages with the guarded runner, preserving08c61 as
the known failing control, then execute focused/full enabled GUI gates. The
metadata/fallback invariant and Stable-only audit remain unresolved. The
automatic harness repair cycle is qualified/handled; retained history still
applies to each new failure. No overall product/freestyle/handoff pass claimed.

2026-09-08 04:40 UTC checkpoint (supersedes the historical entries below):

- The requested automatic harness outer loop is recorded in AGENT.md and the
  byte-identical canonical WORKFLOW.md. A real third-failure trigger at04:20:17
  entered repair; that cycle qualified both enabled GUI lanes and real source
  cancellation at04:36:51 and resumed automatically. History is retained in
  `harness-repair-cycle-20260908-0420.md`, including later qualification failures.
- Stale local Windows0.22.1 registration was backed up and removed through the
  real GUI. Fresh native screenshots have no warning badge. Remote0.22.2 and
  personal profiles were untouched. The old r3 operator is finished, not live.
- Automated native regression `native-restored-panel-to-editor` is added to
  the comprehensive matrix (now29 cases with the server probe). It uses ordinary
  bash as default, explicit native tmux creation, rename `a`, normal panel
  restart, move to editor, normal restart. Local r2 PASS04:31:42; Windows r3
  intended product RED04:36:50 (right name/location, zero original tmux clients).
  Both unchanged08c61. Earlier GUI attempt failures are harness errors, not REDs.
- Independent source regression branch7be7d1af0d3 contains the test-only GUI
  reduction and actual upstream RED2676994f6ac. Diagnosis54c7b72983c establishes
  the missing workspace RPC argument and records both upstream-research gates.
  No credible solving PR was found. Remaining stored launch metadata also
  contradicts the process buffer in the passing local control; not yet fixed.
- Independent Insiders fix branch `fix/remote-revived-id-workspace-current`,
  worktree `/home/dev/vscode-remote-revived-id-workspace-fix`: productiondae0b2f2f8f,
  latest4f8823c6bcd (docs). Full guarded source r3 PASS04:38:52: typecheck, layers,
  transpile,1198 Electron tests/15 pending and10 storage tests. Evidence copied
  to workspace. This supersedes its earlier interrupted source attempts.
- New separate integration branch
  `integration/terminal-restoration-fixes-revival-workspace-current`, worktree
  `/home/dev/vscode-revival-workspace-integration`, commitcd2813d0f10, based08c61
  plus only the regression and independent RPC correction. Not built or GUI
  accepted yet. Source-only manifest `revival-workspace-integration-source.json`
  is for the guarded source gate, not a matching packaged GUI manifest. That
  gate has now started as `~/source-revival-workspace-integration-20260908-r1`,
  source `~/src/vscode-revival-workspace-integration/src`; check its live PID
  status before starting another heavy build or local GUI session.
- Next validate/package the new Insiders integration, run focused and full
  enabled GUI gates, and resolve the metadata/fallback invariant before any
  Stable acceptance. The separate Stable readiness-guard composition audit,
  full Stable gates, fresh Windows freestyle and exact personal handoff remain.
  No personal installation or Stable source was updated here. Check live
  controller receipts before scheduling another build or GUI job.

2026-09-08 03:59 UTC commit checkpoint: canonical tooling2bbcace2c48,
isolated regression branch9ec9eb9dfb3 (actual tested sourceRED267699 unchanged;
later commits docs only), diagnosis3157fb825ef. All committed/pushed to Arch
mirror. Workspace evidence for r3 now includes latest operator receipts and
the invalid-extension detail capture d0334f6302214a11949b1f5ab442f7c1. R3 GUI
remains open at that detail, awaiting manual continuation; no automatic full
matrix or build is live. Next resume the03:57 checkpoint, preserving the stale
local extension index before cleanup and keeping product diagnosis separate.

2026-09-08 03:57 UTC: Native reduction/evidence are complete for this run;
next work is cleanup of a diagnosed stale test registration, then automated
native regression/remaining diagnosis/secondresearch/independent Insiders fix.
R3 operator still LIVE on Extensions detail (controller1211075/start30229435,
operator1213889/start30242780, port19527). No automated matrix/build running.
Latest capture receipt d0334f6302214a11949b1f5ab442f7c1 records warning detail.
The yellow badge is EXPLAINED: invalid LOCAL registry reference to nonexistent
codex-local.terminal-sessions-native-first-0.22.1/package.json under the shared
isolated Windows profile/extensions. See
`windows-stale-extension-registration-20260908.md`. Both TS IDs are explicitly
disabled by native launch flags; current remote0.22.2 is a separate install.
Preserve the local index/read exact target before scoped recoverable cleanup;
do NOT delete/change current remote0.22.2 or personal test installations.

Five retained harness-failure times:02:47:18 End,02:57 build deps,03:12:29 palette
timeout (trigger handled/qualifiedbothlanes),03:27 bad new glob probe (fixed,
real probe pass03:30),03:47:31 supplemental unfocused typing (explicitfocus
check passed03:50). No new trigger since repair qualification; stale registration
is the explained pre-existing badge/environment cleanup, not another failed
GUI dispatch. Keep historical timestamps across next goal continuation.

2026-09-08 03:52 UTC: Native GUI RED established in r3, with ONE explicit
tmux-profile terminal and Terminal Sessions disabled. Rename `a`, normal close,
reopen panel successfully (client1216425), move restored panel to editor, normal
close/reopen. Editor `a` remains but original tmux session has zero clients.
Pre-reopen DB workspace8c97421751e8617ceb5d81cdf68c5ad2 has PTY970/tmux in
terminal.integrated.bufferState but PTY970/bash in editor memento. Server trace
05:46:42.292 says getRevivedPtyNewId(970, ). Focused real GUI printf at03:50:06
prints NATIVE_CHECK TMUX=unset. Screenshots and DB/server logs copied workspace
`evidence/native-panel-roundtrip-windows-20260908-r3/`; see updated failure/
diagnosis notes. No fix yet. Need add the native sequence to isolated regression
and complete diagnosis/second upstream search, then independent Insiders fix.
Do not assume fixing RPC alone resolves actual-missing-PTY fallback metadata.

Supplementary diagnostic typing at03:47:31 missed the unfocused terminal
(active BODY), a NEW retained harness input failure. Clicking terminal and
verifying xterm textarea focus qualified the repeated optional check; no new
trigger (only03:27 probe and03:47 focus miss within current30m). Prior product
evidence predates this miss and remains valid. Future manual type must verify
input focus explicitly; HARNESS.md records this.

R3 operator still live, same controller1211075/child1213889; latest action is
Ctrl+Shift+X to inspect the yellow extension warning badge. Read its returned
GUI state before further input. Preserve profile before finish/cleanup. This
native-mode badge was absent from the TS qualification screenshot; explanation
still pending, and no full matrix/freestyle/handoff is accepted.

2026-09-08 03:42 UTC: Native operator r3 LIVE, controller1211075/ticks30229435,
operator1213889/ticks30242780, port19527. Its smoke passed. The exact formerly
failed `Terminal: Create New Terminal (With Profile)` request now succeeded
at03:41:38 (receipt a23b4ba9dd104e9791a7156be35f8a8c); the GUI displays native
profiles. Current next action is selecting `Matrix native tmux 1` using OS
mouse input after reading its coordinates. No terminal has been created yet.
Default is verified `Matrix ordinary bash`; tmux namespace
`native-handoff-19527-3aaa6d48b57ffbb12433e60f`, profiles suffix-1,-2,-3.
Do not send another profile-opening command; inspect current picker first.

Separate diagnosis branch is CREATED and pushed canonical→Arch mirror:
`diagnose/remote-revived-id-workspace-current`, commit94bd79c10bf, worktree
`/home/dev/vscode-remote-revived-id-workspace-diagnose`, based08c61 integration.
It includes regression+first-search docs and diagnosis-only trace of expected
workspace ID vs unchanged wire[id]. NOT built/run, no fix. Workspace note
`remote-revived-id-workspace-diagnosis-20260908.md` records established routing
and unresolved successful-attachment/fallback-metadata relationship. R3 uses
unchanged candidate08c61, not this instrumented branch. Next reproduce panel
reattach→editor→normal close/reopen; then diagnosis/secondresearch/independentfix.

2026-09-08 03:38 UTC: Harness repair QUALIFIED; automatic resumption now.
Local qualification ended03:28:16 and Windows ended03:37:44, each passing
four-cycle GUI smoke plus TS profile-panel restarts and native mixed SaveAs/
reload/close-reopen. Windows1202218/1204926 verified gone. Final TS screenshots
for both lanes inspected; exact-name/tmux assertions pass. Real dependency
probe also passes; all four prior harness failures stay retained. See repair
note. These are qualification/focused passes, NOT full product acceptance.

Start fresh native Windows operator
`~/native-panel-roundtrip-windows-20260908-r3` via shared runner with native
kind and current Insiders manifest, then perform the interrupted extension-free
reduction. First try one explicit tmux-profile panel terminal with bash default:
rename, normal GUI close/reopen, move restored panel into editor, normal GUI
close/reopen, inspect name/placement and exact tmux client/session identity.
If insufficient, replicate original three-terminal evolving sequence. Inspect
after every OS input; operator receipts are not product assertions. Current
product branch remains isolated sourceRED267699 (+docs0d23c); no diagnosis/fix
branch yet. Complete native reduction then diagnosis/research/fix sequence.
Stable guard-composition audit, full remaining matrices, fresh freestyle and
exact personal handoff remain outstanding. No personal install changed.

2026-09-08 03:32 UTC: Harness repair qualification LOCAL PASSED at03:28:16
(`~/harness-command-palette-local-20260908-r1`, helper e8ea440d9e3), smoke plus
TS profile-panel restarts and native mixed SaveAs/close-reopen. Final TS panel
screenshot copied/visually inspected (three visible rows; exact names/session
identities passed the assertions). Windows qualification now LIVE:
`~/harness-command-palette-windows-20260908-r1`, controller1202218/ticks30180152,
smoke1202298/ticks30181060. Latest tooling715578b7d84; no parallel GUI run.

The source-dependency guard's initial real probe failed around03:27 because
it assumed globSync, unlike pinned build/next/index.ts's CommonJS default glob.
This is a FOURTH retained harness failure, an unexpected qualification failure,
not product RED. Actual module-resolution unit proves RED/GREEN; corrected
guard passed on actual isolated source at03:30:22 with build lock
a5817b2a610f8ca1aa485a58d0cfa38ad8151f42498d407ef2f03d87fdbaeccb.
58 runtime tests pass both locally and ArchSurface. Repair remains active until
Windows GUI qualification passes; then automatically resume native operator
reduction (new r3 root, not stopped r2). Product267699 RED/PR search retained;
no diagnosis/fix branch yet. Stable composition audit and all release gates
remain outstanding. Personal install unchanged.

2026-09-08 03:22 UTC: Outermost harness REPAIR phase. Third failure at03:12:29
joins02:47:18 unsupported End and02:57 missing source-build deps. Native r2's
qualified profile command name did not match the unqualified visible title;
the old helper's20 lookup retries outlived the180-second operator request.
Scoped controller1161552 interruption/cleanup ended03:13:37; controller and
operator1164222 are gone. No terminal creation/reduction action occurred.
Evidence copied workspace; see `harness-command-palette-repair-20260908.md`.

Shared exact-row OS-click helper replaces native/TS duplicated helpers; alias
is explicit, lookup bounded, activation never retried. Four shell-helper tests,
nine DOM cases, seven operator,56 runtime and profile/syntax checks pass here.
Corrected old-helper exact-row test RED. Need commit/push/stage the repair,
then qualify live locally and Windows sequentially before automatic resumption.
Do not count the source267699 intended RED as a fourth harness failure.
No product fix/diagnosis branch or personal installation change yet.

2026-09-08 03:09 UTC: Source regression2676994f6ac is now CONFIRMED intended
RED on isolated upstream1512, run `~/source-remote-revived-id-workspace-red-20260908-r2`.
Transpile passed; the actual channel omits workspace ID from RPC arguments.
First upstream research found only historical PR151852 with the old matching
single-ID API, not a candidate for this mismatch. See the issue note.
No production change/diagnosis branch yet; native GUI reduction remains next.

Native Windows operator r2 is live (controller1161552/start29957851,
operator1164222/start29974260, port19527). Real End/Home/Backspace/Undo input
qualification passed with visible cursor-position observations. It is opening
the native terminal profile menu now; inspect before further input.
Two recent harness failures remain: r1 unsupported End at02:47:18 and isolated
source dependency preparation at02:57. The latter was corrected by checking
both lockfiles and linking build/node_modules; r2 executed the intended RED.
No third trigger. Full Windows product failure and Stable guard audit remain
unresolved; personal installation unchanged. Do not overlap a GUI matrix.

2026-09-08 02:54 UTC: LIVE native operator r2 qualification/reduction,
`~/native-panel-roundtrip-windows-20260908-r2`. Controller1161552/ticks29957851,
smoke child1161634/ticks29958747 were identity-verified live. Frozen tooling
b5221865da3 includes the repaired Windows key dictionary/extended-key flags,
plus native fixture bash default and explicit tmux profiles. It is committed
in canonical tooling, pushed to Arch mirror and staged. Ten Windows input
checks pass both here and on Arch; 7 operator/56 runtime also pass locally.
Next, wait for operator/state.json, qualify real Ctrl+End/Home/Backspace using
GUI on an expendable fixture file, then perform native tmux panel→editor
roundtrip/graceful reopen reduction. Do not change frozen files or overlap
another matrix. R1 remains a single retained harness failure at02:47:18.

Fresh isolated source archive for regression2676994f6ac is prepared at
`~/src/vscode-remote-revived-id-workspace-test/src`, with ONLY upstream1512
and the new channel test. Its node_modules symlinks the current Insiders build
dependencies; package-lock SHA62f46a0a... matches. It has NOT been transpiled
or tested yet. Use an isolated output and exact Electron42.10.0 for focused
source red validation (don't alter the existing integration build output).
No heavy build is running now. Cached bare Electron archive is
`~/.cache/electron/0226144f8dfca6e6f441565b05a54593f8909a06cea79ab9f3588656bb294d73/electron-v42.10.0-linux-x64.zip`.

2026-09-08 02:51 UTC: native operator r1 STOPPED. At 02:47:18 its Ctrl+End
request hit the Windows adapter's unsupported End key; cleanup ended02:47:26.
This is ONE new harness failure in the rolling window, not a third trigger;
subsequent missing-page/rejected-request messages are the same stopped attempt.
No product actions were performed in r1. Its malformed setup JSON remains
evidence only. The missing-key regression is red on the prior helper and ten
input unit checks pass on the repaired helper. See
`operator-input-qualification-20260908.md`. Operator fixture now starts with
bash default plus three explicit tmux profiles, matching the intended native
control without requiring whole-file settings typing.

Source regression is committed as2676994f6ac and pushed canonical→Arch mirror;
still NOT executed. The old directory named unmodified-current-remote-rewrite
has a different lockfile and no compiled output, so do not reuse it blindly.
The current hidden-client integration build source has the SAME lockfile as
upstream1512 (62f46a0a...), making its installed dependencies a suitable
read-only shared dependency source for a fresh upstream-based test archive.
No production fix was made. Reread the latest run status before any GUI input.

2026-09-08 02:43 UTC: CURRENT NEXT ACTION OVERRIDES THE OLDER PASS PLAN.
Insiders Windows full r2 ended at 02:31:58 UTC: 16 cases passed, then
`terminal-sessions-graceful-evolving` failed on its second normal close/reopen.
The controller and matrix child are gone. Three visible names/locations remain,
but tmux session `handofftest-af944f7a-2` has no client; `-1` and `-3` each have
one. Server/client logs prove editor workspace#2 was relaunched as /bin/bash,
not its earlier tmux command. This is not a tmux-filter or GUI-input miss.
The Windows full run is NOT accepted. Evidence, including a zipped Windows
profile/logs and server PTY logs, is now in the workspace evidence tree.
See `remote-revived-id-workspace-failure-20260908.md`.

The remote channel sends only [id], while PtyService expects (workspaceId,id);
this mismatch exists in upstream1512 as well as candidate08c61. A minimal
Terminal Sessions-free source regression is ADDED but not executed yet on
`test/remote-revived-id-workspace-argument-current`, worktree
`/home/dev/vscode-remote-revived-id-workspace-test`, directly from upstream1512.
Do not implement until red validation, research and separate diagnosis gates.
The relationship to the changed editor fallback launch config still needs
native GUI reduction. No new logical defect number assigned yet.

LIVE: isolated native GUI operator run
`~/native-panel-roundtrip-windows-20260908-r1`, controller1153728/ticks29875996,
operator child1156412/ticks29891982, port19527. Smoke passed; manually
opening workspace settings JSON through native input. Revalidate state before
sending input. Native mode disables Terminal Sessions. New shared operator
mode is tooling8a8bb07c967, committed/pushed canonical→Arch mirror and staged;
7 operator,56 runtime,6 lifecycle units pass (operator also on Arch).
Manual mode reuses preflight/smoke/lock/native input/lifecycle; never grants
product acceptance. Use its frozen `harness/operator_workbench.py send RUN
ACTION VALUE` and preserve per-action receipts. No parallel matrix now.

Next: reproduce the observed panel→editor→restart loss natively (explicit
tmux profiles with ordinary bash as default), prove the source regression red,
research/diagnose per workflow. The Stable-only readiness audit remains open;
do not lose it, and do not backport/accept Stable before resolving both
findings. Personal installation is unchanged. No new established harness
failure occurred in full Windows r2; this is a product-behavior investigation.

2026-09-08 02:16 UTC: Insiders Windows full r2 remains live (controller
1101346/ticks29562527, matrix1104010/ticks29575845). Eleven cases passed,
including both early-close timings, their settled control, missing-PTY title,
overlap, post-revival move, drag/drop and hard evolving layouts. Graceful
evolving layouts are running. No harness failure in this attempt. The four-
second early-close final screenshot and artifacts are copied to
`evidence/master-complete-insiders-windows-20260908-r2/native-reopen-close-4`
and visually inspected; three panel terminals are present. Its yellow extension
warning badge remains visible and must be explained in freestyle; do not
assume the navigator diagnostic accounts for that badge.

IMPORTANT next-checkpoint change: the branch-provenance audit found extra
Stable-only readiness guards e4caf/067ba/dacc in candidate5c2, not present in
the pinned Insiders candidate or its independent paired-revival fix. The
corresponding Stable test replaces the original attachment fixture and assumes
an allocated ordinary PTY with shouldPersist=false is temporarily starting.
Actual BasePty constructs readonly id/shouldPersist together; an intentionally
non-persistent older terminal can retain false. See
`stable-readiness-guard-composition-audit-20260908.md` (toolingc06e042fbf2).
This is an unresolved release-composition finding, not a GUI-confirmed new bug.
No production code/manifests changed. Let the current matrix finish, then
perform the documented native GUI non-persistent-neighbor controls on Insiders
and Stable in both enabled settings BEFORE accepting/changing the Stable
backport. Do not automatically proceed to a claimed final Stable acceptance
without resolving it. If a downstream failure is confirmed, preserve the
passing upstream/Insiders controls and follow research/diagnosis/correction
gates; never manufacture an upstream RED. The full Stable, fresh freestyle
and exact personal handoff requirements remain intact.

2026-09-08 01:59 UTC: Insiders Windows full r2 is still live, verified by
controller 1101346/ticks29562527 and matrix child 1104010/ticks29575845.
Smoke passed; four cases have passed (packaged server, hidden client,
title/process reattach, and zero-delay close during restoration). The
four-second early-close variant is running. No harness failure in this run.
Do not schedule Stable or another matrix until this run's final full result
and cleanup have been verified.

Read-only log audit: `windows-log-audit-20260908.md`. Sampled Windows main
logs have no appUpdate startup error. Renderer navigator compatibility
diagnostics identify GitHub authentication and Remote SSH; the pinned getter
reports and returns undefined rather than aborting activation. A singular
missing-PTY error was a late orphan reply 43ms after a short-lived `Check remote`
shell433 exited, not the actual tmux terminal439. Hidden-client checks pass.
The visible warning-badge question still belongs in fresh freestyle inspection;
do not describe all logs as clean. No new numbered product issue was inferred.

The pinned unmodified official Stable Windows template and cached archive are
already present in the dedicated VM test root. Their identity is recorded in
`current-candidate-release-checklist-20260908.md`; no download or personal
installation mutation was needed. Tooling/source worktree remains separate
from the frozen active harness.

2026-09-08 01:48 UTC: expanded full Insiders local matrix PASSED all 28 cases
at 01:46:57 UTC (2035.8 seconds), with no harness failures in this attempt.
Root: `~/master-complete-insiders-local-20260908-r2`. Controller 1033969
and child 1036164 are both gone; terminal status records full acceptance.
Frozen harness receipts, candidate/preflight metadata, logs and case artifacts
are copied to `evidence/master-complete-insiders-local-20260908-r2`.
Early-close and native-profile panel-name final screenshots were visually
inspected; names also pass exact DOM checks. This accepts the local lane,
not the still-pending Windows, Stable, freestyle or personal handoff gates.

Fresh full Insiders Windows run is live at
`~/master-complete-insiders-windows-20260908-r2`, controller 1101346,
start ticks 29562527. Preflight passed and smoke is running (child 1101419,
ticks 29563438 at the last check). Revalidate identities before relying on
this checkpoint. Do not overlap another matrix. On full pass, run expanded
Stable local and Windows sequentially, then fresh Windows freestyle and the
exact personal handoff. Linux → Remote SSH remains user-disabled.

Audit checklist: `current-candidate-release-checklist-20260908.md`. Historical
Windows thirteen-fix installers are not installers for this candidate; the
new handoff must include all affected client/server bundles, not merely the
workbench bundle. No personal installation changed. Latest tooling docs
commit is 1b3956784b4; executable harness code remains 1f7660f4051. Preserve
the earlier failure history across this successful repair/resumption cycle.

2026-09-08 01:12 UTC: repair qualification PASSED on both enabled lanes.
Windows r4 passed both selected cases at 01:05:43 UTC; local r1 passed the
same cases at 01:11:24 UTC. Both include real dropdown creation, exact names
and tmux identities after reload/full GUI close, plus native mixed Save As/
reload/close-reopen. Their controllers are terminal, not still running.
Artifacts and final screenshot/identity receipts were copied and inspected;
see `harness-workspace-lookup-20260908.md`. Tooling 1f7660f4051 is committed
in the canonical repo and pushed to the ArchSurface mirror.

Automatic resumption: new full Insiders local run
`~/master-complete-insiders-local-20260908-r2` is starting with 28 cases.
Do not overlap another matrix. After it passes, run full Insiders Windows,
then both full Stable lanes with the same expanded frozen harness, followed
by fresh Windows freestyle and exact personal handoff. Retain failure
history; a qualified repair is not product acceptance. No personal install
changed, and no new product defect was established in this repair cycle.

2026-09-08 01:00 UTC: combined repair qualification r4 is live at
`~/harness-workspace-profile-insiders-windows-20260908-r4`, controller
1017832 (verify current ticks/status). It selects explicit profile-menu
creation/panel-name/reload/GUI-close and native mixed Save As/close-reopen,
after its fresh Windows GUI smoke gate. It is a qualification run, not full
acceptance. No other matrix/build should overlap.

R2 ended 00:42:47 because the new profile-menu locator omitted shadow DOM.
R3 selected the menu successfully twice, but ended 00:52:35 before any
restart: relying on index creation let Rename hit the preceding terminal;
the capture also included a hidden empty list template. Screenshots preserve
the preceding terminal's new name and the new terminal's default name.
Fixes now inspect shadow roots read-only, click the new visible row before
renaming, and filter hidden templates without accepting visible blank names.
Retain both unexpected qualification failures in the current repair cycle.

The audit also found stale case settings in the shared Windows profile.
New runs now have run-specific user data, state transfer/logs follow it,
and new staged cases carry only VM SSH/compatibility settings forward.
Restarts within the case retain their exact state. Personal and legacy test
profiles were not erased. All 56 runtime, 6 lifecycle, 4 profile-input and
7 DOM checks pass in the workspace; runtime/input/DOM also pass on ArchSurface.
See `harness-workspace-lookup-20260908.md` for details and evidence.
After r4 qualifies, qualify the profile case locally, then run fresh full
28-case Insiders and Stable matrices sequentially in both enabled lanes,
then fresh Windows freestyle and the exact personal handoff. None are yet
accepted by these partial/qualification results.

2026-09-08 00:41 UTC: another repair qualification is live. Windows isolation
r1 passed smoke and hard-evolving, but stopped at 00:30:51 when its strict
database lookup could not find optional `workspace.json` metadata after Save
Workspace As. The real saved-workspace database was identified exactly as
1fed9dee43c3baa4da7ddc8f6103c8e0 using the pinned source's Windows URI/MD5
calculation and the main log. No terminal product fix was made. Evidence:
`harness-workspace-lookup-20260908.md` and `evidence/harness-workspace-lookup-20260908`.
That report records the third-failure trigger, conservatively including the
container's missing-jq helper qualification attempt; history remains retained.

The repaired lookup/transfer preserves exact workspace identity even without
optional metadata, with a separate JSON receipt, ambiguity/conflict guards,
and no newest-file fallback. Actual preserved Windows DB snapshot succeeded;
53 runtime tests pass in the workspace. Fresh Windows qualification is live
at `~/harness-workspace-profile-insiders-windows-20260908-r2`, controller
1004670, selecting mixed native Save As/close-reopen and the newly added
explicit persistent-profile dropdown/panel-name/reload/close-reopen case.
Revalidate PID/ticks before relying on this note. The full suite now has 28
cases; no candidate is accepted until the expanded full gates and freestyle
pass. The same new profile-menu case still needs local GUI qualification.

2026-09-08 00:24 UTC: Insiders local full r1 ended at 00:07:34 with five tmux
clients for four visible terminals. This is now confirmed harness contamination:
PID 939656 is recorded in the interrupted Stable Windows r1 ptyhost log with
that earlier workspace's cwd. Both cases reused the port-only session name.
Evidence/profile/screenshot copied to `evidence/harness-session-isolation-20260908`.
See `harness-session-isolation-20260908.md` for the original-time failure count.

Native sessions now include a run-workspace digest, preserve it in staged
settings across restarts/Save As, and keep exact client-count assertions.
Nine namespace and eight client-oracle checks pass locally and on ArchSurface;
47 runtime checks pass locally. Local GUI qualification passed at 00:23:22
under `~/harness-isolation-insiders-local-20260908-r1` (smoke plus the previously
failing three-hard-restart scenario). Windows focused qualification is starting
at `~/harness-isolation-insiders-windows-20260908-r1` (hard evolving plus
mixed Save Workspace As/full close-reopen). Check actual controller identity.

The Insiders package build did pass at 23:52:23, producing exact 08c61 runtime;
source gates on both lines remain passed. Full Insiders local and both Windows
matrices, fresh freestyle, and final personal handoff are not yet accepted.
Older live-job statements below are historical. No personal install changed.

23:49 UTC: package repair qualification r2 is live (controller 952578,
start ticks 28837951; gulp 952631, ticks 28838147) under
`~/master-package-insiders-20260907-r2`. It passed the previously failing
Copilot stage and is bundling the desktop; account memory is about 6 GiB
of 10 GiB. No GUI matrix is active during this repair. Tooling commit
270cf23c11b (including the outer-loop docs and subsequent harness corrections)
is committed in the canonical repo and pushed to the ArchSurface mirror.
All 47 runtime checks passed there. The qualifying CLI smoke's final screenshot
was copied to `evidence/harness-cli-20260907` and inspected: remote workbench
connected, no connection dialog. The yellow extension warning badge remains
to be explained during the fresh GUI/freestyle checks; smoke is not product
acceptance. Revalidate build status, do not infer completion from this note.

23:46 UTC: another repair cycle is active. Insiders package r1 failed at
23:42:29 UTC because the guarded build environment omitted the prerelease
`VSCODE_PUBLISH_COUNTER`. Together with retained failures at 23:26:55 and
approximately 23:34, this triggers repair again. Windows Insiders full r1
was deliberately stopped at 23:44:34, before matrix acceptance; both its
controller and child are gone. The successful prior smoke is preserved.

The package runner now sets private, unpublished Insiders counter zero (the
source contract accepts integers 0–99), sanitizes inherited release values,
and records only allowlisted nonsecret build metadata. The other Copilot
environment requirements and expected SDK/ripgrep source directories were
checked against the actual pinned source. Unit checks pass 47/47 locally;
ArchSurface checks and guarded package r2 are being launched for qualification.
Do not restart a GUI acceptance matrix until this repair qualifies. The
previous 08553 Linux package remains in its timestamped backup. No production
code was changed and no personal installation was replaced.

23:42 UTC: the 23:34 harness repair cycle qualified and resumed automatically.
See `harness-repair-cycle-20260907-2334.md`; retain its three triggering
timestamps across resumption. No product change was made. Source gates pass
on Insiders 08c61 (1,244 tests, 15 pending) and on test-only Stable revision
ce33698 over runtime 5c2e8e2 (1,213 tests, 15 pending, plus 11 storage tests).
Source receipts/logs are copied under `evidence/source-validation-20260907`.
The server CLI resolver passes 46 runtime tests on both hosts; Windows
Insiders GUI smoke passed at `~/harness-cli-insiders-windows-20260907-r1`.
Modified extension 0.22.2 is installed on that exact Insiders server, with
0.22.1 retained in the extension backup described in the repair report.

Active jobs: full Insiders Windows matrix
`~/master-complete-insiders-windows-20260907-r1` (945745) and the guarded
Insiders Linux desktop build `~/master-package-insiders-20260907-r1` (945800,
3072 MiB heap). Previous Linux package is recoverable at
`~/src/vscode-hidden-client-integration-work/VSCode-linux-x64.previous-08553-20260907-2342`.
Do not overlap another matrix or heavy build. After these pass, complete the
Insiders local matrix and rerun the interrupted Stable Windows full matrix;
then run fresh Windows freestyle on the final Stable candidate. The original
Stable Windows r1 ended deliberately interrupted (not passed), with no live
controller/child. The user's personal installation/profile is unchanged.

23:27 UTC: Windows full remains live (910355/914276), with the settled
close/reopen control in progress. Stable source validation stopped at 23:12:09
UTC: typecheck, layers and transpilation passed; Chromium ran 777 passing,
6 pending and 5 failing tests. Initial diagnosis identifies incomplete Stable
test fixtures (missing `processReady`, group `instances`, and backend
`whenReady`), with the corresponding Insiders fixture changes already present.
The shutdown assertion also needs to distinguish the intentional Stable
pre-snapshot layout publication from a later disposal-driven overwrite.
Do not accept this source gate or call it a new product bug without verification.
Insiders source checks are now running at `~/master-source-insiders-20260907-r1`
(927902); this is the only active heavy source task. Count the Stable source
run as one failed harness attempt once its fixture diagnosis is verified,
using 23:12:09 UTC, not five failures for its five failing assertions. The
current GUI run remains frozen and has not been modified.

23:10 UTC: Stable local full run PASSED all 27 cases at 23:07:40 UTC, with
`acceptance_passed=true` and both recorded processes gone. Its frozen harness
is preserved at `~/master-complete-local-20260907-r1`; there were no harness
failures in that run. Critical local screenshots (early close, hard and
graceful extension layouts) were copied to the lifecycle evidence directory
and visually inspected. Windows full is now live at
`~/master-complete-windows-20260907-r1` (controller 910355). Stable source
validation is also live at `~/master-source-stable-20260907-r1` (910422), with
a 3072 MiB heap and the account's 10 GiB guard. Typecheck passed; layers are
running. Its later Chromium/Electron unit checks are supplemental source
gates; its local Electron window cannot disturb the Windows GUI. Do not
start another heavy build until source validation exits and releases its
build lock. Insiders Linux rebuild/requalification and freestyle remain.

22:47 UTC: full Stable local run `~/master-complete-local-20260907-r1` is live
(controller 816491, matrix 818892), with 5c2e8e2 and integrated VSIX 0.22.2.
Ten gates passed; hard-evolving is in progress. Do not launch another matrix
while it owns the shared lock. Windows full follows, then remaining Insiders
requalification with the complete VSIX and fresh Windows freestyle. The
Insiders Windows package/server are already 08c61; Linux is still 08553 and
requires an exact-commit rebuild, preserving its prior package. Two proactive
cross-release preflight corrections now pass 41 runtime tests; they are not
yet staged into any active run. See the lifecycle hardening report. No product
failure or new build is currently running; no personal profile was changed.

22:33 UTC checkpoint: lifecycle repair `92679dee975` passed 44 harness checks
on both the container and ArchSurface and passed first-attempt local and
Windows GUI smoke (`harness-lifecycle-{local,windows}-20260907-r1`). Both runs
are terminal. The input audit corrected a marker-only VSIX that omitted two
accepted extension fixes: integrated 0.22.2 is `d126675` in the canonical
Terminal Sessions repo, compiled with 9/9 unit checks. The full runner now
requires the packaged-server probe instead of silently omitting it. Enabling
its profile-payload check exposed and corrected one caller-side cancellation
failure (about 22:27 UTC); ordinary and persistent payload probes now pass.
Next: stage the complete candidate, run fresh full local and Windows matrices,
requalify the integrated extension with Insiders as needed, then freestyle.
No matrix is presently running and no personal installation has changed.
See `harness-lifecycle-hardening-20260907.md` for evidence and rolling history.

The latest user instruction replaces stop-and-await-user with automatic
repair/resume. Run the existing master workflow (including Windows GUI
freestyle) until it passes or the third harness failure in a rolling
30-minute period triggers a repair cycle. Preserve evidence, stop scoped
test jobs, improve and qualify the harness, then resume the interrupted
workflow without routine confirmation. Retain failure timestamps across
cycles; a qualified repair handles its trigger without erasing the history.
All product, release-line, GUI, resource and acceptance gates remain intact.
The full rule is in `AGENT.md`, the repository's `WORKFLOW.md`, and `HARNESS.md`.

The failures below are the input to the current lifecycle/build-preflight
hardening work. That work is in progress; this documentation change does not
claim a new matrix or freestyle pass. The older stop descriptions below are
historical and no longer require waiting for the user to resume after repair.

## Historical harness stop triggered — 2026-09-07 21:46 UTC

The then-current rolling 30-minute stop condition was triggered. Three distinct
harness failures occurred between 21:37 and 21:46 UTC:

1. Local preflight could not find the pinned 5c2e8e2 Linux desktop package.
2. Local preflight rejected that correctly built Stable desktop because its
   product JSON represents Stable as a missing/null quality field.
3. The full-matrix launch wrapper tried to create its controller-PID file
   before the runner created its run root.

The first two were corrected and covered by the 33-test harness suite, but
they still count as failed attempts. The third triggered the user rule, so the
started local smoke was deliberately stopped and its exact scoped process
groups were terminated. No Windows run started, no matrix result is accepted,
and no test/build process remained for that run. The rule then required
awaiting user direction; the latest automatic repair loop above supersedes it.

## Historical harness stop rule — 2026-09-07 (superseded)

The user replaced the baseline-relative reliability rule: stop and alert on
the third harness failure within any rolling 30-minute period; continue with
at most two. Count actual failed attempts across enabled settings, retaining
their timestamps across retries, edits and run boundaries. The full rule is
in `AGENT.md` and the repository copy `WORKFLOW.md`; `HARNESS.md` is aligned.
The earlier reliability rule and stop report below are historical, not an
additional active gate. This documentation update does not launch a test run
or claim that the outstanding full-matrix and acceptance gates have passed.

## User-authorized harness improvements — 2026-09-07

The user requested "improve harness robustness" after the reliability stop.
The new tooling commits `9c799f47093` and `8e64ae933ac` consolidate normal
launch/reload readiness, remove focus changes from read-only probes, extend
smoke to four reloads and three reopens, and collect Windows failure logs.
See `harness-readiness-hardening-20260907.md`.

Local and Windows smoke both passed on their first attempt. The full Windows
qualification run at `~/harness-readiness-windows-full-20260907-r1` passed
eight cases, then exposed a one-shot panel-tab focus assumption. Commit
`7e064479626` adds a bounded wait for that visible input target and a focused
mode in the shared runner. Fresh focused runs passed the drag regression and
Terminal Sessions exact GUI workflow on both platforms:
`~/harness-readiness-windows-focused-20260907-r1` and
`~/harness-readiness-local-focused-20260907-r1`.
Windows uses matching 5c2e8e2 client/server; local uses the explicit older
6129346 harness baseline. All runs are terminal, with no runner left active.
This completes the authorized harness improvement/qualification round.
The full matrix has not been rerun on the final harness, overall reliability
improvement remains unproven, and master-workflow acceptance remains paused.
No personal build was replaced.

Correction to the earlier r2 failure report: the first close/reopen succeeded;
the following reload stalled for about 95 seconds. A missing remote-readiness
check is established, but the resolver stall's root cause is still unknown.
The stop report contains the corrected interpretation.

## Historical harness-reliability stop rule — 2026-09-07 (superseded)

Earlier user instruction: if harness errors are not significantly less frequent
than before the refactor, stop the master workflow and alert the user; do not
keep repairing/retrying autonomously. The full rule is in `AGENT.md` and the
canonical tooling branch's `test/terminal-restoration/WORKFLOW.md`.
Before the next full matrix, record a representative pre-refactor baseline
from the retained logs. Review comparable per-lane rates after each harness
interruption and attempted matrix, preserving failed attempts and repair cost.
The existing smoke passes do not establish that this frequency gate passed.
This instruction changes the workflow; it does not resume the paused run or
claim that the stop threshold has already been measured or triggered.

### Stop triggered — 2026-09-07

The threshold is now measured and triggered. The frozen full Windows run
`~/harness-windows-full-20260907-r1` passed smoke and
`native-hidden-tmux-client`, then stopped before product assertions in
`native-title-process-reattach`: strict workspace lookup did not decode the
`%2B` in the stored Remote-SSH authority. This is a harness defect. The
pre-refactor comparable sequence had one harness abort then a 26-case pass;
the refactor qualification plus full attempt has 3/5 failed Windows attempts
and 2/3 failed Local attempts. That is materially worse, not significantly
less frequent. Under the user rule, **stop**: do not repair/retry, do not run
the master workflow, and alert the user. Evidence and exact counts are in
`harness-reliability-stop-20260907.md` and its evidence directory. No test or
build process remains live; no candidate is accepted.

## Harness consolidation — 2026-09-07

At the user's request, implementation is underway to consolidate the harness
before resuming the main workflow with it. `HARNESS.md` and
`scripts/run-restoration-matrix.py` are the new entry point/documentation.
The old Windows run was deliberately not modified while live:
`~/vscode-windows-remote-full-5c2e-r2-20260907-185305`, dispatcher 536099.
It has now completed: **all 26 cases passed**, verified on 2026-09-07 at
19:13 UTC. The dispatcher is no longer running. This was the old harness;
do not call it a full-suite validation of the new controller.

- New shared runner: strict candidate manifest, complete platform hook set,
  explicit Node/client/server/extension identity, required-commit ancestry,
  frozen Arch/Windows harness copies and run-specific Windows tasks, GUI smoke
  gate, shared matrix lock, bounded stages, timestamped results and PID/start
  identity status checks. Old main Stable/Insiders wrappers now delegate.
- 29 runner checks passed locally and on Arch, plus 7 Windows input checks,
  3 scoped local-helper cleanup checks, and the existing scope/close/topology
  checks. Windows build-wrapper
  tests passed 4 real PowerShell fixtures; evidence on the VM:
  `AppData/Local/Temp/restoration-build-wrapper-09f45f8d86da485a8f6a2658e1ed0c95`.
- Real Windows preflight passed in `~/harness-preflight-20260907-r2`.
  Local preflight correctly rejected the still-missing 5c2e local client in
  `~/harness-local-missing-build-20260907-r1`.
- Windows GUI smoke **passed** in `~/harness-windows-smoke-20260907-r3`.
  Local GUI smoke **passed** in `~/harness-local-smoke-20260907-r3`, using the
  explicitly pinned older 6129346 local package for harness qualification
  only. Both tested native keyboard/mouse, screenshot, normal close and reopen;
  this does not validate restoration on the missing newer local package.
  Final Windows smoke `~/harness-windows-smoke-20260907-r4` also **passed** at
  19:28 UTC after the local correction. Both lanes now qualify the basic
  harness lifecycle. No full comprehensive run through the new controller has
  yet completed. Screenshots and metadata are copied under workspace
  `evidence/harness-qualification-20260907/`.
- Preserved setup failures: Windows r1 lacked a process-local execution-policy
  flag; Windows r2 parsed a forward-slash path through cmd.exe's `type` command.
  Local r1 exposed virtualenv symlink resolution; local r2 exposed a dconf
  process retaining the debug listener after normal exit. Each boundary was
  corrected and covered by tests. r2 runs were intentionally interrupted once
  their harness cause was established, never counted as product failures.
- Local normal-close cleanup captures only same-user dconf proxy watchers
  parented by the exact desktop and holding its debug listener. It requires
  proven desktop exit before retiring the captured helper; PID/start-time,
  executable and pidfd checks prevent cleanup of a reused/unrelated process.
- Windows and server candidate is full commit
  `5c2e8e2eb17082abeae7f45c689eb36ee9c9b8f1`, an integration merge combining
  accepted stack 6129346 and the newer 929a75 stack. The omitted fallback-title
  fix caused an existing regression to fail on 929; that case has now passed
  in the live 5c2e run. This is an integration-composition correction, not a
  newly established upstream bug. The new manifest requires both stacks.
- The Windows package itself built successfully; its old wrapper mistook
  Robocopy success 1 for failure. The corrected wrapper validates a separate
  child process and the build/finalizer normalize successful native status.
  The attempted local build did not compile: first a stale Node path, then a
  missing explicit cwd. The new build runner rejects those conditions before
  building and checks the hard 10 GiB account limit/headroom.

No new candidate is accepted or handed off yet. The master-workflow goal is
currently paused (verified with the goal state); do not describe a full matrix
or build as running without checking its process. Preserve the original
Insiders-first, Stable, enabled-lane and outer freestyle requirements. The
tooling worktree is `/home/dev/vscode-harness-runtime`, owned by the canonical
repo on branch `tooling/terminal-restoration-harness`.
The implementation and validation documentation are committed there as
`da1ec97f55d`, followed by executable-mode preservation for clean Git archives.

## Active matrix override — 2026-09-06

At the user's request, Linux → Remote SSH is temporarily disabled for the
master workflow until explicitly re-enabled. Required lanes are local Linux
and Windows 11 → Remote SSH on ArchSurface, for both Insiders and Stable and
for Terminal Sessions integration. Record the disabled lane as
`SKIPPED (user-disabled)`, not passed; preserve its tests and evidence. The
Windows GUI freestyle outer loop and all other gates remain required. This
overrides historical three-environment requirements in the checkpoints below;
see `/workspace/AGENT.md` for the authoritative workflow.

## Latest verified checkpoint

- Update 19:34 UTC: Windows resume92053 remains live; core bundle passed
  (143058ms,24bundles, syntax checks) and packaging started. Verified node18108
  at21:33:47 local time, CPU5.984375s. Previous build82128 is terminal, do not
  resume its handle. No Arch build/test is live. Independent branch HEAD
  63d2ba6c774 adds documentation/scripts only over tested/runtime b63e9f4cc48.
  Local GUI13934 passed and screenshot was inspected. Before integration,
  add/verify cancellation during the initialization replay/performance-marks
  awaits so backend readiness cannot be signaled after a later shutdown;
  documented in panel-incomplete-revival-fix.md. Matching independent server
  build remains ready to run after Windows heavy packaging finishes.

- Update 19:31 UTC (21:31 Arch/Windows local time): local independent GUI13934
  PASSED, including exact names and tmux clients; screenshot inspected and
  artifacts copied to `evidence/panel-revival-independent-local-r1/`.
  Windows82128 failed at core bundling because fresh src lacked generated
  codicon.ttf. This was a staging error, not a GUI/product failure. Updated
  RebuildCoreOnly to run upstream copy-codicons, API-name and extension-point
  generated-resource tasks. Resume92053 is live and generated-resource tasks
  are progressing. No Arch GUI or heavy build is live. Matching server build
  remains prepared/not started. Earlier checkpoint times below that were
  labeled UTC in this session actually used Arch/Windows UTC+02 log time.

- Update 21:29 UTC: candidate independent fix b63e9f4cc483306cf4fcb09b501a6fbddb928ac5
  PASSED full client typecheck, layer checks, transpile, and15source tests
  (14585 exit0). Includes real-backend retention, canceled-before-ready,
  canceled-in-flight, and successful replacement tests. Earlier typecheck
  failures were fixture type errors, corrected before this pass. The fix now
  waits for attachment before backend readiness/persistence, retains recovery
  records until replacement, refreshes the initial snapshot after readiness,
  and uses cancellation to reject late storage writes.
  Local GUI probe13934 is running in
  `~/vscode-native-panel-reopen-close-local-independent-20260906-r1`, native
  close/reopen/early-close/reopen, zero delay. Both closes completed; final
  assertions running. Windows independent build82128 is running from canonical
  archive SHA2561e6e93fb6c54aebb5aa91b57ef5eff4b02c4e1fe73616a40976865b50dffef89.
  Stager preserves3c833 app and old src subtree; dependency/build/extension
  manifests match3c833. Matching server script is prepared, not yet run:
  `scripts/build-panel-revival-independent-server.sh`. Arch server build source
  mirror is detached b63e9f4cc48; do not build while Windows heavy build runs.
  No integration or Stable acceptance yet. Regression branch7a3e6781037 has
  type-correct fixtures; its earlier behavioral RED is preserved. Revalidate
  current handles before assuming any job is live or complete.

- Update 21:16 UTC: surrounding TerminalService suite84307 PASSED11tests
  on partial fix2bc43408e27. New real-backend regression3da09bd36e2 is clean
  RED (30247 exit1, one expected assertion, no fixture failure):
  `RemoteTerminalBackend.getTerminalLayoutInfo()` removes both buffer and
  layout before any attachment. The regression branch adds only an export
  of the existing backend class for testing, not a behavioral change.
  Actual backend is constructed through workbench test DI; only transport
  RPCs/events are faked. This confirms why the three passing service tests
  are not full fallback coverage. No source/build/GUI job is currently live.
  Next: preserve the previous coherent records until complete replacement,
  refresh them after successful attachment so a retained old snapshot cannot
  create duplicates on a subsequent reload, and add corresponding backend
  tests. Do not call2bc434 a complete fix or build/handoff it as accepted.

- Update 21:13 UTC: independent implementation2bc43408e27 now passes all
  three focused source regressions (87442 exit0; transpile4442ms, tests3pass).
  It bounds attachment waiting by the existing2000ms deadline, prevents a
  late attachment from initiating shutdown persistence, and skips empty
  layout publication while a restored process lacks its persistent ID.
  Regression branchdb58df8c8a7 is verified clean RED (56058 exit1, three
  assertions) on upstream production, including corrected missing-ID fixture.
  The first implementation test failed from a mistakenly removed timeout
  import; corrected in3a0450bded8, then successfully rerun. Both branches
  mirrored to Arch. No GUI/build has been run for this partial implementation.
  Next required code work is real backend fallback preservation: both backends
  currently consume saved buffer/layout before attachment; simply waiting or
  skipping an empty write does not retain those records at a shutdown timeout.
  Retain coherent recovery data until a complete replacement is published,
  without allowing stale state to revive duplicate processes on later reloads.
  Add actual backend coverage rather than treating the fake-backend source
  tests as proof of the full data path. Surrounding TerminalService tests are
  now being run. Stable and personal installations remain unchanged.

- Update 21:03 UTC: diagnostic GUI43002 completed RED (expected3, stored1,
  visible1). Screenshot inspected; full Windows logs/workspace storage and
  server ptyhost log copied to
  `evidence/windows-panel-incomplete-revival-diagnosis-r1/`.
  The trace proves that restored panel attachments8/9/10 were still pending
  when shutdown wrote only background11/12; next launch read11/12. An empty
  panel layout had already been written before shutdown. Diagnosis and second
  upstream research are documented and committed on diagnosis branch
  aa073fce2c4 (mirrored). No credible matching PR was found.
  Extended isolated source regression79e0a947e3f confirms both1ms and3000ms
  attachment cases RED, tool25348 exited1 with two expected assertions and no
  fixture failure; transpile passed. The late case rejects writes initiated
  after the2000ms shutdown deadline. Independent fix branch
  `fix/terminal-panel-incomplete-revival-current` is created directly from1512,
  HEAD5a2051ca92d contains only the regression commits. No production fix yet.
  All GUI/build/source-test handles mentioned here are terminal; no test is
  currently running. Next: implement restoration-aware snapshot/layout
  publication with bounded shutdown and retained fallback state, then focused
  source and both enabled GUI lanes before integration/full matrices.

- Update 20:55 UTC: Windows diagnostic build31599 completed successfully;
  matching server build56432 completed and installed3c8330bd096 in the new
  isolated `.vscode-server-oss-panel-revival-diagnosis` root. The previous
  packaged server was verified as5c600 and preserved as
  `vscode-reh-linux-x64-pending-editor-control-5c600f8a6f`; the first preflight
  rejected a stale071c assumption without changing it. Native Windows GUI
  diagnostic rerun is starting in
  `~/vscode-native-panel-reopen-close-windows-diagnosis-20260906-r1`.
  Regression branch13ecc8bb240 adds exact original-name assertions and is
  mirrored to Arch. Earlier passing controls predate that added assertion.

- Newest activity: upstream early close during process revival is now GUI RED
  without Save As or Terminal Sessions. Tool41030 exited1 in
  `~/vscode-native-panel-reopen-close-windows-upstream-20260906-delay4`:
  three named terminals became one fresh terminal. Upstream settled control
  59307 PASSED in `~/vscode-native-panel-reopen-close-windows-upstream-20260906-settled-r1`.
  Both used ade8 (unmodified production relative to1512), matching server.
  Preserved RED evidence: `evidence/windows-reopen-early-close-upstream-delay4/`.
  Candidate renamed Save As control53432 also FAILED (one fresh terminal),
  with trace evidence `evidence/windows-save-early-close-renamed-r1/`.
  Source regression b68fc530ce8 is clean RED (99935): expected41,42,43, got[].
  Local source GUI probe3332 PASSED in
  `~/vscode-native-panel-reopen-close-local-upstream-20260906-delay0`;
  local evidence `evidence/local-reopen-early-close-upstream-delay0/`.
  Diagnosis branch `diagnose/terminal-panel-incomplete-revival-current`
  has instrumentation3c8330bd096 (only client terminal files). Windows build
  tool31599 is RUNNING from its verified canonical archive; it preserves5c600
  in `VSCode-win32-x64-pending-editor-control-5c600f8a6f`.
  No heavy Arch build is running. Matching diagnostic server packaging and
  instrumented Windows GUI rerun are next. All previous GUI handles, and
  source-transpile/test handles85486,44236,99935, are terminal. No production
  fix or Stable backport yet. See `panel-incomplete-revival-diagnosis.md`.

- Goal remains incomplete. Candidate Insiders integration is
  `5c600f8a6f101337444d519286c0e064b7c68422` (twenty accepted fixes plus two
  pending fixes). Independent branches for the pending fixes are
  `fix/terminal-revive-live-process-current` (`f487eff2255`) and
  `fix/terminal-editor-pending-attachment-current` (`e023308edc0`).
- Corrected Windows GUI matrix FAILED: tool session40171 exited1; Arch
  dispatcher3007489, evidence root
  `~/vscode-pending-editor-guard-windows-matrix-20260906-r2`, outer log
  `~/vscode-pending-editor-guard-windows-matrix-r2.log`. Revalidate this process
  has no live dispatcher3007489. Both Windows client and remote server
  identify5c600. Preserve this failed run; do not resume it as a passing matrix.
- Passed so far: packaged-server check, hidden-client cycles, title/process
  reattachment, missing-PTY editor title, supplementary seeded overlap,
  post-restoration editor-to-panel move, drag-and-drop, and native hard
  evolving layouts (all three restarts), and native graceful evolving (normal
  desktop exits verified), and all three hard mixed-ID repetitions.
  Terminal Sessions hard evolving also passed all three restarts with VSIX0.22.1
  (final four-session topology and delayed checks). Its final screenshot is
  preserved as `evidence/pending-editor-guard-windows-matrix-r2/ts-hard-final.png`
  and visually checked. Terminal Sessions graceful evolving also passed all
  three restarts, with normal exits verified and final four-session topology;
  screenshot `ts-graceful-final.png` is saved in the same evidence directory.
  The Terminal Sessions exact GUI Save Workspace As / reload / close-reopen
  workflow also passed. Both renamed-panel-terminal restart cases passed,
  preserving exact names and tmux sessions. Native Save Workspace As panel
  layout FAILED: expected three panel terminals after normal close/reopen,
  observed one. Later workspace/startup-close cases did not run.
- New failure evidence is saved in
  `evidence/windows-native-save-panel-failure-r2/`: before/after GUI captures,
  failed screenshot (visually confirmed one terminal), full isolated Windows
  logs/workspaceStorage, and relevant remote-server log sets. The pre-close
  new-renderer capture has no visible terminals yet. Investigate rapid normal
  close during Save Workspace As restoration; do not yet call this a new
  defect or a harness failure. No Terminal Sessions is involved in this case.
  Create an isolated reproduction branch, reproduce on current upstream
  Insiders, then follow the research/diagnosis gates if a product failure is
  established. All release/backport/handoff gates remain paused.
- Isolated test branch `test/terminal-save-workspace-early-close-current` is
  now b5a6e4200e9, mirrored to Arch. It inherits test-only infrastructure over
  upstream1512, not production fixes. Safe Windows helper and exact-count
  checks pass. New wrapper `save-workspace-early-close-windows.sh` supports a
  settled control via `VSCODE_SAVE_CLOSE_WAIT_FOR_TERMINALS=1` and holds the
  matrix lock. Candidate focused repeats94273/r1 and49015/r2 both passed, so
  the matrix failure is intermittent. Removed the extra pre-close CDP topology
  read after r1 to avoid shifting the original timing. Failure log
  `logs/20260906T193243/window1/renderer.log` reports missing PTY348 after
  reopening; this is a lead, not a diagnosis.
  Upstream focused run28383 (Arch wrapper3070448, native child3070453) finished in
  `~/vscode-save-workspace-early-close-windows-upstream-20260906-r1`, using
  Windows control `VSCode-win32-x64-upstream-control-ade8b90918` and matching
  server in `~/.vscode-server-oss-hidden-current`. ade8 changes only test files
  relative to1512. It exited2 because Save Workspace As did not complete the
  renderer/remote reconnection; this is not a discriminating RED for the new
  post-close failure. Artifacts copied to `evidence/windows-save-early-close-upstream-r1/`.
  Read-only GUI inspection during28383 shows Disconnected from SSH immediately
  after Save Workspace As, before the intended close step. A screenshot is
  preserved in that run's artifacts as `upstream-disconnected-before-close.png`.
  This earlier failure boundary must not be conflated with the candidate's
  missing-panel-after-close failure; a discriminating upstream reproducer is
  still needed.
- Next reduction25044 completed PASS:
  `~/vscode-native-panel-startup-close-windows-upstream-20260906-r1`, log
  `~/vscode-native-panel-startup-close-windows-upstream-r1.log`, port19522.
  Same upstream ade8 client/server; existing native reload-close mode with
  `VSCODE_RAPID_CLOSE_INITIAL_WORKSPACE_FILE=1`, three panel terminals, no
  Save Workspace As and no Terminal Sessions. This avoids the earlier Save As
  disconnection. Inspect its actual result rather than attributing every
  upstream failure to the newly observed candidate anomaly.
  It retained all three panel terminals after ordinary reload/early close, so
  this does not establish a new upstream RED. Candidate settled-close control
  completed PASS in
  `~/vscode-save-workspace-settled-close-windows-candidate-20260906-r1`, log
  `~/vscode-save-workspace-settled-close-windows-candidate-r1.log`, with
  `VSCODE_SAVE_CLOSE_WAIT_FOR_TERMINALS=1`. Same5c600 client/server. Continue
  reducing/repeating the actual failure; do not claim the missing-PTY title
  error, startup timing, or a previous fix as the cause without evidence.
  Settled control55848 is terminal. Candidate early-close repeat r3 FAILED
  (tool38233 exited1) in `~/vscode-save-workspace-early-close-windows-candidate-20260906-r3`.
  Exact result: two panel terminals instead of three, confirmed by screenshot.
  Evidence is copied to `evidence/windows-save-early-close-candidate-r3/`.
  Upstream no-Save-As timing probe45333 is running in
  `~/vscode-native-panel-startup-close-windows-upstream-20260906-delay2` with
  a two-second delay after renderer reload, ade8 client/server, port19522.
  Matrix40171 and focused handles94273,49015,28383,25044 are terminal; do not
  poll them as live jobs. Preliminary upstream research is recorded in
  `save-workspace-early-close-regression.md`; no exact candidate PR identified.
- Visual follow-up before handoff: the hard Terminal Sessions final screenshot
  has yellow warning badges on terminal labels (and crowded panel-title text).
  Identify the warning tooltip through native GUI hover after the active matrix
  finishes; do not assume the badges harmless or a new defect. Read-only
  inspection of the ongoing fresh graceful case did not show those badges.
  Do not perturb its input sequence to inspect a previous case.
- Do not run local GUI tests concurrently with this matrix: shared ports.
  The packaged local production control is `VSCode-linux-x64-control-5c600f8a6f`
  under `~/src/vscode-hidden-client-integration-work`; the unsuffixed package
  there is diagnostic071c, not the production candidate.
- Earlier local panel-loss anomaly remains unexplained. Evidence and caveats:
  `local-layout-consumption-regression.md`. No speculative fix23. Preserve
  original failing artifacts. New diagnostic/test documentation is in
  `ef00664a258` / `0bdd94626f0`; these do not change the runtime.
- Prepared diagnostic probe in test branch9894058291e (mirrored to Arch):
  `local-layout-gap-crash-probe.sh`, invoked via `VSCODE_RAPID_CLOSE_SCRIPT`
  in the native harness's reload-close mode. Its helper reads SQLite and
  deliberately crashes the exact local desktop at an observed missing-layout
  gap, then the GUI harness reopens and checks identity. Diagnostic only, not
  release acceptance or a claimed cause. Four pidfd targeting/timeout/exit
  helper tests passed both here and on Arch. New files are staged in Arch's
  harness directory, but the GUI probe has not run: wait for Windows40171 to
  finish before using diagnostic071c in a fresh isolated local profile.
- Still required: complete/inspect the enabled Insiders matrices and resolve
  the anomaly; Stable backports of the two pending fixes and both enabled
  Stable matrices; then the Windows freestyle outer gate. No personal build
  replacement or new freestyle acceptance is claimed.

## Historical checkpoints (chronological)

The entries below preserve the investigation as it happened. Their uses of
“current” and “running” refer to the time of each entry, not current liveness;
consult the latest verified checkpoint and actual processes first.

## Current issue

Hidden extra tmux client after native terminal move editor → panel and Reload
Window. Reproduced twice using GUI mouse/keyboard on Windows → ArchSurface
with stock tmux and Terminal Sessions disabled. Second run captured both
clients for 30 additional seconds, with exactly one visible panel terminal.
See `hidden-tmux-client-regression.md` and `evidence/hidden-client-windows-r2`.

## Source and builds

- Current upstream main verified at `1512d0c4bf14ee644cf3e8617930beae20999e00`.
- Canonical isolated branch `test/terminal-hidden-tmux-client-current` contains
  only the test/harness additions on that upstream base.
- ArchSurface's build mirror has been recreated at
  `~/src/vscode-terminal-editor-fix`; canonical branches remain in the workspace.
- Isolated Linux source: `~/src/vscode-hidden-client-current-work/src`.
  Build logs: `~/src/vscode-hidden-client-current-work/logs/`.
  Build was started with `build-hidden-client-current-linux.sh`; revalidate
  live process and exit file before taking further build actions. Initial
  invocation lacked BUILD_SOURCEVERSION; the workspace script now sets it.
  If package commit is missing, rebuild packaging with the canonical source
  commit explicitly exported. Do not accept unidentified binaries.
  Update: initial client packaging passed, but had null commit. Repackaging
  with explicit BUILD_SOURCEVERSION passed and reports `ade8b90918b...`.
  Server compilation first regenerated stale upstream `monaco.d.ts`, then
  failed an unrelated protected-property mangler assertion (`getTooltip` in
  sessionChangesEditor). The supported `compile-build-without-mangling` path
  is now running via `build-hidden-client-server-unmangled.sh`, followed by
  server bundle/package tasks. No application visibility patch was made.
  Update: legacy no-mangle compilation exhausted its 6 GB heap (exit 134).
  The upstream esbuild server CI lane completed successfully via
  `build-hidden-client-server-esbuild.sh`; its source tree is clean again
  after reversing only the generated monaco declaration change. Both Linux
  packages identify commit `ade8b90918bbe1738b94fbb60e84509208da567b`.
  Matching server staged at
  `~/.vscode-server-oss-hidden-current/.vscode-server-oss/bin/ade8b90918bbe1738b94fbb60e84509208da567b`.
  Installer preserves actual source package version (1.138.0), rather than
  inheriting 1.135.0 from the compatibility product metadata template.
- Isolated Windows source/output root:
  `%LOCALAPPDATA%\vscode-hidden-client-current`.
  `build-hidden-client-current-windows.ps1` runs through SSH, leaves the old
  accepted installation intact, and writes `build.log`/`build-ready.json`.
  Source archive was generated from canonical commit
  `ade8b90918bbe1738b94fbb60e84509208da567b` (test-only changes on current main).

## Next gates

1. Finish and verify current-Insiders client/server build provenance.
2. Reproduce the native Windows failure on that unmodified production source;
   exercise the local and Linux-remote settings too.
3. Upstream research, diagnosis branch, second research/PR checks, independent
   fix only after red evidence; follow the full inner workflow and matrices.
4. Only then run the new outer freestyle acceptance loop.

Exploratory local r4 passed all three reload/close-reopen cycles on the older
available package; Windows r1/r2 failed on accepted Stable integration. Neither
result substitutes for the current-Insiders gate.

No-move reduction `vscode-hidden-client-windows-no-move-20260906-r1` stopped
with a Windows GUI task timeout during Ctrl+A before terminal creation.
This is a harness/infrastructure failure, not a product result. Retry after
the Windows build has completed to avoid competing desktop/build activity.

Current-source local GUI run:
`~/vscode-hidden-client-current-local-20260906-r1` (debug port 19812).
It passed all three reload/close-reopen cycles with exact client counts.
Linux → Remote SSH current-source run is now
`~/vscode-hidden-client-current-linux-remote-20260906-r1` (port 19812).
It passed all three reload/full-close-reopen cycles with exact client counts.
The actual server process path was verified to contain the matching commit,
and its installed ptyHostMain.js SHA-256 matches the fresh packaged file:
`c200ca1ee3388fb1489a007b0e6427687ec0aa25c1c783c0651be40ff9d25b4e`.
The isolated Linux client uses the existing Remote SSH compatibility product
metadata template, with correct source version/commit, and VSDA. Application
JavaScript remains the fresh unmodified-production-source build.
Windows npm ci completed after 16 minutes; the existing build handle then
continues into packaging. Do not restart that live handle merely because logs
are quiet.
Update: that packaging attempt exited 1 because the Copilot build requires
VSCODE_PUBLISH_COUNTER for Insiders. The build script now sets local counter 1
and supports `-Resume`; the resumed packaging skips npm ci and preserves the
isolated source. Check the resumed process/build-ready marker, not the earlier
failed attempt, before taking the next action.

Comparison branch prepared in the canonical repository:
`test/terminal-hidden-client-integration-current`, worktree
`/home/dev/vscode-test-hidden-client-integration-current`. It merges current
upstream into the accepted 20-fix Insiders integration without conflicts.
This is for an upstream-vs-integration regression comparison, not a new fix.
If the native Windows test passes upstream but fails integration, classify
the failure as downstream rather than claiming an upstream-red regression.
Comparison commit `4b8816e32ad` has been pushed to the ArchSurface build mirror
and is building at `~/src/vscode-hidden-client-integration-work/src` using
`build-hidden-client-integration-linux.sh`; logs are under that root's `logs`.
Dependency reuse is guarded by an empty diff of all manifests/lockfiles versus
the exact same current upstream base. The mirror needed repository-local
`receive.shallowUpdate=true` to accept the preserved shallow source history.
No accepted build or personal profile was replaced.

Windows resumed build remains live: node PID 11880 CPU time increased on
successive probes and `.build/extensions/copilot/dist/extension.js` was written
at 11:32:03 (19,647,132 bytes). Quiet logs alone are not a stalled-build result.
The Copilot packaging task completed at 11:39:34 after 703,916 ms; Windows
continued into extension-media compilation. Do not repeat npm ci or kill it.
The integration bundle initially lacked generated codicon.ttf; the build
entry point now includes upstream `copy-codicons` preparation and supports
resuming with staged dependencies (`VSCODE_REUSE_STAGED_DEPS=1`). The resumed
build logs remain in the same integration root; inspect actual process and
log timestamps because the earlier build.exit still contains the first error
until the new attempt finishes.
Update: integration client/server build completed with exit 0 and both package
identity checks passed at `4b8816e32addd4a9cbd3b43a575c3576e477e001`.
Matching server is staged under `~/.vscode-server-oss-hidden-integration`.
The initial staging command had a mistyped commit suffix; this was corrected
and all three product identities checked before launching any test.
Current integration Linux → Remote SSH run:
`~/vscode-hidden-client-integration-linux-remote-20260906-r1` (port 19812).
This is a comparison/red-gate run, not a production fix or acceptance pass.
Result: this integration run FAILS on the first reload with one rendered
panel terminal and two tmux clients persisting across the 30-second follow-up.
The same current upstream production source passed this exact Linux remote
case. The issue is therefore demonstrated downstream; do not force or claim
an upstream-red result. Selected GUI evidence is in
`evidence/hidden-client-integration-linux-r1`.

Regression-stage upstream research is saved in
`hidden-client-upstream-research.md`; no credible candidate PR was found.
Canonical diagnosis branch/worktree:
`diagnose/terminal-hidden-client-current` /
`/home/dev/vscode-diagnose-hidden-client-current`, logging commit `d3eb5ba2497`.
It logs remote attachment IDs, revived-ID lookup and fallback only.
The remote integration-work source worktree has switched to that diagnosis
branch for a new build. Control client/server packages were moved to
`VSCode-linux-x64-control` and `vscode-reh-linux-x64-control` in the same root.
The next packages produced there are DIAGNOSIS packages, not accepted fixes.
Diagnose with the GUI regression, then do the second research gate before
implementing a fix. Windows upstream packaging remains a live separate job.

### Confirmed live-snapshot duplication (2026-09-06 continuation)

Windows packaging completed successfully after adding the installed SDK
signtool directory to PATH and using the package-only resume. The new current
upstream client passed all three native reload/full-close cycles on Windows
Remote SSH: `~/vscode-hidden-client-current-windows-20260906-r1`. All three
unmodified-production-source GUI controls now pass this reproducer.

Diagnosis commit `1bd1a984952fc119c2c7f428c1a1d15e8e513f6c` fails Linux Remote
SSH in `~/vscode-hidden-client-diagnose-linux-remote-20260906-r2`. Its log proves
saved ID 5 has the same live PID 2416273, workspace and nonce, but revival
still creates ID 6. Attachment succeeds; fallback is not involved. See
`hidden-client-diagnosis.md` and updated mechanism-stage research. No credible
candidate upstream PR was identified. Diagnosis documentation is committed
as `1cef58ce6ce` in the canonical diagnosis branch.

Added a real-shell public-service boundary regression on isolated upstream
branch `test/terminal-revive-live-process-current`, commit `4aec2f9bc5f`, local
worktree `/home/dev/vscode-test-revive-live-process-current`. Unlike the GUI
control, this explicitly supplies the live snapshot generated by our patches.
Do not conflate the two results. The remote integration-work source is now
on this test-only branch; its installed diagnostic server/package is still
the prior diagnostic build. Source transpilation passed in four seconds.
First unit-run attempt had no development Electron binary (exit 127); rerun
with normal test-runner prelaunch to obtain it. Logs:
`~/src/vscode-hidden-client-integration-work/logs/live-revival-test.log`.

No new production fix or Stable backport has been made, and no personal
installation/profile has been replaced. Next: establish the boundary test's
red result, then independent Insiders fix and all remaining master gates.

### Independent fix and integration build (later 2026-09-06)

The real-shell boundary regression was red on unmodified Insiders (PTY 2
allocated rather than keeping live PTY 1). The final isolated test branch is
`test/terminal-revive-live-process-current` at `0119514fbfe`. It hosts the real
PtyService in a child process, mirroring production host lifetime, and waits
for all shell exits. An earlier in-process version hit existing service-owned
subscription/addon disposable bookkeeping in the test tracker; the test does
not disable global tracking or change unrelated production disposal behavior.

Seven safety cases: matching live identity, repeated/concurrent live revival,
missing original process, mismatched PID, nonce, workspace, and empty nonce.
Upstream: 5 passing, 2 failing (the two live reuse cases). Independent fix
`fix/terminal-revive-live-process-current` at `f487eff2255`: all 7 passing.
Logs copied to `evidence/live-process-revival-20260906` in this workspace.
Production change reuses a PTY only with matching positive PID, workspace and
nonempty nonce; otherwise normal revival remains intact.

New candidate integration:
`integration/terminal-restoration-fixes-live-process-current`, commit
`2e6e8d3254163d76dc06ec1b2e00c3c2143cc6b2`, worktree
`/home/dev/vscode-integration-live-process-current`. Contains the prior twenty
fixes plus this independent candidate; diagnosis logging is not merged.
The comprehensive dispatcher now starts with the hidden-client GUI case.

Full integration typecheck passed after running upstream
`node build/npm/electronTypes.ts` to obtain the missing checksum-verified
Electron declarations. Layer check and Linux client/server packaging are
running on ArchSurface in the existing integration build root. The source
there is now the integration candidate, not the isolated test/fix branch.

Windows source archive SHA256:
`67abd461e868ae374a556ab6d1a0d96e6ba1dc09ecf80944d225784378c7c211`.
The staging script preserves the upstream control package and marker, checks
the archive hash and baseline marker, overlays the canonical archive, then
rebuilds core and repackages. Canonical diff proved no deletions or changes to
build tooling, extensions or dependency manifests/lockfiles before reuse.
Windows root remains `%LOCALAPPDATA%/vscode-hidden-client-current`;
upstream control is `VSCode-win32-x64-upstream-control-ade8b90918`.
Build handle 82816 is live; do not restart solely for quiet output.
All GUI and comprehensive gates for this new integration, all Stable gates,
and the next outer freestyle round remain outstanding. Personal setup intact.

Update: integration layer check and Linux desktop/server packaging passed;
both package commits are exactly `2e6e8d3254163d76dc06ec1b2e00c3c2143cc6b2`.
All nine changed source-test files were selected by the focused test glob:
67 tests passed (including the 7 new boundary cases). Logs are copied into
the workspace evidence directory. The matching server is staged in
`~/.vscode-server-oss-live-process-current/.vscode-server-oss/bin/2e6e8d3254163d76dc06ec1b2e00c3c2143cc6b2`.
Linux Remote SSH native GUI run is live at
`~/vscode-live-process-current-linux-remote-20260906-r1`, handle 68145.
Its first reload has retained one tmux client; wait for all cycles before
claiming the focused GUI gate. Windows core bundling completed and packaging
is continuing under handle 82816 (Node PID 13372).

Do not run full three-setting stress suites concurrently without assigning
distinct backend tmux session/port namespaces: their default ports coincide.
The current focused Linux and Windows runners use distinct ports 19812/19813.

The integration Linux Remote SSH GUI run completed successfully: all three
reload and full GUI close/reopen cycles retained one visible panel terminal
and exactly one attached tmux client. The installed ptyHostMain.js SHA256
matches the packaged file:
`3207a72866af21c37d4fdc06d5bbb28d235c271f3d9128a6a5c3ca99993f6e51`.
Local integration GUI run started in
`~/vscode-live-process-current-local-20260906-r1` on port 19812.
Windows package job remains live (PID 13372 CPU time advanced from 126.98 to
165.31 to 269.08 seconds); quiet package logs are not a stopped process.

Update: Windows packaging completed successfully at 12:36:44 CEST. Both its
build-ready marker and raw product commit matched candidate `2e6e8d32541`
before applying Remote SSH compatibility metadata. Matching Windows → Remote
SSH native GUI regression started as handle 57811, with evidence directory
`~/vscode-live-process-current-windows-remote-20260906-r1`, port 19813. It uses
the new Windows binary at `%LOCALAPPDATA%/vscode-hidden-client-current/VSCode-win32-x64/Code - OSS.exe`
and `~/.vscode-server-oss-live-process-current` on ArchSurface (do not use the
older wrapper's hardcoded hidden-current server root).
Local GUI handle is 70894, evidence `~/vscode-live-process-current-local-20260906-r1`.
Once these complete, run the complete comprehensive Insiders suites in all
three settings, sequentially unless ports/session names are isolated. No
Stable backport until those gates pass. All three builds/tests still use the
candidate `2e6e8d3254163d76dc06ec1b2e00c3c2143cc6b2`; no new accepted release yet.

Local focused GUI completed successfully: three reload/full-close cycles,
one panel terminal and one tmux client throughout. Comprehensive local
Insiders matrix started in
`~/vscode-matrix-insiders-local-live-process-20260906-r1`, using the exact
candidate client/server/source and native-first VSIX 0.22.1 (live handle 66224).
Its packaged-server gate has passed and its hidden-client GUI case is running.
The Windows
focused test remains live on its separate port 19813 and has passed its first
reload. Do not start another full matrix with the same default case ports
until the local matrix has completed or stopped.

Update: Windows focused GUI completed successfully (handle 57811 exited 0).
All three settings now pass the hidden-client regression on integration
`2e6e8d3254163d76dc06ec1b2e00c3c2143cc6b2`: local, Linux Remote SSH and Windows
Remote SSH, each with three reload/full-close cycles. Comprehensive local
matrix handle 66224 remains live. Full comprehensive matrices are still
required in all three settings before Stable work.

For the next Linux Remote SSH comprehensive run, invoke the generic dispatcher
with the current candidate binary/launcher/source/server package, explicit
`VSCODE_REMOTE_AUTHORITY=ssh-remote+vscode-patch-agent-self`, self-SSH config,
`VSCODE_REMOTE_SERVER_INSTALL_PATH=$HOME/.vscode-server-oss-live-process-current`,
data dir ending in `/.vscode-server-oss`, and server commit `2e6e8d32541...`.
Do not use the Stable convenience wrapper: it overwrites the server commit
with the older accepted Stable commit. For Windows, the Insiders Windows
wrapper accepts overrides; set `VSCODE_WINDOWS_APP` to the new candidate path,
the same new server root/data dir/commit, and a fresh comprehensive root.

### Stress-oracle strengthening while local r1 finishes

Auditing older native cases found that several final checkpoints only checked
`tmux has-session`, and startup attachment checks used a lower bound. Added
exact final client-count checks to ordinary native cases without delaying
their deliberate crash/move stimulus. These use the existing Python oracle;
its eight self-tests pass, including equal total count with wrong distribution.

The previously optional Save Workspace As + mixed-layout + full-close case
used `$PPID` as a supposedly unique stable identity. Replaced it with three
fixed tmux profiles selected through the native GUI, so each original session
can be checked independently after reload/close. The case now verifies native
Ctrl+Shift+W actually closes the client and is included in the dispatcher.
Seeded-overlap remains explicitly supplementary diagnosis, not a substitute
for the real GUI cases. The dispatcher records harness SHA256s per run.

Canonical test-only harness branch `test/terminal-hidden-tmux-client-current`
now has code commit `c5ff7896006` and documentation commit `267937fa8be`.
Workspace copies are updated and shell syntax/oracle self-tests pass. Do not
overwrite the ArchSurface runnable scripts while local matrix r1 is executing;
it still uses the earlier harness. Let r1 finish, preserve its results, then
copy the strengthened native/dispatcher/oracle files and run a fresh complete
local matrix r2. Subsequent Linux/Windows remote matrices must use the same
strengthened harness. Candidate application code remains `2e6e8d32541` and
requires no rebuild for these test-only improvements. Stable remains gated.

### Strengthened matrix r2 and gated remote coordinator

The local r1 matrix finished successfully. Strengthened local r2 is now live
as ArchSurface PID 2496606, root
`~/vscode-matrix-insiders-local-live-process-20260906-r2`. At 13:10 CEST it
passed packaged-server, hidden-client, and title/process-reattach cases and
started missing-PTY editor-title coverage.

Workspace script `scripts/run-live-process-current-remote-matrices.sh` is
copied to the ArchSurface harness directory and running as tool handle 82705.
It waits for this exact local matrix process, requires the final all-pass
marker and unchanged harness hashes, verifies source/client/server identities
and matching installed ptyHostMain, then runs Linux Remote SSH followed by
Windows Remote SSH. Any failure stops progression; it never backports or
replaces the personal installation. The fresh remote roots are
`~/vscode-matrix-insiders-linux-remote-live-process-20260906-r1` and
`~/vscode-matrix-insiders-windows-remote-live-process-20260906-r1`.
Continue monitoring handle 82705 and authoritative process/results state;
do not start duplicate full suites while this coordinator is live.

Coordinator committed on the canonical test branch as `4f4b9cc492c` (no
production changes). At 13:12 CEST a direct Windows SSH check reconfirmed
`build-ready.json.sourceCommit` and packaged `product.json.commit` both equal
`2e6e8d3254163d76dc06ec1b2e00c3c2143cc6b2`, quality `insider`, version
`1.138.0`. At 13:14 local r2 had passed through the drag-location-race case
and was actively running native hard evolving-layout coverage; local PID
2496606 and waiting coordinator PID 2504290 were both live. Remote tool handle
82705 remains the coordinator monitor. No Stable backport has started.

### Extension-case oracle gap found during r2 audit

Stopped only waiting coordinator PID 2504290 at 13:21 CEST; its handle 82705
is now terminal (exit 255 from the scoped SSH termination). Local r2 PID
2496606 continues undisturbed. Do not treat coordinator exit as a product
failure or restart it against the old harness.

Auditing the Terminal Sessions cases found several early successful exits
before exact client checks, and `wait_for_tmux_clients` accepted a lower bound.
Strengthened the workspace script to freeze the original per-test session
names, assert one client per original session (not merely the right total),
retain the original session working-directory scope through Save Workspace As,
and preserve every settling sample. Added checks to all success paths, and
made exact GUI close/reopen require the native close shortcut to actually
close the client rather than silently falling through to forced cleanup.
Shell syntax and eight shared oracle unit tests pass. The jq identity-set
expression and list-clients session_path format were verified on ArchSurface.

Do not overwrite the active r2 script. After r2 finishes, install this updated
TS harness and run fresh local r3, then remote matrices. Runtime candidate
is unchanged. R2 remains evidence for its original assertions, not proof of
the strengthened TS gate. No new product failure has been observed yet.

TS harness saved on canonical test branch as `d45a65b5b11`; coordinator update
is `ee40cb253df`. Its staged Arch copy is
`terminal-sessions-bidirectional-restart.next.sh`, not the active r2 script.
New continuation handle **3016** runs
`continue-strengthened-live-process-matrices.sh 2496606`: wait for r2 success,
verify its harness has not changed, install staged TS script, run full fresh
local r3, then the two full remote matrices. Any failure stops the chain.
Remote coordinator now accepts `VSCODE_LOCAL_MATRIX_ROOT` and defaults to r3.
At 13:25 CEST r2 had passed both panel-name cases and was running native Save
Workspace As. Old handle82705 is terminal; monitor3016 going forward. Stable
and freestyle gates remain pending.

### r2 close/reopen failure — acceptance paused

At 13:28 r2 failed `native-save-workspace-mixed-close-reopen`: expected two
panel terminals and one editor, observed one panel terminal/no editor. The
coordinator handle3016 correctly exited1; neither local r3 nor remote matrices
started. Preserve the r2 profile and artifacts. All earlier r2 cases passed,
but this does not establish full acceptance.

Evidence of a harness readiness gap: `mixed-after-reload-ui.txt` is blank,
while `wait_for` on local Linux accepted the old SQLite topology. Renderer log
records reload at13:27:29.158, lifecycle phase3 at13:27:33.598, and GUI close
at13:27:33.605. This is a rapid close during startup, not a verified settled
window close. It may also expose a genuine separate rapid-reload-close defect;
do not dismiss it or proceed to Stable until classified and covered.

Workspace native harness now requires both stored topology and visible GUI
topology in `wait_for`. The old Arch script remains unchanged to preserve the
original reproduction. Updated runnable copy has suffix `.readycheck.sh`.
Focused settled-close rerun is in
`~/vscode-native-save-close-readycheck-20260906-r1`, port19519, candidate2e6.
Next: inspect that result, reproduce/minimize the rapid-close sequence on an
isolated regression branch if it remains a product anomaly, then resume the
complete matrices with both the native-readiness and TS-oracle improvements.

Settled-close readycheck handle65173 completed PASS: mixed layout and all
three original tmux sessions survived Save Workspace As, Reload Window and
GUI close/reopen with the visible-readiness check. The blank-GUI readiness
gap is therefore confirmed, but rapid-close behavior still needs classification.

Created independent upstream-based branch
`test/terminal-reload-close-during-startup`, worktree
`/home/dev/vscode-test-reload-close-current`, commit `4892a2125fb`, directly
based on1512 with test-only changes. It probes three native panel terminals,
reload, immediate native GUI close of the new renderer, and reopen; no
Terminal Sessions and no forced cleanup between close/reopen. This reduction
omits Save Workspace As and editor placement to distinguish the timing issue
from earlier defects. A red upstream result is not yet established.

Current live handle **98388** runs this probe on the vanilla1512 production
control package (test-only build ade8), root
`~/vscode-native-rapid-close-upstream-20260906-r1`, port19520. The remote runner
is `native-tmux-bidirectional-restart.rapid-close.sh`; main Arch native script
remains the historical r2 version. Monitor98388; both matrix coordinators
82705/3016 are terminal. No matrices/backports are running in the background.

Rapid-close upstream r1/handle98388 ended HARNESS FAIL: Ctrl+Shift+W was
ignored before keybindings loaded. Changed the probe to native WM Alt+F4 and
normalized X11 function-key aliases (branch now02c4e58cb18). Upstream r2,
handle91245, closed and reopened but then exited1 without a final assertion
message; this is not yet a classified product red. A traced fresh r3 is now
running, with log `~/vscode-native-rapid-close-upstream-20260906-r3-trace.log`.
Inspect its exact exit point before classifying or moving to diagnosis.

Traced upstream r3/handle26942 showed a harness exit at
`reveal_panel_if_hidden`: the CDP query produced no usable page, and `set -e`
aborted before any terminal assertion. Removed that unnecessary panel-toggle
probe (the original test panel is already visible), and now require the exact
scoped original desktop PID to finish normal GUI shutdown before reopening.
No forced termination was added. The minimal probe currently refuses external
Windows launch until an equivalent Windows process-exit observer is supplied;
it is not yet part of the accepted matrix.

Branch `test/terminal-reload-close-during-startup` is now `35d36059c26`.
Current live handle **53954** is upstream rapid-close r4, with trace
`~/vscode-native-rapid-close-upstream-20260906-r4-trace.log`. Earlier handles
98388/91245/26942 are terminal. No product red has been established yet;
do not call these harness errors VS Code regressions.

Upstream r4/handle53954 completed a genuine topology red: both stored and
visible state had one panel terminal instead of three. Screenshot captured
and visually inspected; original desktop exit was verified and no force kill
occurred between GUI close/reopen. See `rapid-reload-close-regression.md` for
the full minimized sequence and first upstream issue/PR research gate.
No credible candidate PR for this exact scenario was found; nearby188191 is
already merged in the failing base,307472 requires multiple open windows,
and312482 adds opt-in daemon terminals rather than fixing this normal path.

Current live handle **94580** runs the same rapid-close probe on integration
2e6, root `~/vscode-native-rapid-close-integration-20260906-r1`, port19520.
Determine whether this still requires a new fix or is already covered by the
integration before proceeding. All matrices remain stopped; Stable is gated.

Integration rapid-close r1/handle94580 completed PASS: all three visible panel
terminals and exactly three tmux clients survived native close during reload,
normal desktop exit, and reopen. Thus the minimized upstream defect is already
covered by current integration2e6; do not add a new production fix/count merely
because the new probe is red upstream. Preserve it as additional coverage and
check its relationship to existing shutdown/topology fixes. Also finish
classifying the original mixed SaveAs early-close case without forced cleanup.
No test/build/coordinator remains live at this checkpoint. Next action is
coverage/diagnosis and resuming the strengthened matrices, not polling94580.

### Strengthened matrix resumed after rapid-close classification

Mixed SaveAs + editor placement + three distinct tmux sessions + rapid GUI
close also passes integration2e6, root
`~/vscode-native-rapid-close-mixed-integration-20260906-r1`, handle31396 exit0.
No additional production fix is justified by these probes. Both variants are
now included in the comprehensive dispatcher (ports19520/19521).

Updated native and TS topology waits now require visible GUI state, not only
stored topology. TS cases also check frozen original session identities and
exact one-client-per-session counts. Full local r3 is live as handle **37138**,
Arch PID2584248, root `~/vscode-matrix-insiders-local-live-process-20260906-r3`.
It started with a passing packaged-server gate. Do not overwrite its scripts.

Added read-only Windows process observer (capture scoped PID+creation time,
wait for its exit without signalling it) and native Alt+F4 support. Windows
native launches now explicitly disable both Terminal Sessions extension IDs
without changing the configured tmux profiles. The Windows launcher changes
do not affect the running Linux local matrix.

A separate focused Windows rapid-close run is starting on port19522 in
`~/vscode-native-rapid-close-windows-integration-20260906-r1`; it uses the same
candidate Windows client/server and validates the new Windows observer before
the full remote suites. Its namespace/GUI is separate from local r3. No remote
full-matrix coordinator has been restarted yet; start it only after verifying
these new hooks. Runtime candidate remains2e6; Stable work has not started.

Canonical strengthened harness commit is `f3705a7d0d4`. Focused Windows
rapid-close handle1606 completed exit0 in
`~/vscode-native-rapid-close-windows-integration-20260906-r1`. Its process
observer confirmed original desktop exit and all three terminals returned.
Direct Windows `launch-request.json` inspection confirms both Terminal
Sessions IDs are explicitly disabled for this native case, with the correct
candidate executable and SSH workspace path.

Current live handles:

- **37138**: full local r3, PID2584248, passed hidden-client/title reattach
  and running missing-PTY editor-title at13:59 CEST.
- **15943**: focused Windows mixed SaveAs rapid-close variant, root
  `~/vscode-native-rapid-close-mixed-windows-integration-20260906-r1`, port19522.
- **51134**: restarted sequential remote coordinator, waiting for local r3
  complete pass and unchanged harness hashes, then Linux Remote SSH and
  Windows Remote SSH full matrices. Do not duplicate those suites.

The Windows wrapper now supports explicit focused-native mode without running
the whole dispatcher. Old handles1606/31396 and prior coordinators are terminal.
No Stable backport yet. Keep monitoring all three live handles and stop queued
progress if a genuine new failure appears.

### Windows mixed rapid-close fails; all acceptance progression stopped

Windows mixed rapid-close handle15943 ended exit1: after reopening the two
panel terminals returned but the editor terminal was absent. Failed UI shows
the correct `rapid-close-mixed` SSH workspace and the named a/b panel tabs.
Original desktop process exit had been observed. This is unresolved; do not
carry over the local mixed pass as a Windows pass or proceed to Stable.

Authoritative state rechecked at14:57 CEST (old tool handles expired):
local full r3 completed **all cases PASS**, including both rapid-close variants.
The queued Linux Remote SSH full matrix ran through all earlier cases, then
stopped at `native-reload-close-during-startup` with HARNESS FAIL expected one
scoped desktop process. No Windows full matrix started and no coordinator is
still running. Local evidence remains valid for its recorded harness.

Windows profile logs and workspaceStorage were copied before reuse into
`evidence/rapid-close-mixed-windows-20260906-r1` in the workspace; copy handle
21886 completed successfully. These are isolated test-profile artifacts.

Added Linux read-only process observer resolving `/proc/PID/exe`, matching
the exact user-data argument, and checking process start time to reject PID
reuse. Four unit tests pass (alias matching, ambiguous identity rejection,
wait without kill, PID-reuse guard). Its real Linux SSH check is now starting,
alongside a separate-GUI upstream Windows mixed comparison using matched
vanilla ade8 desktop/server. No production edits or Stable work started.

### 2026-09-06 15:26 CEST: reduced editor failure confirmed on both builds

The no-Save-As Windows variant (initial saved workspace file, three native
tmux terminals, move third to editor, reload, native Alt+F4, verified desktop
exit, reopen) is red on both vanilla ade8 and integration2e6. Both restore
two panel terminals but no editor. Upstream root:
`~/vscode-native-rapid-close-editor-windows-upstream-20260906-r1`.
Integration root: `~/vscode-native-rapid-close-editor-windows-integration-20260906-r1`,
tool95166 ended1. Logs and workspaceStorage for each were copied to the
correspondingly named workspace evidence directory before reusing the VM.
Copy97080 completed exit0. This remains an acceptance blocker, not a pass.

Independent regression branch `test/terminal-reload-close-during-startup`
now contains the reduced fixture and Linux observer at `a6e0efb7398`.
Linux observer also handles Electron's flattened single-argument cmdline;
all six selftests pass, and real Linux Remote plain rapid-close r3 passed.
Linux Remote mixed rapid-close is currently live as tool19530, root
`~/vscode-native-rapid-close-mixed-linux-remote-integration-20260906-r1`.

Logging-only diagnosis branch
`diagnose/terminal-editor-close-during-startup-current` at
`603419dddec9425f311725e8efc8262cb1ad67c9` records terminal serializer eligibility,
deserialization and editorPart saveState. Pending remote attachment is only
a hypothesis until logging proves it. A scoped Windows core rebuild is live
as tool88832. Original integration package is preserved as
`VSCode-win32-x64-integration-control-2e6e8d3254`, alongside the older vanilla
control. The unchanged integration server is aliased under diagnostic commit
603419 for this logging probe; this is diagnosis evidence, not a matching
packaged acceptance matrix. No personal build/profile or Stable source changed.

Additional regression-stage upstream research is recorded in
`rapid-reload-close-regression.md`; neither PR96820 nor PR331860 claims to fix
ordinary rapid GUI-close loss. Repeat research after diagnosis.

### 2026-09-06 15:40 CEST: diagnostic replay connected and creating terminals

Linux Remote mixed tool19530 completed PASS. Regression branch is now
`69bfae1cc5a`; shared comprehensive harness branch is `11253d014c9`, adding
the already-saved-workspace editor case at port19524 and hashing the Linux
desktop observer. Screenshot capture is now automatic before the rapid reload
and on topology failure. No full suite has been rerun with these latest changes.

Windows diagnostic build88832 completed exit0 at15:32:54, source603419.
Diagnosis branch later added documentation only at804180c7d03. Setup attempts
r1/r2 do not constitute regression runs: fresh packaging omitted the established
official product/VSDA configuration, then a server commit alias was rejected by
the version handshake. Both failed before terminal creation and were stopped.
The stage script now reapplies the existing product configuration. A separate
server root `~/.vscode-server-oss-editor-startup-diagnosis` contains a copy of
the unchanged integration backend with diagnostic commit metadata (603419).
The backend bytes retain SHA2563207a72866af21c37d4fdc06d5bbb28d235c271f3d9128a6a5c3ca99993f6e51.
This is an explicitly incremental logging probe, not a release acceptance build.

Actual connected GUI replay r3 is live as **17092**, root
`~/vscode-native-rapid-close-editor-windows-diagnosis-20260906-r3`.
Read-only console observer **98156** writes the sibling `-console.jsonl`;
console warnings are not present in renderer.log, so this event capture is
required. Older read-only observers40978/29937 expire automatically after600s;
their output spans setup attempts and is not the canonical r3 trace.
No product cause has yet been claimed, and no independent fix has started.

### 2026-09-06 15:57 CEST: cause proven, independent fix green, integration builds live

Diagnostic GUI r3/tool17092 finished red: two panel terminals returned, editor
missing. Before/after PNGs were visually inspected. Console trace proves that
saved editor7 is deserialized into instance1, then serialized during shutdown
with shouldPersistfalse and no persistentProcessId, although attachId7 remains
and isDisposedfalse. EditorGroupModel omits it. Evidence is fully copied to
`evidence/editor-startup-close-diagnosis-r3`. See
`editor-startup-close-diagnosis.md` for code path and second upstream search.
PR168887 fixes an attached-editor disposal ordering bug, not this pending
initial-attachment interval; its merged code is already in our red base.

Independent regression `test/terminal-reload-close-during-startup` at
a6a88cd91e2 adds terminalEditorStartupClose.test.ts. Its source test is red on
unmodified Insiders (tool65173 and repeated69923), log on ArchSurface
`~/vscode-native-editor-startup-close-source-red.log`.
Independent fix `fix/terminal-editor-pending-attachment-current` at
84cb29c2f55 is directly based on1512, with no other production fixes. It retains
the original serialized editor only while initial attachment is pending and
drops it after processReady. Disposed/detached/transient inputs are excluded.
Seven behavior tests plus the runner cleanliness check passed at08b177151d7;
the later84cb change limits lookup to cached inputs and passed integrated tests.

New unaccepted Insiders integration:
`integration/terminal-restoration-fixes-pending-editor-current`
**4e2d5516a9437cbff53d44e93d40d78101abfa85**.
Canonical worktree `/home/dev/vscode-integration-pending-editor-current`.
The title-restoration merge is preserved; its test fixture now supplies the
real processReady contract. All74 changed-source tests passed (tool16896),
TypeScript and layer checks passed (tool42756). The new full GUI gate has
NOT run yet. No Stable backport of fixes21/this pending-editor fix exists yet.

Live builds, verified started after source gates:

- **34723**: Arch desktop/server build at
  `~/src/vscode-hidden-client-integration-work`, source detached4e2d.
  Reused identical staged dependencies, heap6GiB, no other heavy Arch build.
  Prior2e6 packages preserved as `VSCode-linux-x64-control-2e6e8d3254` and
  `vscode-reh-linux-x64-control-2e6e8d3254` within that root. Logs under logs/.
- **6166**: upload and Windows build via
  `stage-pending-editor-windows-candidate.ps1`. Full canonical archive hash
  7761ba8e780dceec4c6ab8c9abe3c0d24331a1c43facd6a4b4d2dff4ad1cf072.
  Preserves diagnostic603419 app; rebuilds core, packages, reapplies the
  established official product/VSDA configuration for commit4e2d. Same isolated
  `%LOCALAPPDATA%/vscode-hidden-client-current` build root.

Arch upstream-control *source* worktree was temporarily advanced to the
independent source test/fix to run unit tests, now detached08b177; its packaged
vanilla GUI control remainsade8. Do not confuse source identity with that
preserved package. Its `.build/electron` is a symlink to the integration's
downloaded Electron runtime, not the integration application source.

Next: verify both builds, stage a real matching4e2d remote server in a new
isolated server root, sync latest canonical harnesses to the Arch runnable
folder (main native script still predates initial-file fixture; staged
`.initial-workspace` variants have it), then focused GUI and full three-setting
Insiders matrices. Windows test profile still points at diagnostic root;
override it for candidate runs. All Stable and outer freestyle gates remain.
Canonical main worktree's unrelated user deletion is untouched. No personal
installation/profile was replaced. Do not mark the goal complete.

### 2026-09-06 16:09 CEST: both Linux focused GUIs pass; task-policy guard added

Initial candidate4e2d desktop/server build34723 passed and its real matching
server was installed in `~/.vscode-server-oss-pending-editor-current`.
Established product metadata/VSDA setup applied to the Linux client as well.
Linux Remote focused GUI7446 passed in
`~/vscode-pending-editor-linux-remote-focused-20260906-r1`; local GUI30070
passed in `~/vscode-pending-editor-local-focused-20260906-r1`.
Windows4e2d build6166 completed exit0, including product/VSDA finalization,
but no Windows GUI run of4e2d has started. No full matrices started.

During negative-case review, a new unit check proved the initial candidate
overrode disabled task reconnection while waiting for attachment. This is a
regression introduced by the candidate fix, not a newly counted upstream bug.
Test-only fix-branch commit9ef7e0fec7c is red (81899, log
`~/vscode-pending-editor-task-policy-red.log`); one-line guard at e023308edc0
is green (15573, 9 total checks), log `~/vscode-pending-editor-task-policy-fix.log`.

Current independent fix: `fix/terminal-editor-pending-attachment-current`
**e023308edc0**. Current unaccepted integration:
**5c600f8a6f101337444d519286c0e064b7c68422**, same pending-editor integration
branch/worktree. Arch integration source is detached5c600; existing packaged
clients/server remain4e2d until rebuilt. Do not conflate those identities.

Live now: **2044** reruns all changed-source tests on5c600, and **87920** runs
TypeScript then layer checks. Archive8620 completed: canonical full source
`evidence/pending-editor-guard-integration-source.tar.gz`, SHA256
7236a2d2d539834786f61c00d5093b2e11f4c0a62fd89cc80dfa3743dcdc753c.
`stage-pending-editor-windows-candidate.ps1` now stages5c600 from4e2d, with
archive hash verification and a separate4e2d backup. It has NOT been uploaded
or run in this revision yet. After source gates, rebuild both OS clients and
server for5c600, then run the matching GUI matrices. Prior4e2d focused passes
are not final5c600 acceptance evidence.

Harness follow-up before comprehensive acceptance: the r3 diagnostic setup
screenshot shows leftover command-palette query text in the shell despite the
correct eventual names and topology. This does not explain the proven serializer
failure, but palette input focus/retries need tightening so stray input is not
silently tolerated. Also retain final success screenshots, not only setup and
failure screenshots. Make these test-only changes on the shared harness branch
and preserve their checksums separately from runtime build identities.

Update: corrected integration5c600 passed all75 changed-source tests and both
TypeScript/layer checks. Both packaging jobs have now been launched for5c600:
one Arch desktop/server build and one Windows core rebuild/package/finalize.
Prior4e2d Linux artifacts are preserved with `-control-4e2d5516a9` suffixes.
Arch build handle **76148**; Windows build/upload handle **92152**. No full
GUI suite or freestyle round is running yet. Previous builds34723/6166 and
source-check handles2044/87920 have finished; do not poll or restart them.

### 2026-09-06: resumed candidate GUI gates and verified completed packaging

Revalidated actual processes after continuation rather than relying on expired
tool handles. Arch packaging completed; current Windows packaging completed at
16:22:28 CEST. Windows `build-ready.json` and packaged `product.json` both name
`5c600f8a6f101337444d519286c0e064b7c68422`; product quality is insider.

The current local focused GUI run in
`~/vscode-pending-editor-guard-local-focused-20260906-r1` records PASS for all
three native terminals after reload and immediate GUI close/reopen. Before and
after screenshots and per-session client-count evidence are retained there.

Shared harness branch `test/terminal-hidden-tmux-client-current` is now
`4f819d5602579239faea55eae610ea30bbf86837`. It adds atomic native palette
input replacement, a console-free Windows input worker with no one-minute
scheduled-task cutoff, three input-order unit checks, and final success
screenshots. These are harness changes, not a different runtime candidate.

Running focused GUI checks (not comprehensive acceptance yet):

- Linux Remote SSH: handle97041,
  `~/vscode-pending-editor-guard-linux-remote-focused-20260906-r1`.
- Windows Remote SSH: handle13672,
  `~/vscode-pending-editor-guard-windows-focused-20260906-r1`.

Both use candidate5c600 and the matching server under
`~/.vscode-server-oss-pending-editor-current`. All full matrices, Stable
backports of the two newest fixes, and outer freestyle acceptance remain
outstanding. No personal profile or installation has been replaced.

Update: focused Linux Remote97041 and Windows Remote13672 both completed
exit0. Final screenshots in all three focused evidence roots were visually
inspected: one editor terminal, two panel terminals, clean visible shell
prompts. The Windows input worker PID27148 stayed alive beyond its former
one-minute cutoff during this run. Shared harness4f819 was pushed to the
Arch build/test mirror (not GitHub).

Full local comprehensive suite is running as handle47049 in
`~/vscode-pending-editor-guard-local-matrix-20260906-r1`; packaged-server
check passed. Full Windows comprehensive suite has also been launched in
`~/vscode-pending-editor-guard-windows-matrix-20260906-r1`. These run on
different physical GUIs. The full Linux Remote matrix must follow the local
matrix because they share the Arch X11 desktop. No full-matrix pass is claimed.

Correction: full matrices cannot run concurrently even on different GUIs.
Local47049 failed its first GUI case when the Windows launcher reclaimed the
same19518 loopback port (`windows-vm-launch.sh` uses `fuser -k`). The local
topology changed from panel1 to panel0 during that overlapping launch.
Windows27767 was stopped; neither r1 matrix is valid product evidence.
Both roots are preserved. The prior focused runs used different ports and
finished before this conflict; their evidence remains valid.

Added a shared nonblocking matrix lock before any setup/cleanup in harness
commit `db7543aedb1`. Bash syntax and a held-lock refusal test pass. Synced the
dispatcher to ArchSurface and documented sequential matrices in AGENT.md.
Scoped Windows teardown completed with the current VM account. A fresh local
matrix r2 is now running; Windows and Linux Remote matrices must wait for it.

Active local r2 handle: **8331** (Arch dispatcher PID2809990). The packaged
server gate passed; hidden-client GUI cycles are progressing. New lock commit
db7543aedb1 is also retained in the Arch mirror. Source validation logs (75
passing tests, TypeScript, layer checks) are copied into workspace
`evidence/pending-editor-guard-source-validation/`. Do not resume the cancelled
r1 Windows or local matrices or count their results toward acceptance.

Local r2 has now passed `native-hidden-tmux-client` through all three reload
and GUI close/reopen cycles, and started `native-title-process-reattach`.
Focused artifacts from all three settings were copied to workspace
`evidence/pending-editor-guard-focused/{local,linux-remote,windows-remote}`.

Follow-up harness commit `4bb497c277c` closes the lock descriptor in each
child case so surviving PTYs/SSH helpers cannot retain the dispatcher's lock.
Syntax validation passes. It is committed locally but intentionally NOT yet
copied over the live Arch dispatcher file; sync after r2 finishes. Runtime
candidate remains5c600. Current r2 runs harnessdb754, whose assertion logic is
identical; inspect any remaining lock owners after its exit before starting
the next sequential matrix. Do not delete/recreate a lock file to bypass owners.

Local r2 progress at 16:41 CEST: packaged-server, hidden-client, title-process
reattach, missing-PTY editor title, overlapping revival, post-revival move,
drag-location race, hard evolving topology, graceful evolving topology, and
the first mixed-ID repetition all passed. Second mixed repetition is running
under the same live handle8331. No new product defect found in this valid run
so far; all remaining matrix/backport/freestyle gates remain required.

### Local r2 stopped: late panel-layout anomaly needs classification

All three mixed-ID repetitions and Terminal Sessions hard-evolving passed.
The graceful-evolving script reported PASS, but its final snapshot explicitly
says `panel=none editor=1,2,4` after expecting `panel=3 editor=1,2,4`.
Its last topology assertion preceded a three-sample tmux client wait and its
final snapshot was logged without asserting topology again. Direct inspection
after case shutdown finds no `terminal.integrated.layoutInfo` key. This is
not accepted as a pass; current evidence cannot yet distinguish a product
failure from a storage-observation/harness problem.

Stopped dispatcher2809990 and current next-case child2844833. No further
matrix or backport may proceed until this discrepancy is classified.
Artifacts and closed-profile workspace databases are preserved locally in
`evidence/ts-graceful-panel-anomaly-r2/`; original complete profile remains
on Arch under the r2 `terminal-sessions-graceful-evolving-state` directory.
Next: test-only isolated branch for late topology observation, reproduce
with GUI snapshots after the tmux settle interval, then reduce without
Terminal Sessions if this is a genuine product failure. No new defect number
or diagnosis is claimed yet.

Created canonical test-only branch `test/terminal-late-panel-layout-loss-current`
at `50be5177156`, inheriting only regression harness commits (no production
changes) over unmodified Insiders1512. It adds ten seconds of GUI/storage
topology assertions after each tmux settle wait, and success/failure screenshots.
Focused replay of the same candidate5c600 with modified TS0.22.1 is running
as handle **67350**, root `~/vscode-late-panel-topology-local-20260906-r1`,
port19507. This is still classification of an integration anomaly, not an
extension-independent VS Code regression or a proven upstream defect.

Focused strengthened replay67350 completed green in all three rounds; its
final saved SQLite layout still contains panel3. Second fresh replay is live
as **75472**, root `~/vscode-late-panel-topology-local-20260906-r2`.
Do not treat the first green replay as resolving the earlier inconsistency.
Inspection found the local backend intentionally consumes/removes a saved
layout during revival, then stores fresh layouts asynchronously. The old
failure's PTY log shows panel3 layouts submitted through16:46:49.156, while
the final SQLite snapshot lacks the key. This is a hypothesis lead only;
no logging diagnosis or production fix has been made. Full matrices remain
paused pending classification and a reliable reproducer.

Second strengthened TS replay75472 also passed. Found an important legacy
harness limitation: its `graceful` cleanup signals launch_pid then can hard-kill
the actual desktop. The anomalous final main.log contains no normal shutdown
trace. Do not describe that run as a proven GUI-graceful defect.

Test branch now `bdceef8c21b`: optional repeated mixed native restarts with
post-settle GUI/storage sampling. An extension-free classification probe is
running on candidate5c600 in
`~/vscode-native-late-panel-topology-local-20260906-r1`, port19505, three
cycles. This remains exploratory: no upstream-red claim or fix yet.

Extension-free probe **4393** completed green through three mixed restarts
and all late topology samples. Two TS legacy-lifecycle replays also passed;
the original missing stored panel key remains unexplained, so acceptance has
not resumed.

Test-only branch advanced to `bd18890d231`: TS comprehensive restart stimuli
now use native Alt+F4 plus the existing exact-process observer, with no forced
fallback. Cleanup is separate. This correction currently covers the three
evolving TS restart steps; other legacy graceful cases still need the same
lifecycle audit before full acceptance. No production changes.
First genuine GUI-graceful TS replay is running in
`~/vscode-late-panel-topology-gui-local-20260906-r1`, port19507, with the same
candidate5c600 and TS0.22.1. Native4393 has finished; no other GUI test runs
concurrently.

Lifecycle audit changes committed as test-only `ff11b83b618`: native evolving
and mixed restart stimuli, saved-workspace restart, TS panel-name and saved-
workspace cases now dispatch graceful mode to native close plus exact-process
wait. Explicit GUI close/reopen cases no longer force cleanup between close
and reopen. The new helper is included in matrix checksums. Forced cleanup
remains for setup/failure/final teardown and explicitly hard-restart cases.
These latest changes have NOT been synced over the still-running Arch TS
replay; its loaded bd188 helper has already verified all three normal desktop
exits. Live handle **33693**, final restored round currently settling.

Update: GUI-graceful replay33693 completed PASS including the final ten-second
topology checks. Synced ff11 harness files to Arch only after it finished.
Next probe is ten extension-free **hard** restart cycles in
`~/vscode-native-late-panel-topology-hard-local-20260906-r1` (port19505), to
cover the lifecycle that the legacy helper actually exercised. It runs the
same candidate5c600. Full acceptance remains paused pending classification.

Ten-cycle native hard-restart probe **47629** passed (all panel/editor and
late-layout samples). Latest test-only branch is `c093e94265a`, mirrored to
Arch. Added optional final-round-only late sampling so the earlier two rounds
retain the original timing; default strengthened coverage remains unchanged.
A closer four-session TS hard-restart replay now runs in
`~/vscode-late-panel-topology-final-only-hard-local-20260906-r1`, port19507,
with `VSCODE_LATE_TOPOLOGY_FINAL_ONLY=1`. Original anomalous final-start logs
are now copied under `evidence/ts-graceful-panel-anomaly-r2/20260906T164630`.
No source fix, Stable backport, full-matrix acceptance, or freestyle pass has
been claimed for this unresolved discrepancy.

Closer four-session final-only replay5794 passed. After preserving the original
workspace DB and logs, reopened the original anomalous profile with its same
workspace and extension. GUI screenshot confirms three editor terminals and
an empty terminal panel; the missing disk key therefore has a visible next-
open consequence in that preserved profile. Screenshot saved as
`evidence/ts-graceful-panel-anomaly-r2/original-profile-reopened.png`.
Original profile is currently open on Arch port19507; no automated suite is
running. This is not yet a reliable fresh-profile reproducer or upstream-red
regression. Do not silently count the earlier graceful case as passing.

Source regression **70981** is now RED on unmodified Insiders production code
(test-only commitb1eec): delaying an old layout-consumption RPC, persisting a
new layout, and completing the old RPC deletes the new value. Failure is the
intended null-versus-new-layout assertion, not test setup. Copied full log to
`evidence/ts-graceful-panel-anomaly-r2/source-layout-consumption-red.log`.
Regression-stage upstream research is documented in
`local-layout-consumption-regression.md` and canonical test branch6f26e9f0d58.
No credible exact candidate PR was found. Historical117496 is already an
ancestor of the red base;187282 has a distinct documented mechanism.

Created `diagnose/local-terminal-layout-consumption-current` from candidate
integration5c600, with the source test and request/publication/removal logging.
It logs layout IDs/state only, not shell environments or arguments. Runtime
link to the original GUI loss is still UNPROVEN. Next: validate diagnostic
build and collect a fresh GUI trace, then the second upstream-research gate.
Do not implement a production fix or backport before that diagnosis gate.

Diagnosis branch head **8ffbb3e4ba4** is pushed to the Arch mirror. Original
investigation profile was closed via Alt+F4 and exact-process wait54120 (pass).
`scripts/build-local-layout-diagnosis.sh` preserves the5c600 desktop package,
checks unchanged dependencies/build/extension sources, then rebuilds core and
packages only the diagnostic Linux client with heap6GiB. Matching remote
server remains5c600 because this is a local-backend diagnosis, not a remote
acceptance build. No parallel heavy build is running. Build has been launched;
inspect `~/vscode-local-layout-diagnosis-build.log` before any retry.

Diagnostic desktop build completed successfully at 17:23:35 CEST, identifying
`8ffbb3e4ba4ba4a51318e4be0571ff7d153d1fb5`, quality `insider`. Cgroup reports
zero OOM/kill events. The fresh local GUI replay is running as tool session
79072 in `~/vscode-local-layout-consumption-diagnosis-20260906-r2`, port19507,
with hard restarts and final-only late topology sampling. First two rounds
preserved expected placement; their consumption traces show matching old and
current values, not the hypothesized overwrite. No causal claim yet. Initial
r1 used the nonexistent `code` binary path; its harness was stopped and r2
uses verified `code-oss`. Do not count r1 as a product result.

The four graceful-close helper unit cases passed again locally (ordering and
capture/input/wait failure propagation). No full acceptance claim follows from
these supplemental harness checks. Linux → Remote SSH remains user-disabled;
local and Windows → Remote SSH gates and Windows freestyle remain required.

Replay79072 completed PASS through all three hard restarts and final late
sampling. Final screenshot was copied to
`evidence/local-layout-consumption-diagnosis-r2/` and visually inspected:
panel #1, editor #2/#3/#4, four tmux sessions. Captured consumption events had
equal consumed/current values, so this replay does not link the source race
to the original loss. The preserved anomalous profile remains unresolved.

Source-test typechecking exposed a fixture-only factory cast error; replaced
it with the standard mock helper and explicit service brand in test-only
branch `2a47c91ecd6`. Third typecheck is running as session4883, log
`~/vscode-layout-consumption-test-typecheck-r3.log`. Diagnostic source branch
also carries the mock correction plus source-test event logging. No production
fix has been implemented for this layout-consumption investigation.

Typecheck4883 passed. Corrected source regression23358 remains RED at the
intended assertion on upstream production code. Diagnostic source run86379
has exactly the intended failure with event sequence attached to the assertion
(initial diagnostic console logging triggered the test framework's unexpected-
console hook and was corrected). Canonical diagnostic head is90704802129;
Arch source-test worktree is detached there, with freshly transpiled diagnostic
local backend and test. Do not mistake this diagnostic output for upstream.

Normal GUI-close diagnostic replay58538 completed PASS through three evolving
restarts, with original-process normal exits verified each time. Final GUI
screenshot inspected: panel #1 and editor #2/#3/#4. Workspace evidence is
`evidence/local-layout-consumption-diagnosis-gui-r1/`. No test/build remains
running at this checkpoint. Next investigation: establish whether real proxy
ordering can produce the source mock's reordered completions, and explain the
original missing disk layout without assuming this is its cause. The current
source hypothesis, additional search and transport caveat are documented in
`local-layout-consumption-regression.md`; no fix/backport/acceptance claim.

Next diagnostic run now active: comprehensive **local GUI** suite with
packaged logging-only desktop8ffbb, root
`~/vscode-local-layout-diagnosis-matrix-20260906-r1`, tool session72098,
log `~/vscode-local-layout-diagnosis-matrix-r1.log`. The shared matrix lock was
acquired; no overlapping GUI suite/build was started. This is a broader
reproduction attempt, not acceptance: packaged-server gate was not requested,
and the desktop contains diagnosis instrumentation. Poll this exact session
and its results/process before retrying or launching another GUI matrix.

Diagnostic matrix72098 remains live (dispatcher2918644), with hidden-client,
title reattachment and missing-PTY editor title passed so far. Prepared but
NOT built: diagnostic head071c0e89ba8 adds RPC route labels and main-process
storage update-start/update-complete logging restricted to the layout key.
It is pushed to the Arch mirror. The running matrix still uses8ffbb and is
unaffected. Build helper now accepts explicit previous/diagnostic commits and
retains a commit-specific backup; bash syntax check passes. Arch disk has
170GB free, and the running GUI suite used about3.7GB cgroup memory.

Original trace ordering weakens the reordered-RPC hypothesis: PTY layout
consumption request/response at16:46:42.712, local reconnection log at44.903,
then newer layout writes at45.932–49.156. The original final result file was
written at50.681. Since consumption completes before reconnection, it cannot
by itself explain deletion of these subsequent writes. Investigate renderer
and main storage publication/flush rather than treating the mocked interleave
as the established cause. The original legacy teardown was not a verified
normal GUI close. No new logical fix has been accepted for this anomaly.

Harness audit found an independent false-pass mechanism: Bash glob `[0-9]*`
also matches comma-separated extra terminal IDs. New test-only commitfa223fa
reproduces acceptance of two panel terminals when one is required. Commit
`c892448ca8d` replaces count-pattern checks with anchored numeric regexes in
native/TS wait and late-sampling gates, adds `layout-matches.sh` to matrix
fingerprints, and passes nine matcher unit cases. Branch pushed to Arch mirror;
workspace scripts and canonical test branch agree. **Not yet copied to Arch's
runnable harness directory**, because matrix72098 is still live using its
original scripts. Sync the helper and all changed callers together after it
finishes. Future acceptance matrices must use the corrected matcher. Current
diagnostic run has passed seven cases through native-hard-evolving, and is
running native-graceful-evolving. This is a harness correction, not another
accepted VS Code defect or production fix.

Diagnostic matrix72098 is still live and has passed native-graceful-evolving
and the first hard mixed-layout repetition; second repetition running. Further
GitHub REST search `repo:microsoft/vscode whenFlushed` returned only PR311317
(application-shared storage scope); `is:pr storage flush terminal` returned
five unrelated agent/webview/chat results. No exact storage-flush candidate
PR was identified. Do not treat this search as a diagnosis of the original
failure. The new logging build and exact-count harness remain prepared, not
deployed over the running test.

Matrix72098 now passed all three mixed-ID repetitions and TS hard evolving;
TS graceful evolving is live. Inspected the hard-case final screenshot copied
to `evidence/local-layout-diagnosis-matrix-r1/ts-hard-final.png`: panel #1,
editor #2/#3/#4, matching the final recorded topology and four tmux sessions.
An interim parse of 21 consumption-removal events found no differing
consumed/current values. This supports neither a source-race GUI reproduction
nor final acceptance; the original anomaly and pending strengthened-harness
reruns remain outstanding.

Prepared next diagnostic source071c0e89ba8 passes the full client typecheck
(session47884, log `~/vscode-layout-storage-diagnosis-typecheck.log`); no OOM
events. The separate Arch source-test worktree is now detached at071c, while
the live GUI matrix still uses packaged8ffbb and its original harness. Matrix
has passed Save Workspace As panel-layout and mixed-reload cases; mixed
close/reopen is running. Commit identity remains David Belius as requested.

Matrix72098 passed TS graceful evolving and the exact GUI workflow; panel-name
hard-restart case is running. Copied all six hard/graceful evolving late-
topology sample files into `evidence/local-layout-diagnosis-matrix-r1/ts-hard`
and `ts-graceful`. Offline re-evaluation with the corrected exact-count helper
passed all60 samples (both stored and visible counts). Visually inspected
`ts-graceful-final.png`: one panel and three editor terminals with expected
labels. Thus the glob weakness did not conceal extra terminals in these60
samples; it does not retroactively validate all other earlier gates.

Matrix72098 passed every Save Workspace As case (native panel, mixed reload,
mixed close/reopen, TS panel) and is running the three rapid reload/close
variants. Read-only Windows preflight succeeded: agentuser@10.73.42.138 is
reachable; build-ready and product both identify candidate5c600f8a6f, quality
insider, built16:22:28 CEST. No Windows GUI/forward was launched alongside the
local suite. New diagnosis071c typechecks; its package is still not built.

Matrix72098 completed exit0 with **23/23 GUI cases PASS**. Copied results and
original harness fingerprints to `evidence/local-layout-diagnosis-matrix-r1/`.
No desktop or matrix process remained when checked. This diagnostic run omitted
the packaged-server gate and predates the exact-count helper deployment; it is
not release acceptance, and did not reproduce the earlier missing layout.

After completion, synced c892 exact-count helper/callers/dispatcher to Arch's
runnable harness directory. Its nine unit checks passed on Arch too. Started
next diagnostic desktop build, tool session36608, PID2990972 while core bundle
is running. Source and target commit071c0e89ba8; log
`~/vscode-layout-storage-diagnosis-build.log`. Prior8ffbb package is preserved
as `VSCode-linux-x64-control-8ffbb3e4ba`, alongside the earlier5c600 control.
No GUI suite or other heavy build overlaps it; initial memory about3.1GB.
Check the same build session/process before retrying. Next gate: verify this
package, run focused GUI diagnosis with storage/RPC logs and exact counts,
then classify the original anomaly before resuming production acceptance.

Build36608 completed exit0 at18:14:27 CEST. Verified packaged commit
`071c0e89ba8e28705c5a7f9409def3e1fe7507d2`, qualityinsider. Started focused
TS hard evolving replay with exact-count helper and final-only late sampling:
`~/vscode-layout-storage-diagnosis-hard-20260906-r1`, port19507,
log `~/vscode-layout-storage-diagnosis-hard-r1.log`. This now includes renderer
RPC route/publication logs and main-process storage update/commit logs. The
finished broader8ffbb matrix had37 consumption events, none with a different
current value; saved aggregate `consumption-summary.json` under its workspace
evidence directory. Do not substitute those passes for explaining the original
legacy-teardown artifact or for production acceptance.

Focused071c replay68925 completed PASS with strict topology counts. Main
storage traces show temporary deleted-layout intervals of632,653,726ms across
the three restarts, each followed by a durable nonempty panel layout; no
unclosed deletion. This demonstrates why one early disk sample is insufficient,
but does not reconstruct the original legacy-kill timing. No product fix23.

Before Windows acceptance, audit found two unresolved harness problems in
workspace `windows-vm-stop.sh` / `launch-windows-vm-matrix.py`: the hard-stop
hook first calls DevTools Browser.close (actually graceful), then suppresses
fallback stop errors; the launcher uses broad `taskkill /IM` for all Code and
SSH images. Do NOT run a new Windows acceptance matrix with these unchanged.
Next bounded task: add regression coverage, implement executable/profile-scoped
cleanup and distinct real GUI-close versus hard-crash stimuli, verify exact
process exit, and test the helpers live on the Windows VM. Preserve GUI mouse/
keyboard interaction for acceptance actions (e.g. Run dialog for a scoped
crash command), and use read-only process inspection for target selection.
The existing GUI worker supports native input and process-observer tokens;
inspect those helpers rather than introducing unscoped cleanup. Windows
candidate remains5c600 and matching remote server is available. No local GUI
suite or build job remains running at this checkpoint. AGENT safety rules now make
the stop-scope/lifecycle distinction explicit. Goal remains incomplete.

Windows harness scope regression7640b950c0a exposed image-name selection of
unrelated/prefix-profile processes. Fix5d80ca01eb4 adds exact executable/profile
matching using Windows argument parsing, PID+creation-time validation, GUI Run
dialog `taskkill /PID ... /T /F` crash input, fail-closed launch preflight, and
stop-error propagation. No DevTools Browser.close or `/IM` cleanup remains in
the active Windows stop/launch paths. All18 local scope/input/stop unit cases
pass. Additional support/evidence commit follows on the same test-only branch:
embedded Python script-local imports, quiet CIM queries, crash exit-code journal,
and a screenshot inside the process-reattach case before EXIT cleanup.

Deployed helpers to Arch and Windows Downloads only while test desktop/worker
were stopped. Empty-desktop stop preflight43121 passed. Live Windows→Arch
stock-tmux smoke79418 passed hard-stop/reopen with preserved explicit title
and one client. Its EXIT cleanup closed the window, so a later screenshot
attempt correctly found no DevTools listener; no product failure inferred.
Rerun59147 is live in `~/vscode-windows-scoped-crash-smoke-20260906-r2` on19522,
log `~/vscode-windows-scoped-crash-smoke-r2.log`, now with in-case screenshot
and `%LOCALAPPDATA%/vscode-terminal-restoration-insiders-test/gui-lifecycle-events.jsonl`.
Both client and remote server identify5c600f8a6f. No local GUI/build overlaps.
Next: inspect this rerun and its exit-code/GUI evidence, test normal GUI close
separately, then resume enabled production-candidate matrices with the corrected
harness. The original local late-layout anomaly is still not a proven new
production defect; preserve its caveats and do not claim a new fix for it.

Rerun59147 completed PASS. Inspected its screenshot: the visible panel terminal
is named `native-reattach-marker`, connected to ArchSurface. The lifecycle
journal records both scoped GUI Run/taskkill stops with exitCode1 and
`method: native-run-taskkill`; this was a genuine forced exit. Evidence is in
`evidence/windows-scoped-stop-smoke-r2/` (screenshot, results, lifecycle journal).
Started the separate native GUI close/reopen check, session84516,
`~/vscode-windows-scoped-graceful-smoke-20260906-r1`, port19522, on the same
5c600 candidate/server. Process3005089 was confirmed live, and read-only GUI
inspection shows terminal creation/renaming progressing. LinuxRemote remains
SKIPPED (user-disabled); no other matrix is running concurrently.

GUI close/reopen smoke84516 completed exit0. The original desktop exited after
native Alt+F4 (no forced stop between close and reopen), and all three native
panel terminals returned. Inspected the final screenshot, now preserved with
results in `evidence/windows-scoped-graceful-smoke-r1/`.

Started the full corrected Windows matrix, handle40171, dispatcher3007489:
`~/vscode-pending-editor-guard-windows-matrix-20260906-r2`, log
`~/vscode-pending-editor-guard-windows-matrix-r2.log`. Runtime is still5c600
on both client and server, with source IPC support from the diagnostic build
worktree only for the supplemental packaged-server check. That gate passed;
the first GUI hidden-client case is running. No production diagnosis logging
was installed into the Windows candidate. Local production matrix, Stable
backports/matrices, and outer freestyle remain outstanding.

Windows matrix40171 remains live (dispatcher3007489 confirmed). It has now
passed the packaged-server gate and the complete hidden-client regression:
three GUI reload plus close/reopen cycles, with native placement moves and
exactly one attached tmux client throughout the observation intervals. It has
started `native-title-process-reattach`; do not launch a concurrent matrix.
About6GB cgroup usage, no OOM events. Local diagnostic timing/cache exclusions
are recorded in workspace `local-layout-consumption-regression.md` and in
canonical test0bdd94626f0 / diagnosisef00664a258, both pushed only to the Arch
mirror. These are documentation commits, not a new runtime fix or build.

Windows40171 subsequently passed native title/process reattachment and
missing-PTY editor-title fallback. The former's final screenshot was copied
to `evidence/pending-editor-guard-windows-matrix-r2/` with the harness hashes
and visually checked: `native-reattach-marker` is retained in the panel.
Dispatcher3007489 is still live and has started the supplementary seeded
overlap case. Four gates have passed including packaged-server; the full
matrix has not finished. Continue polling40171/the same dispatcher, not a new
run. No backport, local concurrent matrix, or personal installation change.

## Current checkpoint — 2026-09-06 19:48 UTC

The preceding matrix subsequently failed during early close/revival. Its
diagnosis and the independent candidate are recorded in
`panel-incomplete-revival-diagnosis.md` and `panel-incomplete-revival-fix.md`.
Do not infer that the older dispatcher above remains live.

Independent Insiders candidate2689ba4015d:16 focused unit tests passed. The
latest local GUI r2 completed PASS (three named native terminals, close,
reopen, immediate close, reopen). Results and inspected screenshot are in
`evidence/panel-revival-independent-local-r2/`.

Windows base packageb63e9f4cc48 completed successfully. Refresh7188 is live,
with Windows node4656 confirmed compiling the2689 desktop core after all295
baseline packaged core files matched their compiled sources. The matching
server mirror is clean at2689; server build waits for Windows compilation to
finish to avoid overlapping heavy builds. No GUI test is currently running.
Windows independent GUI, integration/full matrices, Stable backports/matrices,
and final Windows freestyle remain outstanding. Linux Remote is skipped by
user request. The personal installation has not been replaced.

19:51 UTC: Windows refresh7188 and matching server build14529 both completed
successfully. Client build-ready and installed server version identify2689.
Windows focused GUI regression87036 is live in
`~/vscode-native-panel-reopen-close-windows-independent-20260906-r1`.
Source validation40996 is running typecheck-client with a4GB heap, followed by
layer checks, transpile, and the16 focused unit tests. Server build is no longer
running. Both jobs use isolated test/build state; no personal profile changes.

19:58 UTC: Source40996 completed PASS (typecheck, layers, transpile,16 tests).
Typed upstream regression12107 also completed: typecheck/transpile pass and
four expected assertion failures, not fixture/runtime errors. The build mirror
`vscode-hidden-client-current-work/src` is consequently at upstream test7a3,
not2689; restore/transpile before any further local candidate GUI run.

Windows87036 completed FAIL: expected three panel terminals, stored and visible
counts both one. The screenshot shows a fresh `tmux - workspace` terminal;
storage contains background Check remote IDs21/22/23 and fresh tmux25, not the
three original names. Evidence: `evidence/panel-revival-independent-windows-r1/`.
No integration/backport gate may advance on this candidate.

Separate iterative diagnosis branch
`diagnose/terminal-panel-revival-candidate-current` at0224842c601 adds11 logging
statements/lines to candidate2689, no behavior change, and is mirrored to Arch.
Windows diagnostic core refresh4706 is live. Matching server mirror is prepared
at022484 but its build must wait for4706. Original candidate/app-core backups
and all failed-profile evidence are preserved. Next: matching diagnostic server,
repeat the native Windows reproducer, identify the missed snapshot transition,
then extend the regression before revising the independent fix.

20:05 UTC: Diagnostic refresh4706 and matching server40244 completed PASS;
new GUI run56795 is live in
`~/vscode-native-panel-reopen-close-windows-candidate-diagnosis-20260906-r1`.
The original candidate server trace already identifies a mismatch: at21:52:46
UTC+02 it serialized8/9/10, but the next restore sent layout5/6/7 and received
empty tabs. This overlaps existing layout-rewrite behavior; no new numbered
defect claimed. Regression branchf76fdc18c3c adds a focused shutdown assertion
for matching buffer/layout identities. Upstream source check4521 is live on
that commit, in `~/vscode-panel-revival-upstream-source-checks-f76fdc18c3c`.
The diagnostic mirror is022484; the source-check mirror isf76fdc. No build
is running, and no Stable or integration changes have been made.

20:09 UTC: Diagnostic56795 completed FAIL, same three-to-one GUI loss. Both
source runs also finished:4521 produced five expected upstream failures after
typecheck/transpile passed;23707 proves the new identity-pair assertion is RED
on candidate6665abb99e5. No build or test remains running at this checkpoint.

The exact missed transition is now documented in `panel-incomplete-revival-fix.md`:
readiness succeeds and shutdown serializes the new IDs, but willShutdown arrives
before the500ms debounced first layout save. Next startup reads mismatched IDs.
Separate diagnosis branch327a29c53d3 (runtime022484) preserves that evidence.
The independent fix remains6665abb99e5 (runtime2689) and needs revision; no
production fix for this follow-on transition has been implemented yet.

Next safe action: extend the independent candidate to commit matching buffer
and layout during the bounded shutdown save, retaining the old pair on timeout.
Consider an optional layout argument on the backend snapshot API so both
client-storage writes happen together only after async serialization/layout RPC
completion and a cancellation check. Capture the current layout only after
backend readiness, not when shutdown begins while groups are still appearing.
Add cancellation-during-layout coverage before accepting it. Keep this minimum
support independent, then reconcile it with existing atomic/topology machinery
on the integration branch only after enabled independent GUI gates pass.

Arch source-check mirror:6665abb99e5. Arch server-build mirror:0224842c601.
Windows isolated diagnostic app and matching installed server:0224842c601.
All failed GUI artifacts have workspace copies. Personal test installation,
Stable, and integration branches remain unchanged; LinuxRemote stays skipped.

## Revised paired-save candidate — 2026-09-06 20:17 UTC

Independent fixcfad4545ccc475040f8a94b9554ac2e6baf9cd80 now passes18 focused
tests plus typecheck, layers, and transpile (4472). Before implementation,
5142 proved paired-save success RED; corrected cancellation scheduling33153
also proved that the prior code replaced the buffer while retaining the old
layout. The fix accepts an optional layout with backend persistence, waits for
the layout RPC, rechecks cancellation, then publishes both client recovery
records without an intervening await. Shutdown captures layout only after
backend readiness; the first restoration save uses the same paired API.

Local GUI32581 PASS with immediate reopen/close, full names and three tmux
clients. Screenshot inspected and copied to `evidence/panel-revival-paired-local-r1/`.
A second local four-second-delay case is running in
`~/vscode-native-panel-reopen-close-local-paired-20260906-delay4`.
Windows refresh21009 is live oncfad; matching server mirror prepared atcfad,
but its build waits for Windows bundling. No other heavy build is running.

Test branchab45fb2f31b adds the zero-delay, four-second-delay, and settled
reopen/close cases to comprehensive-restoration-stress.sh. Workspace and Arch
harness copies updated, shell syntax passed. Merge that test-only commit into
the next integration; the runtimecfad package does not yet include that newer
harness commit, and acceptance uses the recorded external harness files.

20:21 UTC: Second local case58958 PASS at four-second delay; screenshot
inspected in `evidence/panel-revival-paired-local-delay4/`. Windows21009 and
matching server16787 both finished successfully oncfad. Windows paired GUI
run is now live in `~/vscode-native-panel-reopen-close-windows-paired-20260906-r1`.
The two build mirrors remaincfad, and no heavy build is running. Keep the GUI
matrix lock sequential; do not start a local matrix during this Windows run.

## Paired-revival integration validation — 2026-09-06 20:44 UTC

Independent cfad4545ccc passed both local GUI reopen/close timings (0s, 4s)
and all three Windows → Remote SSH variants (0s, 4s, settled control), with
three named terminals and exactly three tmux clients retained. Windows evidence:
`evidence/panel-revival-paired-windows-r1/`,
`evidence/panel-revival-paired-windows-delay0/`, and
`evidence/panel-revival-paired-windows-settled/`.

Combined branch `integration/terminal-restoration-fixes-paired-revival-current`
now contains the independent fix and the comprehensive GUI cases. Initial
1114dd116c8 passed typecheck, layers, and transpile but its unit run failed
because three older terminal-group fixtures omitted `instances`. Commit
08553e67e096bcc1829af629388971f704119806 supplies the missing fixture property;
no production guard or assertion was removed. Fresh transpilation and all 26
focused TerminalService/RemoteTerminalBackend tests passed (session 62240).
The broader terminal/storage/extension source suite is running (69649), log
`~/vscode-paired-integration-08553-all-regressions.log` on ArchSurface.

Full packaged integration GUI stress, Stable backports, Stable stress, and
the final Windows freestyle gate remain outstanding. The personal installation
is unchanged. Linux → Remote SSH remains SKIPPED (user-disabled).

20:46 UTC: Broader integration run69649 produced968 passes,3 pending and2
failures in the unchanged TerminalProfiles `/etc/shells` tests. The tests use
fake `/bin/fakeshell*` paths but the SSH environment PATH omitted `/bin`.
Rerunning the identical suite with `/bin` added (27289) passed970 tests,
3 pending, zero failures; no source or test assertions changed for this rerun.
Log: `~/vscode-paired-integration-08553-all-regressions-path.log`.
Windows core-refresh66097 is compiling08553 from verified canonical archive
SHA256 `9255d98b03efae09e1dc2839e4c11c0c35c6bf5cba466968021715b7946ac329`.
Linux build wrapper `scripts/build-paired-revival-integration-linux.sh` is
staged on Arch; it must run only after the Windows heavy build finishes.
The wrapper preserves previous packages and logs before building the matching
client/server and installs under `.vscode-server-oss-paired-integration`.
The independent Windows zero-delay final screenshot has now also been viewed:
three named panel terminals are present (names visually truncated by width;
full names verified by the GUI DOM assertions). The extension activity warning
badge is visible; inspect it during the integration GUI run rather than
silently ignoring an unexplained warning at final acceptance.

20:49 UTC: Windows66097 completed successfully: all295 core files verified,
packaged product/build-ready now08553e67e096bcc1829af629388971f704119806.
Matching Linux client/server build56644 is running on Arch, initial cgroup
memory2.15GB. Previous071c Linux client,cfad server, and build logs were moved
to the explicit `*-before-paired-integration-08553` backups in
`~/src/vscode-hidden-client-integration-work/`. Monitor
`logs/client-bundle.log`, `client-package.log`, `server-bundle.log`,
`server-package.log`, and `build.exit`; do not overlap another heavy build.
After success, run `scripts/run-paired-revival-local-matrix.sh` on Arch;
the Windows matrix follows sequentially using the matching installed server.
The local wrapper has not yet run. No full integration GUI pass is claimed.

The3 pending broader-source tests are two Windows-only environment case tests
on Linux and an already-skipped wide-character terminal-link test.

20:53 UTC: Linux build56644 PASS; packaged client and installed remote server
both identify08553e67e096bcc1829af629388971f704119806 /1.138.0. Local full GUI
matrix66113 is live at `~/vscode-paired-revival-local-matrix-20260906-r1`.
Packaged-server-create-process passed; native-hidden-tmux-client is running.
The Windows wrapper `scripts/run-paired-revival-windows-matrix.sh` is staged
for the subsequent sequential matrix, not running concurrently. No other build
is active. Monitor66113 and `results.log` without restarting on an observation
timeout; inspect the exact case log and native GUI if a gate fails.

20:58 UTC: Local r1/66113 stopped at hidden-client first full close/reopen.
The GUI had passed initial and first-reload25-sample single-client checks.
The old helper used port disappearance as the close criterion; new launch log
mtime was22:54:55.151 local while original main.log still records shutdown
through22:54:55.448. The new desktop never exposed a renderer; therefore the
later `panel=none` assertion does not demonstrate lost terminal storage.
This is a launcher/shutdown race in the test stimulus, not yet a product
restoration regression. Keep r1 evidence; do not count it as passing.

Test-only branch `test/hidden-client-gui-close-observer-current`
58ca09c3143127d2918ec23661efadf3dfb72a3f replaces that port-only close with the
existing native Alt+F4/exact-process-exit helper. Runtime08553 is unchanged;
workspace and Arch harness copies match. Worktree for this test branch is
`/home/dev/vscode-test-save-workspace-early-close-current`; the previous
`test/terminal-save-workspace-early-close-current` branch remains preserved.
Full local rerun22736 is live at
`~/vscode-paired-revival-local-matrix-20260906-r2`, packaged-server gate PASS.
Use the corrected harness for Windows as well; verify r2 before concluding
that the close/reopen harness issue is resolved. The corrected test-only commit
must eventually be merged into integration documentation/harness history,
without pretending a different production payload was validated.

21:00 UTC: Corrected r2 has passed the first full native close/reopen:
`PASS: original desktop process exited`, then fresh `hidden-client-1-close-reopen`
GUI/client samples show one panel terminal and one tmux client. The observed
r1 launch race no longer occurs at that boundary. Matrix22736 remains live;
remaining hidden-client cycles and subsequent cases are not yet complete.

21:04 UTC: Local r2/22736 completed all three hidden-client reload/native-close
cycles PASS, with exact desktop exits and single tmux-client checks throughout.
The third-reopen GUI screenshot was inspected and copied to
`evidence/paired-revival-integration-source-08553/third-close-reopen-inspected.png`.
Native-title-process-reattach also PASS. The same matrix is now executing
`native-reopen-close-0`; this is the new independent regression combined with
the other production fixes. The 4-second and settled variants follow it.

21:07 UTC: r2/22736 stopped in the zero-delay close observer before the second
native close: two matching Electron processes were found. The packaged
`bin/code-oss` launcher invokes Electron with `ELECTRON_RUN_AS_NODE=1` for
`resources/app/out/cli.js`, briefly sharing executable/profile arguments with
the actual desktop. This differs from the source-launcher independent test.
No restoration assertion was reached; do not classify this as a VS Code
failure. Test-only37fa6d2d013 extends the observer to ignore that CLI helper.
A new real-process unit regression was RED before the change and all7 observer
tests are now GREEN. Both source files are retained on
`test/hidden-client-gui-close-observer-current` and in workspace/Arch harnesses.
Focused packaged-local zero-delay rerun6373 is live at
`~/vscode-paired-revival-local-earlyclose-observer-r1`. After it passes, rerun
the complete local matrix in fresh r3. Runtime client/server remain08553.

21:09 UTC: Focused packaged zero-delay6373 PASS, with both exact desktop exits
and all three named native terminals retained after the second reopen. Full
local r3 is now started with the corrected observer. Prior r1/r2 failures remain
preserved as harness evidence; they are not product failures or matrix passes.

Current full local r3 handle is58844, root
`~/vscode-paired-revival-local-matrix-20260906-r3`. At21:10 UTC its first
hidden-client reload has passed the repeated samples and native full reopen is
in progress. The packaged-zero-delay focused screenshot has been inspected and
saved in `evidence/paired-revival-packaged-local-zero-delay/` with results.log.

21:18 UTC: Local full r3/58844 has now passed six gates:
packaged-server-create-process, native-hidden-tmux-client (three cycles),
native-title-process-reattach, and all three native-reopen-close variants
(0s,4s,settled). Thus the new paired-revival fix passes these packaged-local
GUI timing cases when combined with the other fixes, not just independently.
The matrix remains live on `native-missing-pty-editor-title`; do not start the
Windows matrix while it owns the shared lock. No new product issue has been
established in r3. Complete remaining placement/layout/Terminal Sessions/
SaveWorkspace/early-shutdown gates before any Stable backport.

21:25 UTC: Local r3/58844 also passed native-missing-pty-editor-title,
native-overlap-revival, native-post-revival-move, native-drag-location-race,
and native-hard-evolving. Eleven gates now PASS; native-graceful-evolving is
live. The three timing-case final screenshots were copied to
`evidence/paired-revival-local-matrix-r3/` and visually inspected: three panel
terminals present, no unexpected duplicate editor or dialog. Their full names
and exact tmux-client counts are additionally checked by the harness.

21:31 UTC: r3/58844 stopped in native-hard-mixed-2 before its restart. Thirteen
gates passed (including graceful evolving and mixed-1). The failed move
assertion found one panel terminal, no editor. Screenshot
`evidence/paired-revival-local-r3-mixed2/failed-ui.png` shows the first-run
Welcome/Copilot onboarding overlay; renderer.log never executes the terminal
move command. The command-palette query exists but is hidden under the modal,
and the Enter input instead starts the onboarding sign-in prompt. This is
test input interference, not a demonstrated restoration regression.

Upstream `welcomeGettingStarted/browser/startupPage.ts::tryShowOnboarding`
checks `workbench.welcomePage.experimentalOnboarding` (not the separate
`onboarding.enabled` switch). Test-onlye78c6b14209 sets this normal setting to
false in native and Terminal Sessions isolated-profile fixtures. No internal
state injection or product code change; actual terminal operations still use
native GUI input. Workspace, test branch, and Arch copies are updated. Failed
r3 evidence remains in its original profile/log root.
Focused packaged mixed-layout rerun is starting at
`~/vscode-paired-revival-local-mixed-onboarding-r1`; after it passes, start a
complete fresh local r4 with this final fixture configuration. Runtime remains
08553, and Windows/Stable/freestyle gates remain outstanding.

21:35 UTC: Focused mixed-layout78228 PASS after disabling experimental
onboarding: panel3/editor1,2 before and after hard restart, unique identities.
The actual generated profile setting was checked and is false. Fresh full
local r4 is now launched with the same production08553 and corrected harness.
Live handle26816; root`~/vscode-paired-revival-local-matrix-20260906-r4`.
Packaged-server gate passed; hidden-client cycles are running. No heavy build
is active. All prior matrix handles are terminal; do not poll58844 as live.

21:46 UTC: r4/26816 has passed packaged-server, hidden-client (all three native
reload/close cycles), title-process-reattach, and zero-delay close-during-revival.
The four-second case is active; its initial create/profile GUI artifacts are
advancing. No failure is reported. Keep polling26816; do not restart on quiet
logs. Resource use remains under the10GB cap, and no other build/matrix runs.

21:53 UTC: Fresh r4/26816 has passed ten gates through native-drag-location-race,
including all three paired-revival timing cases. Native-hard-evolving is now
running. No new failures so far with the corrected fixture configuration.
Continue sequentially; Windows matrix is still not started.

22:00 UTC: r4/26816 has passed fifteen gates, including hard and graceful
evolving layouts and all three mixed-ID repetitions. The previously interrupted
mixed-2 case passes with onboarding disabled. Current gate is
`terminal-sessions-hard-evolving`, using the modified packaged extension in
its own isolated profile. This is the first Terminal Sessions integration
gate in r4; subsequent graceful/rename/SaveWorkspace/early-close cases remain.
No production failure has been found in r4. Keep watching the same live handle.

22:06 UTC: r4/26816 passed both Terminal Sessions hard and graceful evolving
stress (three rounds each, ending panel1/editor2,3,4 and four tmux sessions).
Both final GUI screenshots were copied to
`evidence/paired-revival-local-matrix-r4/ts-hard-final.png` and
`ts-graceful-final.png` and visually inspected. The earlier local graceful
panel-loss anomaly did not recur in this genuine native-close run; the older
signal-based harness evidence remains preserved and is not itself a valid
normal-GUI-close acceptance result. Do not erase that distinction or claim
every possible shutdown schedule has been proved correct.
Seventeen gates now PASS; exact Terminal Sessions GUI workflow is live.

22:09 UTC: Exact Terminal Sessions GUI workflow PASS in r4, including native
Save Workspace As, Reload Window, and full close/reopen with terminal topology
and tmux-client identity retained. Eighteen gates PASS; current gate is
`terminal-sessions-panel-name-hard`, followed by the graceful name case.
Handle26816 remains live. No handoff or Stable backport is authorized by this
partial local pass; the rest of the required matrix and Windows lane remain.
