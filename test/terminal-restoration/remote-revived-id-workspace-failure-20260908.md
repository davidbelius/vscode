# Apparent remote terminal revival failure — 2026-09-08

Vibe coded regression investigation for an apparent VS Code bug. No new fix
has been accepted, and no new defect number is assigned yet.

## Automated GUI reduction

`restored-panel-to-editor-regression.sh` preserves the observed one-terminal
sequence on the isolated regression branch. The shared native harness supplies
the qualified OS input and lifecycle helpers. It explicitly selects tmux with
ordinary bash as default, renames to `a`, normally closes/reopens the panel,
moves the restored terminal into an editor, and normally closes/reopens again.
At each boundary it checks exact topology, exact visible label and one client
of the original tmux session, retaining screenshots and SQLite backups.
No Terminal Sessions command, internal service call or storage mutation is used.
The comprehensive matrix includes it as `native-restored-panel-to-editor`.
Automated local control r2 passed at04:31:42 UTC. Automated Windows r3 reached
the intended product RED at04:36:50: one correctly named/placed editor `a`,
but zero clients of its original tmux session after the second normal restart.
All preceding creation, rename, panel revival, move and close checks passed.
The final screenshot was visually inspected; thirty exact-client samples
confirm the mismatch for `native-handoff-19528-3379422ff6f243803799aadb-1`.
Both use unchanged integration08c61, not the new RPC fix. Earlier automated
attempts stopped on documented harness oracle errors, not product REDs.
Evidence is in the correspondingly named workspace evidence directories.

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
The omitted workspace argument is an upstream-source finding. The native
reduction below now demonstrates the same missing lookup and the divergent
fallback metadata; further diagnosis must determine the necessary independent
fix boundaries rather than assuming one repair covers both invariants.

## Native Windows GUI reduction confirmed

On 2026-09-08, run `~/native-panel-roundtrip-windows-20260908-r3` reproduced
the lost attachment with **one terminal, no Terminal Sessions**, using unchanged
Insiders integration08c61 and its matching remote server. The fixture default
is ordinary bash; its explicit native tmux profile points to session
`native-handoff-19527-3aaa6d48b57ffbb12433e60f-1`.

1. Use the GUI profile picker to create `Matrix native tmux 1`; rename it `a`.
2. Close normally with the GUI at03:43:43 UTC; tmux remains with zero clients.
3. Reopen at03:44:26; panel `a` has the original tmux session and one new client
   (PID1216425). This first restoration works.
4. Use the Command Palette to move the restored panel into an editor at03:45:13.
5. Close normally at03:45:42. Preserve a read-only SQLite backup before reopening.
6. Reopen at03:46:45. Editor `a` remains in place, but its tmux session has zero
   clients. After explicitly focusing the terminal with the mouse, a real typed
   shell check at03:50:06 prints `NATIVE_CHECK TMUX=unset` in the GUI.

The pre-reopen database has workspace ID `8c97421751e8617ceb5d81cdf68c5ad2`.
For the same PTY970 / title `a` / PID1216425:

- `terminal.integrated.bufferState` retains executable `/usr/bin/tmux` and
  `new-session -A -s native-handoff-19527-3aaa6d48b57ffbb12433e60f-1`.
- `memento/workbench.parts.editor` records executable `/bin/bash` and no args.
- At05:46:42.292 server local time, the trace is
  `PtyService#getRevivedPtyNewId(970, )`, confirming the missing workspace argument.

Workspace evidence is `evidence/native-panel-roundtrip-windows-20260908-r3/`:
operator receipts and captures, the pre-reopen SQLite snapshot, candidate and
preflight identities, and `server-ptyhost.log`. Initial, moved-editor, failed
editor and focused-shell-check screenshots were visually inspected. Names and
location alone would have missed this process-identity failure.

A first optional shell-check input at03:47:31 did not reach the terminal
because the restored editor had not acquired keyboard focus (active element
BODY; no text appeared). This is a retained supplementary harness-input failure,
not product evidence. Explicit OS mouse focus changed active element to the
xterm textarea; the subsequent check is the valid one. The lost client and
divergent database entries were established before either typing attempt.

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
