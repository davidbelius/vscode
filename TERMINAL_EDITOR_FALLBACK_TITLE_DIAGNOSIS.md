# Terminal editor fallback loses explicit title

Captured Windows-to-Remote-SSH state showed three renamed persistent terminals
before restart: editor terminals `a` and `b`, and panel terminal `c`. The pty
snapshot and terminal-editor mementos contained all three explicit titles.

On restart, the panel terminal reattached and retained `c`. The terminal editor
PTY claims failed (`Could not find pty 59/60`), so VS Code used the existing
missing-PTY fallback and relaunched the serialized tmux commands. The relaunch
configuration still contained the generated names `david#5` and `david#6`.
Those values replaced the correctly serialized editor titles `a` and `b`.

Cause: `TerminalInputSerializer` stores the editor title separately from the
fallback `shellLaunchConfig`, while the fallback process creation derives its
initial title from `shellLaunchConfig.name`. The fallback must use the explicit
serialized title when `titleSource` is API/rename.

Evidence is preserved in
`/workspace/vscode-win11-wsl-test/archsurface-failure-20260831-224558`.
