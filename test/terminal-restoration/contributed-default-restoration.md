# Vibe coded regression test for an apparent VS Code bug

Observed September13,2026 in Windows→Remote SSH freestyle on Stable63bb58a:
setting Persistent Session as the default profile, creating/renaming a panel,
splitting and moving the second terminal to an editor, then Reload Window
replaced the panel with a newly created session. Full close/reopen did so again.

This independent regression branch starts at raw Insiders1512d0c4bf1 and adds
no production fix. The source test asks the real profile service to preserve
an attachPersistentProcess target despite a contributed default. The control
case still expects a new empty launch configuration to select that default.

The GUI reduction uses only the public-API Regression Bash Profile fixture:
select it as default in the GUI, open one panel, rename it retained-panel,
type a marker, Reload Window, and then full native close/reopen. Compare exact
visible labels with the before state and retain original screenshots. No
Terminal Sessions, duplicate names, split, editor move or tmux is required by
this proposed reduction; its RED remains to be demonstrated, not assumed.

The shared runner case is native-contributed-default-restoration. Both enabled
lanes must run on unfixed Insiders before diagnosis/fix acceptance. Linux→SSH
is skipped by user request. Source and GUI test results are pending.

After RED, search upstream issues/PRs; then create a separate diagnosis branch,
repeat the search with the demonstrated mechanism, and test any claimed fix
before implementing our own independent Insiders fix. Stable comes later.
