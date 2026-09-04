# Remote Save Workspace Reconnect Diagnosis

This is a vibe-coded diagnosis of an apparent VS Code bug reproduced by the
Terminal-Sessions-independent GUI test on current Insiders.

## Reproduced sequence

The Windows 11 GUI test opened a Remote-SSH folder using client and server
commit `0fb6ef6a82a8695f03c655b5941a6799811fbe4c`, then selected **File > Save
Workspace As...**. The captured renderer log records this sequence at the
transition:

1. The local extension host exits normally after receiving the renderer's
   terminate message.
2. The Remote-SSH management socket closes with WebSocket code 1006.
3. `ManagementPersistentConnection` starts its reconnect loop and invokes
   `resolveAuthority(ssh-remote)`.
4. Authority resolution fails after 1 ms with `Cannot resolve authority`.
5. The reconnect loop classifies this unknown error as permanent and gives up.

## Source path

`NativeWorkspaceEditingService.enterWorkspace()` stops all extension hosts
before changing workspace identity. For a remote window it later calls
`hostService.reload()` instead of restarting those hosts in the existing
renderer.

Stopping the local extension host also removes the process that hosts the
Remote-SSH authority resolver and owns the SSH tunnel. When the tunnel closes,
`NativeExtensionService` handles the connection's `onReconnecting` event by
calling `_resolveAuthorityAgain()`. That reaches
`_resolveAuthorityOnExtensionHosts()`, finds no local-process extension-host
manager, and throws `Cannot resolve authority`.

The important ordering is therefore:

```
stopExtensionHosts
  -> Remote-SSH resolver/tunnel exits
  -> management connection reconnects
  -> resolveAuthority has no local extension host
  -> permanent reconnect failure
  -> intended remote-window reload occurs too late
```

## Cause

The reconnect loop explicitly retries
`RemoteAuthorityResolverErrorCode.TemporarilyNotAvailable`, but
`_resolveAuthorityOnExtensionHosts()` represents the expected, transient
absence of extension hosts with an untyped `Error`. The reconnect loop treats
every unknown error as permanent. The bug is therefore the error
classification at the lifecycle boundary, rather than workspace saving or
Remote SSH itself.

The smallest likely correction is to classify the empty extension-host set as
temporarily unavailable. That preserves existing stop, veto, storage-migration,
and reload semantics while allowing the existing reconnect policy to retry.
It should also cover other triggers that restart a resolver extension host.
This diagnosis branch intentionally does not implement that change.

## Post-diagnosis upstream search

A second search used the diagnosed symbols and ordering: `stopExtensionHosts`,
`NativeWorkspaceEditingService`, remote authority resolution, and opening a
multi-root workspace. It found no issue or pull request that identifies this
exact stop-before-reload race, and no upstream PR claiming to fix it. Therefore
there is no candidate upstream patch to test before implementing the minimal
correction independently.
