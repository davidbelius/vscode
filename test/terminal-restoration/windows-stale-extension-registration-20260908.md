# Yellow native-test extension badge — explained

On 2026-09-08, real Windows GUI inspection in native operator r3 opened the
Extensions view, clicked the invalid-extension notification's Show control,
and opened the resulting extension detail. The warning identifies the local
registry entry `codex-local.terminal-sessions-native-first` version0.22.1.
Its recorded installation directory is:

`C:/Users/agentuser.DESKTOP-V977O7C/AppData/Local/vscode-terminal-restoration-insiders-test/profile/extensions/codex-local.terminal-sessions-native-first-0.22.1`

The detail view reports that package.json cannot be found there. This explains
the otherwise unexplained yellow badge seen in native screenshots; it is stale
isolated-test installation metadata, not evidence of another terminal bug.
The corresponding TS qualification screenshot does not display the badge.

The native launcher explicitly disables both
`codex-local.terminal-sessions-native-first` and `visul.terminal-sessions`.
The remote test installation is the separately identity-checked0.22.2 payload.
The native reproduction used only a configured /usr/bin/tmux profile and
native VS Code commands, not extension session creation or restoration.

GUI receipts in `native-panel-roundtrip-windows-20260908-r3/operator/receipts`:
908c39129769443aa94fec1549b29d17 (Extensions),
b3623fe7127a428993b6bf635e49396b (Show invalid entry),
8f2937e6b3ce42bf9401285e5737dc8e (open details).

Before further acceptance runs, preserve the shared test extension registry,
verify the exact missing target read-only, and remove only this stale local
registration through a scoped recoverable operation. Do not alter the user's
personal profile or the current remote0.22.2 extension. Cleanup is pending;
no claim that this warning is already removed.
