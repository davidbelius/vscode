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

The fix should join that workspace-entry event and call the existing atomic
terminal-state/topology persistence path after the storage switch. This keeps
the workspace service generic and covers local and remote transitions before a
reload or subsequent close.

## Post-diagnosis upstream search

A second GitHub issue/PR search used the diagnosed symbols and mechanism:
`terminal.integrated.layoutInfo`, `StorageTarget.MACHINE`, workspace storage
switching, and `onDidEnterWorkspace`. It found no matching VS Code issue and no
pull request claiming to migrate terminal topology at this boundary. Therefore
there is no upstream candidate patch to test before implementing the fix.
