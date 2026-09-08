# Vibe-coded regression fixture for an apparent VS Code terminal-selection bug

Status: minimal Windows GUI reproduction and independent upstream source RED
established; no production fix yet.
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

The independent source assertion on commit7d2f097409dd22d13ff7de10410c8aafc5ae45ca
failed as intended in source-contributed-profile-focus-red-20260908-r2 at
20:41:16UTC. Compilation, layers and other source suites passed. See the
observation and upstream-search notes for the twice-repeated plain-bash GUI
failure, actual input IDs and historical issue#125125. The GUI reduction used
the current f884 integration with Terminal Sessions disabled; the independent
source RED used unmodified upstream production code. Do not conflate those
two provenance claims.

The existing shared GUI operator supplies native mouse/keyboard input;
DevTools is read-only. The fixture must not leak into unrelated acceptance runs
or the user's personal extension installation.

## Automated GUI gate

The shared matrix now has `native-contributed-profile-focus`. It seeds ordinary
bash and creates two plain-bash profiles from the native dropdown. After each
creation it observes the exact visible row count, active row and terminal
keyboard focus, without clicking the newly created row. The existing TS rename
setup does make that corrective click; it was valid rename setup, but therefore
did not cover this new selection invariant.

The scenario uses a manifest-pinned, frozen fixture VSIX and uninstalls only
its own temporary installation at cleanup. The native launcher disables TS.
All mouse and keyboard input uses the existing qualified platform adapters.
Full matrices now require this fixture and the added scenario; old frozen
matrix passes do not claim coverage of the new invariant. Run through:

```bash
python3 run-restoration-matrix.py harness-candidates/insiders-launch-metadata-current.json \
  --lane local --mode focused --case native-contributed-profile-focus \
  --run-root /home/vscode-patch-agent/contributed-profile-focus-local-FRESH --detach
```

Use `--lane windows-remote` with a different fresh evidence root for Windows.
This example candidate is the existing integration, not raw upstream; record
the manifest's exact identity for every result.
