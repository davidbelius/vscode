# API-created terminal Save Workspace As regression

This is an extension-independent VS Code regression fixture: its 35-line
extension only calls the public `vscode.window.createTerminal` API and starts a
distinct stock tmux process. It contains no Terminal Sessions code and never
reads or writes Terminal Sessions state.

The external GUI driver performs the following visible workflow on a Windows
Insiders client connected to Arch Linux through Remote SSH:

1. Open a fresh folder workspace.
2. Invoke `Regression: Create Persistent Tmux Terminal` three times.
3. Rename terminals and move one terminal into the editor area.
4. Use **File > Save Workspace As...** and complete the native Windows dialog.
5. Run **Developer: Reload Window**.
6. Close the VS Code window through the GUI and reopen the saved workspace.
7. Assert that two panel terminals and one terminal editor remain visible and
   map one-to-one to the three distinct tmux sessions.

Red evidence on the patched current-Insiders integration (which excludes any
Terminal Sessions extension):

- `/home/vscode-patch-agent/vscode-regression-insiders-windows-api-terminal-repeat-r1/run-1`
- Expected `panel=<id>,<id> editor=<id>`; observed `panel=1 editor=1001`.

The reusable driver and packaged fixture are maintained in
`vscode-terminal-editor-restoration-issue/scripts/` and
`vscode-terminal-editor-restoration-issue/minimal-api-terminal-extension/`.
