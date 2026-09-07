# Diagnosis: Stable mixed terminal tmux attachment regression

The native GUI regression creates three `tmux new-session -A` terminals,
moves two into terminal editors, leaves one in the panel, and hard-restarts the
desktop client. Terminal Sessions is disabled.

## Observed state

The renderer persisted topology for IDs `[1,2,3]`, but the pty host answered
the matching `serializeTerminalState([1,2,3])` request with process state for
IDs `1` and `2` only. The resulting durable panel layout still named ID `3`.
On restart, Stable revived only `1` and `2`; it did not create a replacement
for panel layout entry `3`, leaving two tmux clients rather than three.

The omission is intentional in the pty serializer: it includes a process only
when `PersistentTerminalProcess.hasWrittenData` is true. A just-created tmux
terminal with no terminal input has a usable persistent process ID and layout
location but no process snapshot. The first immediate-topology persistence
candidate makes the mismatch visible promptly; it does not itself solve the
missing-layout-entry recovery.

Current Insiders completes the same GUI scenario. Its initial snapshot can
also omit the un-interacted process, but its later revival/fallback path
supplies the third terminal. The Stable paired-revival integration lacks that
effective recovery path.

## Consequence for the fix

The correct repair must keep layout and process restoration coherent when a
valid terminal layout entry has no serialized process state. It must either
make that process eligible for persistence at topology publication or reliably
create the ordinary configured terminal fallback for the unmatched entry.
It must not depend on Terminal Sessions or an arbitrary sleep.
