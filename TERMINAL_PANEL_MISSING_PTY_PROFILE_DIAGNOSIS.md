# Terminal panel missing-PTY profile identity diagnosis

## Captured failure

After `Developer: Reload Window` in Windows VS Code connected to ArchSurface,
panel terminals lost their explicit names and previous tmux-session identities.
The affected shell itself remained alive in tmux; for example it reported
`ts-d46fd9df-24` after restoration.

The capture at
`vscode-win11-wsl-test/archsurface-failure-20260901-181133` showed two distinct
restoration paths at 18:10:34:

- six terminal processes reconnected to their existing persistent IDs;
- five panel entries were expanded from revived IDs and then relaunched through
  the contributed terminal profile.

The latter launches created `ts-d46fd9df-24` through `-28`. Their new index
entries had no prior labels. The earlier concurrent-allocation fix worked: all
five names were distinct. It could not retain the identities that VS Code had
already discarded.

## Extension-independent regression

`terminalProcessManager.test.ts` supplies a restored panel attach target whose
resolved command is `/usr/bin/tmux ... =ts-test-41`, forces attachment failure,
and observes the shell launch configuration passed to the replacement process.

On current Insiders 1.137.0 (`959f7dbd7bd`), the focused test is red:

```text
actual executable:   undefined
expected executable: /usr/bin/tmux
```

## Root cause

`PtyService._buildProcessDetails` returns an `IProcessDetails` /
`IPtyHostAttachTarget` containing the process ID, title, cwd, icon, and related
metadata, but not the resolved `IShellLaunchConfig` that originally created the
persistent process.

Panel restoration calls `TerminalService.createTerminal` with only
`{ attachPersistentProcess }`. If attachment fails,
`TerminalProcessManager.createProcess` clears `attachPersistentProcess` and
continues with the otherwise empty shell launch configuration. Profile
resolution then selects the current default or contributed profile. For a
stateful dynamic profile, invoking the provider again allocates a new logical
session and loses the previous explicit terminal name.

Terminal editors do not have this exact gap because their serialized editor
input retains a copy of the original shell launch configuration for missing-PTY
fallback.

## Fix boundary

The pty host must expose a safe serializable copy of the resolved original shell
launch configuration with the panel attach target. When attachment fails, the
process manager must restore that copy before resolving and launching the
replacement process. The attach-only fields must not be carried into the new
process request.

This is a VS Code restoration defect. Reinvoking a dynamic contributed profile
cannot recover the old provider-specific identity because the public profile
provider API receives no restoration token or previous terminal metadata.

This diagnosis branch intentionally contains no production fix.
