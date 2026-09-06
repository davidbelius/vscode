# Vibe coded diagnosis of the hidden extra tmux client

Date: 2026-09-06. This is a downstream integration regression, not a claim
that the demonstrated GUI sequence fails on unmodified upstream.

## Controls and evidence

- Unmodified production source at Insiders `1512d0c4bf14ee644cf3e8617930beae20999e00`
  passes three reload/full-close cycles locally and through Linux Remote SSH.
- The twenty-fix integration on that upstream, `4b8816e32addd4a9cbd3b43a575c3576e477e001`,
  fails the first Linux Remote SSH reload: one visible panel terminal but two
  tmux clients remain for over thirty seconds.
- Logging-only diagnosis branch `diagnose/terminal-hidden-client-current`,
  commit `1bd1a984952fc119c2c7f428c1a1d15e8e513f6c`, reproduces the same failure.
- ArchSurface evidence: `~/vscode-hidden-client-diagnose-linux-remote-20260906-r2`.
  Server trace: `~/.vscode-server-oss-hidden-diagnose/.vscode-server-oss/data/logs/20260906T120344/ptyhost.log`.

At 12:04:55.593 the diagnostic compares the saved snapshot to the existing PTY:

```json
{"id":5,"savedPid":2416273,"livePid":2416273,"workspaceMatch":true,"nonceMatch":true}
```

The very next operation creates PTY 6, then records revival from workspace
`80115935524826ff7e40301bfb89d868` ID 5 to ID 6. Remote attachment succeeds.
The old client survives. No failed-attachment fallback is involved.

## Mechanism

Our proactive persistence leaves a buffer snapshot while its original process
is still alive. `RemoteTerminalBackend.getTerminalLayoutInfo` unconditionally
passes a stored snapshot to `reviveTerminalProcesses`. `PtyService` then
unconditionally creates a replacement process, even when it already owns the
exact process represented by the snapshot. The visible terminal follows the
new ID; the original tmux attachment remains without a visible tab.

This replaces the earlier fallback hypothesis, which the logs contradicted.
It does not justify deleting proactive persistence: those snapshots are needed
by the existing hard-restart durability fixes.

## Minimal boundary regression

Canonical isolated branch: `test/terminal-revive-live-process-current`, based
directly on unmodified Insiders `1512d0c4bf1`. The test uses public `PtyService`
calls and a real shell PTY, serializes it while alive, asks for revival, and
requires the revived ID to be the same live ID. It does not use Terminal
Sessions or mock the revival implementation. Running this boundary regression
red is distinct from claiming the upstream GUI produces the extra snapshot.

Before any fix, complete the boundary red run and mechanism-stage upstream
research. A solution must preserve real revival after process loss and reject
accidental identity collisions; matching a numeric ID alone is insufficient.
