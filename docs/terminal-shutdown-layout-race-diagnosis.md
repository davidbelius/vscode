# Terminal layout overwrite during remote shutdown

This is diagnosis-only documentation for a vibe-coded investigation of an
apparent VS Code terminal-restoration bug. The instrumentation on this branch
is not part of the proposed fix.

## Observed failure

The Windows 11 GUI connected to ArchSurface through Remote SSH had two panel
terminals and one terminal editor immediately before the window was closed.
All three remote PTYs survived, but the next open restored only the editor and
created one default panel terminal.

The remote pty-host timeline showed valid panel layouts through repeated
revivals. At `2026-09-05 17:02:53.663`, during the final GUI close, the client
called `setTerminalLayoutInfo` with `tabs=[]`. The next open consequently read
an empty panel layout. This rules out tmux process loss and revival-ID
arbitration: the durable topology itself was overwritten during shutdown.

## Cause

`TerminalService._onBeforeShutdownAsync` awaits remote
`persistTerminalState()` for up to two seconds before setting
`_isShuttingDown`. While that request is in flight, shutdown disposal changes
the instance/group topology. The immediate topology-persistence listeners call
`_saveTopologyState()`, whose `_saveStateNow()` guard still sees
`_isShuttingDown === false`; it therefore publishes the transient empty layout
over the previously valid one.

Remote latency makes this race easy to hit on Windows-to-Remote-SSH. The race
is deterministic in the regression by holding `persistTerminalState()` open
and requesting a topology save in that interval.

The required invariant is: once asynchronous shutdown preparation begins,
topology-change callbacks must not publish disposal topology. If shutdown is
vetoed, ordinary topology persistence must be enabled again.
