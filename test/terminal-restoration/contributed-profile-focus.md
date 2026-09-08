# Vibe-coded regression fixture for an apparent VS Code terminal-selection bug

Status: reduction in progress; no independent upstream RED has been established.
This branch is based directly on unmodified Insiders
`1512d0c4bf14ee644cf3e8617930beae20999e00`, without other restoration fixes.

The Stable Windows Remote-SSH freestyle run observed a newly created Persistent
Session remaining inactive twice. An Insiders control with Terminal Sessions
disabled and the built-in JavaScript Debug Terminal selected the new terminal
correctly. That control is not evidence of a VS Code regression.

The fixture contributes plain bash and tmux profiles using only the public
`TerminalProfile` API. It has no Terminal Sessions code, persistence listeners,
commands, storage, configuration changes, focus calls, or artificial delays.
Use it only with an open folder and an isolated Linux backend/profile.

Package from `fixtures/contributed-profile-focus` with:

```bash
zip -X /absolute/fresh/output/contributed-profile-focus-0.0.1.vsix \
  '[Content_Types].xml' extension.vsixmanifest extension/package.json extension/extension.js
```

GUI reduction procedure:

1. Disable Terminal Sessions and open an isolated folder with ordinary bash as
   the default terminal. Record client, server and fixture hashes.
2. Use View: Toggle Terminal to create ordinary bash.
3. Use the terminal panel's native dropdown to select Regression Bash Profile.
4. Capture the GUI immediately and after settling without changing selection.
   Assert the new terminal is selected, not merely present in the list.
5. Repeat creation with Regression Tmux Profile and inspect after each action.
   Verify the tmux process/session identity separately from visible selection.
6. Preserve native input receipts, screenshots, logs and workspace state. A
   passing reduced control does not resolve the original Terminal Sessions
   observation. Do not change production code until the boundary is proven.

Minimal assertion and upstream research will follow a demonstrated independent
failure. The existing shared GUI operator supplies native mouse/keyboard input;
DevTools is read-only. The fixture must not leak into unrelated acceptance runs
or the user's personal extension installation.
