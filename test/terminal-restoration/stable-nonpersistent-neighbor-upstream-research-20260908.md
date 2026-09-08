# Stable non-persistent neighbor: upstream research

Vibe coded investigation of an apparent bug in our Stable backport/integration,
not a newly established upstream VS Code defect. Search date: 2026-09-08 UTC.

## First gate: after GUI regression and isolated test

The local Stable GUI control loses newly created persistent terminals after
Reload when an older deliberately non-persistent bash remains open. The same
control passes on the current Insiders integration in both enabled settings.
The isolated regression is on `test/stable-nonpersistent-neighbor-current`;
source execution is still pending at this research gate.

Searched GitHub issue/PR bodies via the public API for
`repo:microsoft/vscode "shouldPersist"`, `"enablePersistentSessions" "reload"`,
`"enablePersistentSessions" "toggle"`, and `"non-persistent" "layout"`.
Supplemental web searches combined shouldPersist/layout, non-persistent/layout,
and enablePersistentSessions false/true/reload. No exact matching report or PR
claiming to fix this demonstrated failure was found. Broad persistence feature
requests and unrelated chat/webview reports are deliberately omitted.

### [VS Code PR #173302](https://github.com/microsoft/vscode/pull/173302)

- problem: Local background terminals used by Remote SSH could leak SSH processes across reloads.
- similarity: The patch inspects shouldPersist when detaching a terminal.
- difference: It changes detachProcessAndDispose, not publication of other terminals' layouts, and addresses hidden SSH helpers rather than the retained ordinary bash in this test.
- verdict: not same bug (closed without merging; head d52bca53473c590f79e645ddbc5871392308efe8).

Read its one-file diff and linked
[remote-release #7642](https://github.com/microsoft/vscode-remote-release/issues/7642).
It does not claim to solve this failure, so it is not a candidate fix requiring
an exact-head regression run under the workflow's PR gate.

### [VS Code #135523](https://github.com/microsoft/vscode/issues/135523)

- problem: Toggle Terminal fails to focus an existing terminal with persistent sessions disabled.
- similarity: The reproduction changes enablePersistentSessions and reloads the window.
- difference: It concerns focus while persistence stays disabled, not lost persistent neighbors after re-enabling persistence.
- verdict: not same bug (closed historical focus report).

## Second gate

Pending the separate diagnosis branch and source regression execution.
Do not infer that a broad search proves no upstream report exists.
