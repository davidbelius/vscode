# Restored terminal relaunch: successful attachment loses launch metadata

Vibe coded diagnosis of an apparent VS Code bug. This is separate from the
regression branch and is not a production fix or release claim.

Regression branch: `test/restored-terminal-relaunch-profile-current`, direct
upstream base `1512d0c4bf14ee644cf3e8617930beae20999e00`.
Diagnosis branch: `diagnose/restored-terminal-relaunch-profile-current`, based
on integration `cd2813d0f10dc65ea7c0dc4ffe336e53a8247eb9`.
See `restored-terminal-relaunch-profile-failure-20260908.md` for the GUI
sequence, screenshots, upstream source RED and issue comparisons.

## Evidence and mechanism

The upstream source run `source-restored-terminal-relaunch-red-20260908-r4`
at `8982f850ae5d39c173c1776f40c7aa7e39ddb479` completed07:05:27 UTC: compile,
layers and transpile pass; 1197 Electron tests pass, 15 pending, precisely
three new assertions fail. Both real TerminalProcessManager attachment paths
successfully attach once and create no replacement; neither publishes the
original config supplied by the process's metadata API. The real native
TerminalProcess getter also returns undefined instead of the original config.

The GUI has independently shown a live original tmux client after reload,
followed by ordinary bash after native Relaunch while the renamed tab remains.
This is not a stale UI-only list or a Terminal Sessions restoration command.

The source chain is:

1. TerminalService reconstructs panel instances with `attachPersistentProcess`.
2. TerminalInstance's xterm initialization fills a missing executable/args from
   the default profile when shell integration is enabled.
3. TerminalProcessManager's successful local/remote attachment branches select
   the existing process but never refresh/publish its original launch config.
4. PersistentTerminalProcess.start replays process-ready/title/shell-type state
   on attachment, but not resolved launch configuration. The existing native
   TerminalProcess.refreshProperty switch has no ResolvedShellLaunchConfig
   case; its default returns shellType regardless of the requested property.
5. TerminalInstance.relaunch clones the frontend config, removes the attachment
   flag (the existing upstream PR276420 correction), then launches that config.
   Consequently the frontend's unrelated default command becomes a real shell.
6. The same stale frontend metadata can enter TerminalEditorSerializer when a
   successfully restored panel terminal is moved into the editor area.

Fix8's failed-attachment recovery helper is a different boundary: it restores
the preserved config only when attachment fails. Successful attachment never
enters that helper. Merely altering that fallback cannot repair the normal
reattachment invariant. Keep the fixes independent and combine on integration.

## Minimal correction to validate after diagnosis

Use the existing typed ResolvedShellLaunchConfig property over the existing
local/remote PTY channel. Make the native backend return its authoritative
config, and have successful attachment publish it to the TerminalInstance
before exposing the process as ready for later relaunch/serialization.
Preserve GUI ownership, name/icon/color and terminal counts; do not recreate a
healthy process or add an extension-dependent identity mechanism.

Transfer command/args/cwd/env and their environment-inheritance policy without
overwriting the explicit tab rename. Normalize URI-valued cwd across IPC.
Handle disposal while awaiting metadata, and retain compatibility with older
backends that cannot provide it; matching patched client/server tests must
still enforce the complete original-profile invariant, not silently pass a
legacy fallback. Add controls for no attachment, unavailable metadata, and
renamed-tab preservation. This proposal is not yet implemented or qualified.

## Diagnosis-run qualification

The initial c5 diagnostic attempt violated Electron's console-output contract
and is incomplete. Corrected `source-restored-terminal-relaunch-diagnose-
20260908-r2` at7c4d06bf258 completed07:19:17 UTC: compile/layers/transpile pass,
1245 Electron tests pass, 15 pending, exactly the three expected assertions
fail. No output-contract/cleanup failure; both consumer probes executed.
Cycle0711 qualified and is handled, with history retained.

The assertion diagnostics in both local and remote modes show attachments1,
creations0, metadataRequests[], frontendExecutable/bin/bash,
backendExecutable/usr/bin/tmux and resolvedEventnull. Thus earlier integration
fixes do not supply the missing successful-attachment metadata transfer.

## Mechanism-directed upstream research

Searches on September8 covered `relaunch shellLaunchConfig`,
`ResolvedShellLaunchConfig reconnect`, `TerminalProcessManager restore`, and
PRs for `terminal launch configuration`. No credible candidate PR claims to
solve the demonstrated ordinary-native-PTY metadata-transfer omission.
The same strongly related but distinct PR276420, startup-profile report
123959/123188 and alternative-daemon PR312482 remain documented in the
regression note; do not expand the list with generic terminal reports.
After collecting the corrected run, repeated the exact searches for
`relaunch ResolvedShellLaunchConfig` and
`attachToProcess original shellLaunchConfig`; no additional credible solving
PR was found. No proposed PR claims to repair this exact invariant, so no
candidate-head experiment is being skipped. Both research gates are complete.
