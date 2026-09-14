# Vibe coded terminal restoration integration — contributed defaults

New canonical Insiders integration branch:
`integration/terminal-restoration-contributed-default-current`, runtime
04a0ae1bc5549fe9c97ec72cfa90024b67decedc. Merge parents are accepted prior
integratione2db3a2bc771fab9264e42e8dac669369c65b6fb and independent fix
77f331e9d7afeb4fef04111d096603fbf490f3bd. Independent source and both enabled
packaged GUI checks are documented in contributed-default-package-qualification.md.
The combined candidate itself has no accepted full matrix yet.

September13,22:36UTC: TERRA086 staging passed with eight dependency inputs equal
to the inactive Insiders cache. Fresh materialized source:
/home/vscode-patch-agent/src/vscode-contributed-default-integration-build/src.
Original stage and read-only plan receipts retained under
evidence/contributed-default-integration-stage-20260913-r1.
Cache warming raised user-slice memory to8.51GB, causing the planning-margin
guard to refuse builds. No build ran under that budget.

Parent then called the existing scoped release_candidate_file_cache function
on this inactive source and declared inactive dependency donor. It advised467462
owned regular files, zero errors, no deadline reached; no files deleted and no
global cache drop. Subsequent measured memory2,279,972,864/10,737,418,240bytes
and2048MiB package plan fit with its1024MiB reserve and512MiB planning margin.
Filesystem available185,338,531,840bytes, above100GBfloor plus remaining budget.
Next: source checks, packaged client/server and full enabled Insiders GUI gates;
only then the independent Stable backport and combined gates. Windows freestyle
and exact personal installer/launcher qualification remain required afterward.

22:45UTC: TERRA087 source checks passed22:44:14UTC (controller194106), original
type/layers/transpile logs and batches1265+11+6+15passing/15pending reviewed.
TERRA088 owns sequential desktop then server package builds with2048MiB heap,
fresh plans and12GiB additional disk budget plus10GiB margin. Desktop controller
197573 launched22:46UTC; no new GUI run or server installation yet.

Windows next-build preparation must check space before copying: last observed
C: free about22GB. The previous conservative fresh-copy/build budget14GiB plus
10GiB margin does not fit that observation. Do not start another Windows cache
copy/build until safe reclamation or a verified smaller staging strategy fits.
Preserve independent77 package/originals and accepted Stable packages, user
profiles, source history and rollback evidence. A new Windows archive for04a0ae
is being generated in the workspace; build/extensions/remote/dependency inputs
have no Git diff from77, so core-only rebuild eligibility can be revalidated.
No new Windows source manifest, copy/prepare/build tasks or cleanup have run.
Archive generation completed; SHA256
42392fb497a64eeb38bfab55296b5a7edb99f15cbb300633e5c0f036149d6830
for vscode-contributed-default-integration-windows.tar.gz. It has not yet been
copied to Windows or used to stage a source tree there.

Next exact product sequence: accept desktop/server originals; install matching
new server with signing/CLI checks; use new candidate
harness-candidates/contributed-default-integration-gui.json (SHA256
d7ab2007c2fbb159e5dfd5a045090050d8b810a8522be0fddd410ee4a8794859)
for full local and Windows→SSH gates. Windows client in that manifest is not
built yet. Linux→SSH remains skipped. Full suite now adds the contributed-default
case to the previously accepted35-case suite; prior passes do not qualify04a0ae.

23:20UTC checkpoint: desktop/server packages passed22:51:02/22:54:58;
matching04a0ae server installed with signing, CLI and payload comparison checks.
First full local run failed initial fixture readiness before renaming or restart,
not a product verdict. A bounded initial-title observer qualified through the
deliberate unit RED, positive/negative unit controls and focused local GUI PASS
23:13:31. Parent reviewed original created/reload/full-reopen PNGs: initial
regression-bash-1, then retained-panel and marker across both restarts. Reopen
also visibly shows History restored and a fresh prompt, expected for plain Bash.
Post-restart assertions are unchanged. TERRA093 now owns fresh full local run
contributed-default-integration-local-full-20260913-r2, controller224946.
No full new integration acceptance or Stable backport yet.

23:32UTC: Windows core preparation originalReady0/source-ready reviewed.
All45 changed core hashes match canonical04 archive; no build/extension/remote
dependency change versus77. Windows free21,563,772,928bytes fits8GiB build plus
10GiB margin. TERRA097 owns the single background Windows package build,
VSCodeRestoration-Build-ContributedDefaultIntegration-20260913-r1.
TERRA093 still owns the local GUI matrix. These use different machines and do
not share GUI ports; no concurrent Windows GUI matrix or second build allowed.
Next: review original Windows package inspector, configure using pinned request,
then Windows GUI gates after local finishes. No Stable backport before both.

Windows package completed23:46:04.871UTC; original taskReady0 observed23:46:29.
Inspector23:46:58 confirms04a0ae/version1.138.0/Code - OSS.exe. Original evidence:
contributed-default-integration-windows-build-20260913-r1. Known archive-cache
HEAD-date warning remained nonfatal; sourcecommit is independently pinned.
Package mainSHA90431394ec31cf46d7015fbd10a65731f01b42cc7dd0f289557108c2b193c5d1,
workbenchSHA6ec4e9670ca4f65292a24c8cb125fe4dad40ec5d4f84ad2b7d2d0e626654d119.
TERRA098 owns configuration and post-configuration original inspection;
production bundle hashes must remain identical. Full local matrix still live.

Configuration passed23:48:07.245UTC. Parent compared both original inspections:
executable/main/workbench/package.json identities unchanged, configured product
SHA73953b350c81033a307139b0fd1663ce1f0d886525f3181f0e6190cbbf09d502,
qualityinsider and serverDataFolderName.vscode-server-oss. Inspector and helper
stderr empty. Original evidence: contributed-default-integration-windows-configure-20260913-r1.
Windows package is ready for GUI gates, not accepted for personal use.

September14 00:42UTC checkpoint: T093 full local passed September13 23:55:30
(35 dispatcher cases plus the separate cursor/list check); parent reviewed
original results and key native/Terminal Sessions screenshots. T100 Windows
focused contributed-default regression passed00:02:24, with renamed
retained-panel surviving Reload Window and full close/reopen in original PNGs.
Evidence directories are `contributed-default-integration-local-full-20260913-r2`
and `contributed-default-integration-windows-focused-20260913-r1`.

Full Windows remains pending after the H034 maintenance repair and due I018
audit. The pure transport argv refactor preserves the GUI interface;107 runtime
checks and9 dispatcher checks pass, as do real maintenance stream probes.
T110 local GUI smoke passed00:39:26. T111 Windows smoke is currently live,
controller329886/start81004027, before resumption of the full Windows gate.
No Stable backport of this fix or final freestyle/personal acceptance yet.
