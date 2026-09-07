# Stable shutdown layout publication diagnosis

## Observed behavior

On Stable integration `dacc979dc17`, a normal close/reopen of one native panel
terminal reproduces reliably. The terminal is attached before close and its
workspace state contains a panel layout, but the new workbench receives no
restored panel terminal.

Evidence: `~/vscode-stable-paired-reattach-r3` on ArchSurface.

## Mechanism

Stable 1.135 exposes terminal layout publication and process-buffer persistence
as two separate asynchronous backend calls. In
`TerminalService._onBeforeShutdownAsync`, the layout call is started but not
awaited, then `persistTerminalState` is awaited immediately. This permits the
process snapshot to become durable before the layout IPC arrives. A close can
then restore processes with no corresponding panel topology.

Current Insiders avoids this race by passing the layout with the process
snapshot in the newer backend API. The Stable backport must preserve that
ordering explicitly: await `setTerminalLayoutInfo(layout)` before calling
`persistTerminalState`.

## Regression test

`shutdown after attachment saves matching process and layout identities` now
holds layout publication on a deferred promise and records the layout visible
at the process-snapshot call. It is red while the layout publication is not
awaited and green when the calls are ordered.
