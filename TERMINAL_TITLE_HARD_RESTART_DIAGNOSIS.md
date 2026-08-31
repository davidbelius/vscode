# Terminal title loss after hard restart

This diagnosis is based on the Terminal-Sessions-independent stock-tmux
regression in `vscode-terminal-editor-restoration-issue/scripts/` and the red
Insiders artifacts captured at commit
`2fbb74264f5b9c320077f81b9b2a72aa16834c56`.

## Observed ordering

1. `PtyService#serializeTerminalState` stored process 1 with title `tmux` and
   `titleSource: Process` at 20:23:31.529.
2. The user rename reached `PtyService#updateTitle` with
   `native-reattach-marker` and `titleSource: Api` at 20:23:34.149.
3. No later `serializeTerminalState` occurred before the hard restart.
4. Revival therefore consumed the earlier snapshot, recreated the original
   tmux command successfully, and exposed the stale title `tmux`.

## Cause

`TerminalService._updateTitle` updates only the live pty-host metadata. Unlike
topology and process-ID changes, a persistent user/API title change does not
request `persistTerminalState()` and a storage flush. If the pty host exits
before some unrelated event serializes process state, the latest explicit
title exists only in memory.

This is independent of Terminal Sessions. The extension merely made the
native VS Code persistence gap visible across several named tmux terminals.

## Fix boundary

Durably persist process revival state after an explicit/API title update has
completed. Process-derived title churn should retain the existing debounced
metadata-only path to avoid serializing terminal buffers for every shell title
sequence.
