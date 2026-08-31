# Missing revived terminal editor PTY diagnosis

## Observed failure

A Remote-SSH window restored two terminal editor tabs, but both tabs reopened as
ordinary shells instead of their original tmux-backed processes. The remote tmux
sessions remained alive and detached.

The captured client log reported:

```text
Attach to process failed for terminal [{"id":54,...,"title":"a",...,"findRevivedId":true}]
Attach to process failed for terminal [{"id":60,...,"title":"workspace#2",...,"findRevivedId":true}]
```

The remote pty host concurrently reported:

```text
Could not find pty 73 on pty host
```

This reproduces without Terminal Sessions by creating any terminal editor with
a non-default executable and arguments, persisting its editor input, making its
saved persistent PTY unavailable, and deserializing the editor input.

## Cause

`TerminalInputSerializer._toJson` persists the terminal's persistent-process
ID and presentation metadata, but discards
`instance.shellLaunchConfig.executable`, `args`, `cwd`, and `env`.

`TerminalEditorService.reviveInput` recreates the terminal instance with only
`attachPersistentProcess`. In `TerminalProcessManager.createProcess`, a
failed `attachToRevivedProcess` correctly falls through to process creation,
but the original launch configuration no longer exists. Profile resolution
therefore substitutes the user's default shell.

The fallback itself works; its input is incomplete.

## Regression invariant

Serialized terminal-editor state must retain a serializable fallback launch
configuration. When the persistent PTY cannot be attached, VS Code must recreate
the original executable, arguments, environment, and working directory instead
of silently launching the default shell.

The focused test is
`src/vs/workbench/contrib/terminal/test/browser/terminalEditorSerializer.test.ts`.
It is independent of Terminal Sessions and is red on the unfixed Insiders
integration branch.

