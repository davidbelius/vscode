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

Completed after diagnosis a1beeaa3afb passed15:03:10UTC: the unchanged
persistent terminal's layout publishes only after the deliberately
non-persistent neighbor is removed. First source regression467e0fa was RED.

Repeated GitHub issue/PR-body searches with the diagnosed terms:
`repo:microsoft/vscode "_saveStateNow" "terminal"` (1 result),
`"shouldPersist" "layout"` (3 results), and
`"non-persistent" "terminal" "restore"` (3 results).
No exact report or candidate PR claiming to solve this guard failure was found.
The changed Stable-only guard comes from our own experimental commits, not
from the upstream save path. Other broad chat/task/stateful-daemon results do
not claim to fix this interaction and are omitted.

### [VS Code PR #181412](https://github.com/microsoft/vscode/pull/181412)

- problem: Background terminals could be disposed even when shutdown was later cancelled.
- similarity: The correction distinguishes nonpersistent terminals during the shutdown/reload lifecycle.
- difference: It moves disposal to committed shutdown rather than removing a guard that suppresses other terminals' layout writes.
- verdict: not same bug (merged May2023 and already included in both maintained upstream bases).

Read the exact one-file patch and linked issue181408. Head
9a0265ce118d19c145b3732f9ce9e04f5f2071ff, merge
df076912314794116fcba7f8dedf36376d7733f7; local ancestry checks pass for both
upstream1512 and08d. It does not claim to fix this failure, so no replacement
candidate PR head was selected for testing. Upstream source controls are
separately required and not inferred from this search. A bounded search cannot
prove that no other report exists.
