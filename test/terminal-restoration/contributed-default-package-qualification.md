# Independent contributed-default fix: package qualification

Vibe coded bug fix for an apparent VS Code bug; runtime77f331e9d7afeb4fef04111d096603fbf490f3bd.
This is an independent raw Insiders candidate, not an accepted integration or
personal release. Diagnosis and two upstream searches are retained separately.

## Completed through September13,21:48UTC

- Source RED: TERRA073,0passing/1failing.
- Source GREEN: TERRA074,15passing profile-service integration tests.
- Full independent source checks: TERRA078, type/layers/transpile passed;
  Electron batches1197/10/3/15passing,15pending in the first batch.
- Linux desktop package: TERRA078,2048MiB heap, passed21:38:14UTC.
  Workbench SHA256 b7d8a06270bf3108fbad28b3beb4cca3e09d1d16895ddbf071865f17c04ccf6a.
- Local packaged GUI: TERRA079, focused case passed21:42:58UTC and cleanup
  completed. Parent reviewed original-resolution Reload and full-reopen PNGs;
  retained-panel and contributed-default-marker remain visible. Raw local
  control also passed, so this does not establish a local GUI RED.
  Reload PNG79e37c69924f8ccdafc0009fc63b3aaed6edb24f423427dd1fd3af7b1289fdf7;
  full-reopen PNG70dbbc67a6a7cb71d48b08d8fba982c5a58c80a417115e1f2ef6c6b1ca82aee2.

## In progress / next

TERRA080 owns Linux server package controller163751/start79957716; at21:48:07
server-copilot child167038/start79959253 alive. Resource and extension stages
passed; output/install not accepted yet. Parent has started no other build.

Windows preparation only: canonical archive52MiB and source manifest are in
Windows Downloads. Archive9b8a858756ab6759b77e9c97673c94e3edf58baad2e127c28dfffd00558e6ae6;
manifest17b79935ab750b4571adac3bbfb0df84a01bce8c7fa688519221b8e31041bbf2.
Rawf7 cache build-ready identity was checked. Read-only robocopy /L using the
same root-output exclusions reported7,565,144,017bytes/264392files,0failed;
exit1 means planned copies, not a failed copy. WindowsC free35.6GB. Budget
14GiB for staging/build plus10GiB safety margin fits that observed capacity;
recheck before actual copy/build and monitor throughout.

Empty dedicated root created21:48UTC:
C:/Users/agentuser.DESKTOP-V977O7C/AppData/Local/vscode-contributed-default-independent.
No Windows copy/build task has been launched and no user profile touched.
Pinned copy/prepare/build and query requests are in harness-candidates/requests/
contributed-default-*.json. They reference the tested shared helpers; invoke
through invoke-windows-helper.py with the explicit GUI candidate manifest.
Build/cache tooling, extensions, remote and dependency inputs match rawf7 by
canonical Git diff, qualifying the existing RebuildCoreOnly route once source
staging verifies. This is not permission to skip packaged GUI checks.

Remaining: matching server output/install; Windows copy/prepare/build and
product configuration; independent Windows GUI regression; combined Insiders
full gates; independent Stable backport and combined full gates; new Windows
freestyle; exact personal full-package handoff qualification. Linux→SSH remains
user-disabled. No final release acceptance is claimed.

## Server installed — September13,21:53UTC

TERRA080 output passed21:48:58, controller163751 terminal and original output
manifest/status reviewed. Parent installed into the previously nonexistent
.vscode-server-oss-contributed-default-independent/.vscode-server-oss/bin/77f331e9d7afeb4fef04111d096603fbf490f3bd
under /home/vscode-patch-agent. No old installation was overwritten.
Used the existing install-insiders-matrix-server.sh with all explicit arguments,
Node24.18 and the previously verified rawf7 server's compatibility metadata/VSDA.
CLI reports1.138.0/77f331e/x64, qualityinsider, correct OSS data folder and
code-server-insiders launcher. Both server-main and ptyHostMain compare exactly
to the newly built output; signing self-test passed.

- server-main: e8ab1898d41f4aba7d5205c93deac8d6ad0280e048d255426aeac6ab62f8d87d
- ptyHostMain: f8276044038ac94977f86eea7201c5021da54c1470d5eba57e24651f0e323bf9
- installed product:98f3e02e74b9acb0e833e6c515ba500dfd8850e5ab5ae1702101c7dd89c9c2f0
- VSDA package:bdb9de84b68ca95527634c72e436f76f15ef5ea680151f43aaf4a8747cc667cc

TERRA081 now owns the Windows copy then prepare tasks, not a Windows build.
Arch available194,581,766,144bytes after installation. Server transport remains
to be validated by the real Windows→SSH preflight/smoke and regression.

## Windows build started — September13,22:02UTC

TERRA081 copy and prepare tasks both ended Ready/result0. Source-ready original
receipt prepared21:59:13UTC verifies77f331e, rawf7 baseline, archive9b8a and all
three source-file hashes from the manifest. Parent read that original receipt.
TERRA082 owns VSCodeRestoration-Build-ContributedDefault-20260913-r1, launched
once22:02:14UTC with qualified builder5a7b6149 and Resume/RebuildCoreOnly.
WindowsC26.46GBfree and about9millionKiB available RAM before launch; remaining
8GiB disk budget plus10GiB margin fits. No package configuration or GUI yet.

22:12UTC source review: the running bundle's missing-HEAD warning is consistent
with `build/lib/date.ts:getGitCommitDate`, called by the bundle entry point.
It runs `git log -1 --format=%cI HEAD` and catches failure, returning the current
ISO timestamp. The staged archive has `git init` but no synthetic commit.
Package revision is independently supplied through `BUILD_SOURCEVERSION=77f331e`
(the full forty-character commit above); `getVersion.ts` uses that value.
Do not restart this live build for the optional date lookup. Final task exit,
original build receipt and packaged revision still require verification.

## Windows build complete — September13,22:21UTC review

TERRA082 original final query22:19:50UTC is Ready/result0; original build-ready
records source77f331e9d7afeb4fef04111d096603fbf490f3bd and completion22:17:54UTC.
The final gulp log completed packaging and the version-matched Copilot ripgrep
shim. Parent reviewed those original outputs in workspace evidence
`contributed-default-windows-build-20260913-r1`.

- Code - OSS.exe:235001856bytes,
  a857502ba09bc530b27c830ec0ea2e66e8de761a801e3be3f0584a846f8a23e6.
- workbench.desktop.main.js:38765844bytes,
  4a85c41b7f66dad630646bd677d254f66108b6c9c9f3ccf90a9a2dc259e3eca0.

The worker initially inspected the wrong Code.exe filename; those failed
observation outputs remain preserved, and the subsequent original Code - OSS.exe
inspection resolves the filename. This was not a package build retry or failure.
TERRA083 now runs only the pinned metadata/signing configuration, which validates
the actual product/package revision before writing and checks production payloads
are unchanged. Windows GUI qualification remains outstanding.

22:23UTC: parent reviewed TERRA083 original configure stdout/exit0. Actual
package is Insider1.138.0/77f331e, configured product SHA
31b6ba4a0d0ca1ea26a32e48c9380c9da8fb1e067a510caf9c660575f875ad1e.
Executable/workbench hashes above are unchanged, as are package.json
e069a591cf5babb4b0d47e8112b6d77b70a61f44b68393a182b81019c3691569
and out/main.js085d5a6c016c0d9cc8d98738d7766ec7509b6722e7c0006934a9dc5574f796ac.
TERRA084 owns the fresh Windows focused GUI run; final acceptance remains pending.

## Independent Windows GUI accepted — September13,22:31UTC

Parent reviewed original-resolution before, Reload and full-close/reopen PNGs.
All show exactly `retained-panel - workspace` and the printed marker. Full reopen
also shows History restored and a new Bash prompt, as expected without tmux.
This proves the regression's name/attachment-selection invariant, not survival
of every ordinary Bash process after a full close.

- before1824e741e98b85c5ab1e82483fcad2890411ed201bded9d7ad69df9cb2e8ed14
- Reload b3fc59e25b7d444eb899e0048bda2b4278336767b8d97a5e452c8857dfe2d3eb
- reopen f8de8d7807f80e13276330b067d38087af433974ef3565ed5e682162f688d1c0

Original preflight verifies matching77f331e client/server, expected signing and
`terminal_sessions_required:false`. Status22:28:04UTC passed; controller178466
and child181075 dead with normal cleanup. Focused `acceptance_passed:false` means
this is not a full integration run, not a failed scoped regression.
Evidence: `evidence/contributed-default-independent-windows-green-20260913-r1`.
Both independent enabled GUI lanes and source gates are now accepted. Further
product dispatch awaits H033 maintenance-collection repair qualification, then
the combined Insiders gates. Stable remains untouched for this new issue.
