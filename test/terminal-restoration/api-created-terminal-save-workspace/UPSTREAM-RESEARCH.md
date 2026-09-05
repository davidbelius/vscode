# Regression-stage upstream issue and PR research

Search date: 2026-09-05

Search scope: `microsoft/vscode` and `microsoft/vscode-remote-release` issues
and pull requests for `createTerminal`, API-created terminal persistence,
terminal layout restoration, Save Workspace As, and Remote SSH reload/reopen.

## microsoft/vscode#329750

problem: An API-created terminal editor loses the `ThemeIcon` supplied in `TerminalOptions` after reload or restart.

similarity: It uses a minimal `vscode.window.createTerminal` extension, persistent sessions, an editor-area terminal, and reload/restart.

difference: It loses icon metadata for one surviving editor terminal, whereas this regression loses visible panel terminals and topology during a Save Workspace As identity transition on Remote SSH.

verdict: not same bug (closest API-created-terminal restoration report).

## microsoft/vscode#301793

problem: Save Workspace As moves an untitled workspace to a new storage identity without retaining accessible Copilot Chat history.

similarity: It demonstrates workspace-scoped state loss across the same workspace-identity transition and automatic reload, including a Remote SSH report.

difference: It concerns Copilot Chat storage migration rather than terminal process/layout state and does not involve the terminal API or pty revival.

verdict: not same bug (possibly related workspace-transition mechanism).

## microsoft/vscode#327326

problem: Extensions have no stable public terminal-session identifier that survives persistent-session reload and revival.

similarity: Its example is an API-created terminal editor whose extension metadata must reconnect to the same logical terminal after reload.

difference: It is an API feature request about extension-visible identity, while this regression loses VS Code's own visible panel topology despite retaining process buffer snapshots.

verdict: not same bug.

## Candidate pull requests

No issue or pull request found in this regression-stage search claims to fix
loss of API-created terminal topology across Save Workspace As and Remote SSH.
There is therefore no candidate upstream patch to test before diagnosis.
