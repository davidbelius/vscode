# Remote Save Workspace Reconnect Regression

This is a vibe-coded regression test for an apparent VS Code bug. In a
Remote-SSH folder window, using the visible **File > Save Workspace As...**
workflow can leave the window disconnected with **Cannot reconnect. Please
reload the window.**

The companion shell test drives the real GUI and is independent of Terminal
Sessions. It was confirmed red on unmodified Insiders commit
`0fb6ef6a82a8695f03c655b5941a6799811fbe4c` with a Windows 11 client and a
matching Linux Remote-SSH server.

## Existing issue and PR research

### microsoft/vscode#283762

- problem: Restarting the extension host in any remote window immediately leaves VS Code at "Cannot reconnect. Please reload the window."
- similarity: It produces the same remote reconnection failure when the local extension host is restarted.
- difference: It uses **Developer: Restart Extension Host**, whereas this regression is triggered by saving a Remote-SSH folder as a workspace.
- verdict: same bug (a different GUI action reaches the same extension-host restart failure)

The issue is open, labeled `bug` and `remote-connection`, and has no linked
branch or pull request as of 2026-09-04.

### microsoft/vscode#301793

- problem: Saving an untitled workspace as a `.code-workspace` file reloads the window and orphans Copilot Chat history.
- similarity: It confirms that **Save Workspace As...** changes workspace identity and reloads the window, including under Remote SSH.
- difference: It reports workspace-scoped chat-state migration loss rather than failure to reconnect the remote extension host.
- verdict: not same bug

The issue is open and has no linked branch or pull request as of 2026-09-04.

### microsoft/vscode#150169

- problem: A WSL window can become disconnected with `Cannot resolve authority` after settings-file conflict handling and an attempted reload.
- similarity: It reaches a remote authority resolution failure during a workspace/window lifecycle transition.
- difference: Its trigger is a settings conflict in old VS Code 1.67.2, not **Save Workspace As...**.
- verdict: not same bug

No upstream pull request claiming to fix this exact regression was found in
the first research pass.

## Fix under test

The vibe-coded bug fix preserves the existing extension-host lifecycle and
classifies the brief absence of an authority-resolving extension host during a
restart as `TemporarilyNotAvailable`. The persistent connection then follows
its existing retry path instead of converting that expected race into a
permanent connection failure.
