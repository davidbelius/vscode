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

## Scoped cleanup

The missing package was verified read-only and the four-entry local registry
was backed up to `extensions.json.before-stale-0221-20260908T0401Z` alongside
the original. Backup SHA-256:
`13951fa44d14746ccc4520becb0b8be16f6e1116606794aeda210d26f9171186`.
At04:06:55 UTC, real Windows mouse input clicked the detail page's Uninstall
button (receipt f64ab5d04d49476886106b84f0812716). The GUI reported Uninstalled
and requested reload. Read-only verification at04:08 UTC showed only the
three Remote SSH/Explorer entries remain. The stale0.22.1 local registration
was removed; the backup makes the prior registry recoverable. No personal
profile or remote0.22.2 extension was targeted. A fresh run's identity preflight
must still verify the remote payload, and its GUI must be checked for the badge.

Screenshot receipt78f01b1556594e1a94cd22c1176729b4 preserves the uninstalled
detail. The operator finished at04:08:52 with ordinary scoped test cleanup,
not product acceptance. All native RED artifacts remain preserved.
