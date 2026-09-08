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
Commit `2676994f6ac31d136a2a37008b17accd7efbe4ed` is proven RED on upstream
`1512d0c4bf14ee644cf3e8617930beae20999e00`. Isolated source run
`~/source-remote-revived-id-workspace-red-20260908-r2` transpiled successfully
at 02:59:19 UTC and finished the focused Electron test at 02:59:36. One
registry-sanity check passes and the one regression fails: the actual wire
arguments are `[41]`, while the server contract requires `["test-workspace",41]`.
The assertion stack is in the new test, not an import/setup failure. The raw
runner status remains `needs_result_inspection` / acceptance false; this note
records the inspected intended RED, not product acceptance.

Native GUI reduction is running in the shared harness's isolated operator
mode, `~/native-panel-roundtrip-windows-20260908-r2`, on current Insiders.
Operator mode itself is not product acceptance. It has seven passing protocol
unit checks and retains the existing preflight/smoke/lifecycle adapters.
No production edit or new package was made.

## First upstream search after the red regression

Search date: 2026-09-08. Searched GitHub issues/PRs in microsoft/vscode for
`getRevivedPtyNewId`, terminal revival + workspace, and terminal revived ID;
also searched for remote tmux terminals restoring as bash. The exact-symbol
search returns only historical PR151852. Broader searches mostly return agent
terminal features and unrelated symptoms, omitted here.

### [PR151852 — Fix terminals in editor area not reloading](https://github.com/microsoft/vscode/pull/151852)

problem: Terminal editors did not revive after quitting and reopening VS Code.

similarity: It introduces the same remote old-to-new PTY lookup used during editor revival.

difference: Its client and server both intentionally accept only an ID; it does not address the later workspace-scoped two-argument contract.

verdict: not same bug (historical introduction of the lookup, merged July 2022)

Inspected exact PR head `575c29b9def73055355f2022d3626c384ed7f913`, base
`d45ad24af8762cb434a8b5d6094b277efc62e8a3`, merge
`4ba0070de9c89624aa5b6311d9227b98bf83c4d9`, via the GitHub PR metadata and
file patches. At that head both PtyService and the channel use the old
single-ID signature. It does not claim to fix today's missing workspace
argument, so it is not a candidate repair for this invariant and no PR test
pass is claimed. No credible candidate PR for the demonstrated missing
argument was found at this gate. Repeat the search after diagnosis, especially
once the fallback-metadata relationship is established.

After proving the source/native regression, perform the required upstream
issue/PR search, create a separate diagnosis branch, repeat research and test
credible candidate PRs before implementing an independent Insiders fix. Keep
the separate Stable-only readiness-guard audit open as well; this new failure
does not resolve that release-composition question.
