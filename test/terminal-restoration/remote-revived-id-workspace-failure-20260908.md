# Apparent remote terminal revival failure — 2026-09-08

Vibe coded regression investigation for an apparent VS Code bug. No new fix
has been accepted, and no new defect number is assigned yet.

## Observed GUI failure

The full Insiders Windows → Remote SSH run
`~/master-complete-insiders-windows-20260908-r2` stopped at 02:31:58 UTC
in `terminal-sessions-graceful-evolving`, after 16 cases passed. The second
normal GUI close/reopen retained three visible terminal names/locations but
only two of the three original tmux clients. Local passed all 28 cases earlier;
that does not accept the failed Windows lane. No Stable acceptance may follow.

The sequence created three persistent terminals, moved two into editors,
closed/reopened the GUI, moved one restored editor into the panel, focused
the panel, moved a panel terminal into the editor, then closed/reopened again.
The failed screenshot visibly retains editor `workspace#2`, editor
`workspace#3` and panel `workspace#1`.

Original sessions: `handofftest-af944f7a-1`, `-2`, `-3`. The thirty captured
client samples report only `-1` and `-3`. Later read-only tmux inspection confirms
`-2` still exists with zero clients; this is not a session-path filter mismatch.

## Evidence separating a product failure from an input miss

- At 04:31:08.756 host local time, server serialization contains all three
  original tmux launch configurations (PTYs 700, 706, 707).
- At 04:31:08.814–.815, graceful shutdown requests terminate those PTYs.
- At 04:31:23.738, revival receives the original valid tmux configuration
  for PTY700 / `workspace#2`.
- At 04:31:24.049, the server records `getRevivedPtyNewId(700, )` and returns
  undefined; the later attempt to attach old PTY700 fails.
- At 04:31:25.378, the client creates `workspace#2` as `/bin/bash` with no
  arguments. The next serialization includes that bash process as PTY716.
- Client terminal startup already deserialized that editor with bash rather
  than tmux; thus preserving its visible title alone does not prove recovery.

Source inspection finds the remote channel sends `[id]`, but the PTY service
accepts `(workspaceId, id)`. The server forwarding layer uses `apply`, so the
missing workspace argument reaches the service without static type checking.
Both signatures occur in unmodified current Insiders `1512d0c4bf14ee644cf3e8617930beae20999e00`
as well as candidate `08c61b7872fd56d98df0270a41294b6c0eea22a4`.
The omitted workspace argument is an upstream-source finding; the complete
relationship to lost fallback launch metadata still needs a native reduction.
Do not claim either mechanism fully diagnosed from this note alone.

## Retained artifacts and next gates

Workspace evidence: `evidence/master-complete-insiders-windows-20260908-r2/`.
It includes matrix receipts/logs/screenshots, the last client samples,
`failure-profile.zip`, the extracted Windows profile/logs and preserved
`server-failure-evidence/` PTY logs and extension index. The failed run is
terminal (`unresolved_failure`, acceptance false), not still running.

Source regression branch, directly from unmodified current Insiders:
`test/remote-revived-id-workspace-argument-current`, linked worktree
`/home/dev/vscode-remote-revived-id-workspace-test`. The first minimal test
checks the actual remote channel's wire arguments; it is Terminal Sessions-free.
Its execution result is pending, not yet a proven red regression.

Native GUI reduction is starting in the shared harness's isolated operator
mode, `~/native-panel-roundtrip-windows-20260908-r1`, on current Insiders.
Operator mode itself is not product acceptance. It has seven passing protocol
unit checks and retains the existing preflight/smoke/lifecycle adapters.
No production edit or new package was made.

After proving the source/native regression, perform the required upstream
issue/PR search, create a separate diagnosis branch, repeat research and test
credible candidate PRs before implementing an independent Insiders fix. Keep
the separate Stable-only readiness-guard audit open as well; this new failure
does not resolve that release-composition question.
