# Restored terminal relaunch loses its original profile

Vibe coded regression work for an apparent VS Code bug. This is not a fix or
release claim. No new logical defect number is assigned until its relationship
to existing launch-configuration fixes is diagnosed.

Native local GUI evidence on Insiders integration
`cd2813d0f10dc65ea7c0dc4ffe336e53a8247eb9`:
`evidence/native-panel-fallback-operator-local-20260908-r1`.
Terminal Sessions was explicitly disabled. Ordinary bash was the default;
the terminal was explicitly created using the Matrix native tmux 1 profile.

1. Create the terminal through the profile picker and rename it `a`.
2. Normally close/reopen the GUI: panel `a` and one original tmux client remain.
3. Move it into an editor through the Command Palette, normally close/reopen
   again: editor `a` and one original tmux client remain.
4. Invoke **Terminal: Relaunch Active Terminal** through the GUI. The editor
   still says `a`, but the original session has zero clients. A focused GUI
   shell command prints `TMUX=unset` in the editor. Screenshot
   `operator-49b7fff570ff4629a950232b0f8740f4-capture.png` was visually inspected.

The relaunch action receipt is `2ec3194437af4d19b44835a8a139c218`, at
06:14:00 UTC. Before it, the original session had client PID1306698; after it,
the tmux shell/session survived but the visible editor was ordinary bash.

## Scope and next gates

Regression branch `test/restored-terminal-relaunch-profile-current` is based
directly on unmodified Insiders `1512d0c4bf14ee644cf3e8617930beae20999e00`.
The reusable GUI case `native-restored-terminal-relaunch` is now reduced to
panel creation → rename → Reload Window → Relaunch Active Terminal. The
separate `native-restored-editor-relaunch` retains the original panel→editor
round trip. Both check exact visible name/topology and original-session clients.
It uses no database mutation, injected internal command or Terminal Sessions.

The independent source regression at `e6740231c6c9cf536ac6457e3af875f07ac7f07d`
was run on ArchSurface with unchanged upstream production sources: compilation,
layers and transpilation PASS; 1197 Electron tests PASS, 15 pending, exactly the
new launch-property assertion FAILS (`undefined` instead of the original config).
Run `~/source-restored-terminal-relaunch-red-20260908-r2` ended 06:52:05 UTC;
receipts/logs are in the workspace evidence directory of the same name.
It constructs real TerminalProcess but never starts a shell or uses tmux.
This establishes a backend metadata API failure, not by itself the complete
GUI causal chain. Consumer-boundary diagnosis and a production fix remain.

The preceding r1 stopped at compilation because the new fixture omitted three
required process-option fields. It is a failed test-setup attempt at 06:46:27,
not a product RED; e674 corrected it. Retain it in harness failure history;
it does not trigger the three-in-30-minute threshold on its own. The earlier
06:11 repair was already qualified at 06:28:50, with history preserved.

The new consumer-regression attempt r3 stopped in preflight at 07:03:46 UTC:
its candidate manifest mistakenly used an abbreviated commit. The existing
full-40-character guard correctly rejected it before compilation. Corrected
the manifest to `8982f850ae5d39c173c1776f40c7aa7e39ddb479`; this is the second
actual test-setup failure within 30 minutes (after 06:46:27), so continue under
the current rule. Preserve r3 rather than reusing its directory.

Automated reproduction now matches in both enabled GUI environments on cd2813:

- Local `~/native-restored-relaunch-local-20260908-r1`, product RED06:22:14 UTC.
- Windows→SSH `~/native-restored-relaunch-windows-20260908-r1`, product
  RED06:28:50 UTC. The preceding native-restored-panel-to-editor case PASSED,
  independently qualifying the workspace-ID RPC correction on this platform.

Each run passed fresh GUI smoke and the initial complete native round trip;
the failure is specifically after native Relaunch, with zero original tmux
clients throughout the final samples, exact editor name `a` and placement.
Screenshots were inspected and logs/receipts are copied into workspace evidence.
No full matrix or independent upstream pass/RED is inferred from these runs.

## Windows panel-only GUI reduction — 2026-09-08

`~/native-panel-relaunch-reduction-windows-20260908-r1` finished 06:44:55 UTC;
controller 1319312 and operator 1321832 were both observed gone. Screenshots,
input receipts, tmux observations and logs are copied under workspace evidence.
There was no terminal editor at any point in this reduction.

1. Select Matrix native tmux 1 using the visible profile picker, rename `a`.
2. Invoke Developer: Reload Window (receipt
   `90e563b9fdfc485c80bf9ded1dcc7d51`, 06:39:31 UTC). Panel `a - workspace`
   and original client PID1323179 survive.
3. Invoke Terminal: Relaunch Active Terminal (receipt
   `9c16c4d84fc24e29bd6cf974618a5179`, 06:40:33 UTC). The label remains but
   original-session attachments drop to zero.
4. Focus the terminal through the GUI and type the shell check; screenshot
   `operator-4463965c92f543fd9a19a697865e335f-capture.png` shows `TMUX=unset`
   in the named panel. The screenshot was visually inspected.

Namespace: `native-handoff-19527-8b719957f08e97f1cb4fdc85-1`.
Client/server cd2813; ordinary bash default; Terminal Sessions disabled.
This actual GUI RED is on integration, not a claim of a separate unmodified
upstream GUI package run. The source RED above uses upstream production code.

## Rejected fault-injection attempt

The earlier exploratory attempt tried to detach an old client while the local
GUI was closed. Its precondition failed because normal desktop shutdown had
already detached that client. No fault was dispatched and no missing-PTY
fallback result was obtained. Do not call that attempt a pass, or describe the
subsequent GUI relaunch as proof of the distinct missing-PTY fallback path.
The Relaunch command removes that unsupported lifecycle assumption.

Audit the existing missing-PTY GUI case separately: it currently tolerates a
failed/no-op tmux detach. In a local normal-close scenario, its later successful
reopen can therefore be ordinary buffer revival, not proof that the editor's
missing-PTY relaunch path was exercised. Preserve its historical receipts as
observations, not as verified coverage of that path. No assertions are weakened
and no old gate is silently dropped by adding the explicit relaunch regression.

## Initial upstream research — 2026-09-08

After the manual GUI RED and test-only branch, searched GitHub issues/PRs in
`microsoft/vscode` for `relaunch terminal profile`, `resolvedShellLaunchConfig`,
`attachPersistentProcess relaunch`, `relaunch in:title terminal`, and PRs for
`terminal profile restore`; also searched the web for restored-terminal
relaunch/profile and the exact launch-configuration symbols. Repeat this gate
after the independent upstream regression and again after diagnosis.

The strong nearby result is [PR276420](https://github.com/microsoft/vscode/pull/276420),
which fixes [issue228359](https://github.com/microsoft/vscode/issues/228359).
It was merged on 2025-11-12; exact head
`3325f30050b3cdc52c7f55b73bb6f2e746fd83f2`, base
`6644d4f0cbf3461f99f35405c921bf213af10069`, merge
`b625e085b7488af53cd5c3528714b67f5476a983`.

- problem: Relaunch can close a restored terminal because it tries to attach
  to the same process it is shutting down.
- similarity: Both failures follow restoration and the native Relaunch action.
- difference: That fix removes the stale attachment request, whereas our tab
  remains present but relaunches bash instead of its original tmux command.
- verdict: not same bug (closely related relaunch path).

An ancestry check confirms the PR merge is already in the pinned unmodified
Insiders base; its exact relaunch change is present in the current tested
source. No standalone execution on its historical head is claimed. It does
not claim to preserve the lost original profile, and is not a solving
candidate for that demonstrated invariant. No credible solving PR was found
in this initial search. Other generic relaunch/hidden-pane reports are omitted
to avoid collecting merely topical matches.

## Research gate after the upstream source RED — 2026-09-08

Repeated web/GitHub searches for `relaunch restored profile`,
`refreshProperty ResolvedShellLaunchConfig`, `relaunch default shell` and
`is:pr attachPersistentProcess`. The exact property search returned only
PR276490 (type cleanup). Inspected PR276420 again; its already-merged correction
remains nearby but does not claim to restore the original non-default command.
No credible PR claims to solve this demonstrated native-terminal invariant;
there is no candidate head requiring a solving-PR experiment at this gate.

[Issue123959](https://github.com/microsoft/vscode/issues/123959) was closed as
a duplicate of [issue123188](https://github.com/microsoft/vscode/issues/123188).

- problem: Early startup chooses a fallback shell before default-profile discovery finishes.
- similarity: A reopened terminal can use the wrong shell profile.
- difference: Our explicitly selected non-default process restores correctly and only changes command on a later terminal Relaunch.
- verdict: not same bug (the older report concerns default-profile startup readiness).

Also inspected [PR312482](https://github.com/microsoft/vscode/pull/312482),
head `1ac34e230de24df25680f2fa88a138a5815c501f`, including relevant file diffs.

- problem: The proposal adds a separate daemon-backed terminal mode for continuity across window lifecycles.
- similarity: It changes terminal restoration and attachment infrastructure.
- difference: It neither claims nor changes original-profile recovery for the ordinary native PTY path used by this regression.
- verdict: not same bug (alternative terminal mode, not a solving candidate; not executed).

Repeat the research using the diagnosed consumer path before implementing a fix.
