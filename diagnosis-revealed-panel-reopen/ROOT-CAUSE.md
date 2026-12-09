# Root cause of the old split returning

The Remote SSH close path does not save a single snapshot of the terminal
model. Its two inputs to revival are captured independently.

1. `TerminalService._saveState` debounces layout updates for 500 ms.
   `RemoteTerminalBackend.setTerminalLayoutInfo` updates the workspace
   copy only after the remote layout RPC completes. Until then, the saved
   layout can still name the two old split PTYs.
2. Closing a terminal removes the workbench instance before the remote PTY
   has exited. `RemotePty.shutdown` sends the request asynchronously and
   the backend removes that PTY from its map on the remote process-exit
   event. The window-close handler calls `persistTerminalState` over this
   map without first committing the current workbench layout. The remote
   host can therefore serialize the old pair and the new Bash process.
3. On reopen, `RemoteTerminalBackend.getTerminalLayoutInfo` revives those
   buffers and republishes the independently stored layout with historical
   IDs. The PTY service resolves those IDs to the revived old processes,
   and the workbench displays their split.

This is a timing bug in shutdown persistence. The names in the restored
panel are the titles of the old processes selected by the stale layout.
The Bash process can be stored correctly while the UI restores an entirely
different set of terminals.

The earlier seven-fixture experiment establishes the joint condition.
Keeping both old processes and the old layout produces the split. Keeping
only one of them does not. The original intermittent run recorded the
visible comparison and successful cleanup. It did not record the
terminal persistence RPCs or the stored IDs, so its exact event ordering
cannot be recovered from those logs.

## Causal check

I kept both original holds and added a diagnostic mode that publishes the
actual replacement layout immediately before the normal shutdown
serialization. The old PTYs were still present in the real serialized
buffer in all three runs. With the holds alone, the saved layout selected
the old pair and the workbench restored both. Publishing the replacement
layout selected the Bash PTY instead in both repeat fixtures. In the
repeats, the replacement PTY's serialized title was Bash. An empty
displayed title on that single terminal is the separate title failure.

The diagnostic mode is `flush-layout-on-close` in the controlled procedure.
The probe changes ordering on a private stage. It adds no shipping product
change. `root-cause-observations.json` contains the layout IDs, serialized
process IDs and names, live panel observations, and cleanup checks.
