# Save Workspace As terminal-topology diagnosis

The GUI regression uses a minimal extension whose only behavior is three calls
to `vscode.window.createTerminal`. Current Insiders revives all three persistent
process buffers after converting a folder window to a saved workspace, but it
does not restore their panel layout.

Diagnosis logging adds the terminal exit reason and disposal stack. It proves
that the terminal instances are disposed only by the later normal window close,
not by extension deactivation. Before that close, the workspace identity has
already switched. Shutdown serializes all three processes into the new
workspace, and reopening successfully logs three `Revived process` mappings.
`getTerminalLayoutInfo()` nevertheless returns `undefined`, so the terminal
view creates a new default terminal.

The missing state is `terminal.integrated.layoutInfo`. It is stored with
`StorageTarget.MACHINE`, so the generic `storageService.switch(..., true)` does
not migrate it. TerminalService still has the live topology in the pty host
under the old workspace ID but has no participant in
`IWorkspaceEditingService.onDidEnterWorkspace` to repersist that topology for
the new ID.

The first implementation joined that workspace-entry event and called the
existing atomic terminal-state/topology persistence path after the storage
switch. That fixes local restoration, but the required Remote-SSH matrix found
the remaining boundary condition: `RemoteTerminalChannel#setTerminalLayoutInfo`
derives its target from `workspaceContextService.getWorkspace().id`, which is
still the old folder ID until the forced remote reload. The process buffer is
correctly stored in the newly switched workspace storage, while topology is
sent to the remote pty service under the old ID.

The remote GUI evidence contains all three terminals in the old workspace's
`terminal.integrated.bufferState`; after Save Workspace As, the new workspace
database contains only Remote-SSH feature-probe processes and no restored panel
layout. The old terminal instances are disposed during the forced remote
reload. Therefore the workspace-entry participant must stage the topology in
the new workspace's machine-target `terminal.integrated.layoutInfo` storage as
well as persisting the process buffer. `RemoteTerminalBackend#getTerminalLayoutInfo`
already consumes those two keys together and sends the staged layout using the
new workspace ID after reload.

## Post-diagnosis upstream search

A second GitHub issue/PR search used the diagnosed symbols and mechanism:
`terminal.integrated.layoutInfo`, `StorageTarget.MACHINE`, workspace storage
switching, and `onDidEnterWorkspace`. It found no matching VS Code issue and no
pull request claiming to migrate terminal topology at this boundary. Therefore
there is no upstream candidate patch to test before implementing the fix.

The matrix-discovered remote mechanism was searched separately. The strongest
older report remains `microsoft/vscode-remote-release#5731`, but it concerns
terminal editors during Add Folder and contains no proposed patch. No issue or
pull request was found that stages `terminal.integrated.layoutInfo` across a
Remote-SSH workspace identity transition.
