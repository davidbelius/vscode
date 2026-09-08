# Harness repair cycle — exploratory fault precondition at 06:11 UTC

Keep the rolling history: the approximately 05:47 task-registry timeout,
06:05:46 incorrect packaged-entrypoint inventory, and 06:11 failed local
fault-injection precondition fall within thirty minutes. Conservatively count
the failed exploratory setup attempt as a harness failure, not a product RED.
It expected one surviving tmux client after normal GUI close, but found zero.
No fault was injected. The last operator was wound down at 06:15:37; its
controller and child are gone. No full matrix or build is running.

The unsafe assumption is lifecycle equivalence: a local desktop may already
have detached its PTY client during normal shutdown, whereas a remote backend
can remain alive. A swallowed/no-op detach is not proof of missing-PTY fallback.
The existing missing-PTY scenario needs a separate coverage audit and cannot
silently stand in for a verified fault. Preserve historical observations.

The new explicit relaunch regression uses the real GUI Relaunch Active
Terminal command after the already verified native round trip. It needs no
closed-window PTY assumption or timing-sensitive fault injection. Preserve
name/topology/original-session identity assertions. Its five focused fixture
variants check single command dispatch, all assertions, and propagation of
round-trip, topology, title and client failures rather than a false pass.

Qualification is still pending: real local and Windows GUI runs of the new
scenario (an established product RED is a successfully executed reproducer,
not product acceptance), plus the existing workspace-ID correction's focused
Windows case. Keep this cycle open until their harness gates qualify, then
resume automatically. Do not claim the old missing-PTY coverage question is
resolved, or erase the retained failure timestamps.
