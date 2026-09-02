# Remote terminal profile payload diagnosis

The remote pty host serializes attach targets in `PtyService._buildProcessDetails`.
Although the persistent process retains its original `shellLaunchConfig`, the
method copies selected fields into `IProcessDetails` and omits that launch
configuration. The desktop missing-pty fallback therefore cannot relaunch the
original tmux command after a Remote SSH pty disappears.

The extension-independent regression on `test/terminal-server-profile-payload`
invokes this serialization boundary and is red on unmodified current Insiders:
`details.shellLaunchConfig` is `undefined`.

The separately observed `createProcess` timeout was a packaging mismatch: an
unmangled `ptyHostMain.js` was copied into a mangled official server. A packaged
pty-host IPC preflight now rejects that artifact. It is not the product-code
cause of the missing payload.
