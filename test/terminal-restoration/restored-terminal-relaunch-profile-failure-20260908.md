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
The reusable GUI case is `native-restored-terminal-relaunch`; it extends the
existing native panel→editor round trip with the actual Relaunch command,
exact visible name/topology checks, and exact original-session client counts.
It uses no database mutation, injected internal command or Terminal Sessions.

The independent upstream source regression, formal research gates, diagnosis
branch and fix are still pending.
A test-only branch based on upstream is not itself evidence of an upstream RED.
Keep the separately observed incorrect serialized launch metadata open.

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
