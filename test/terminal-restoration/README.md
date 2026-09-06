# Vibe-coded regression probe for an apparent VS Code reload/close bug

Independent base: unmodified Insiders `1512d0c4bf14ee644cf3e8617930beae20999e00`.
No production changes and no Terminal Sessions dependency.

The combined-candidate GUI suite lost a mixed terminal layout when it closed
a newly reloaded renderer before the GUI had restored. The settled-window
case passes after requiring actual visible topology rather than old SQLite
state. This probe investigates whether rapid reload/close is independently a
product defect. The corrected native-close probe is now red on upstream:
three panel terminals become one after reopening. See
[evidence and upstream research](rapid-reload-close-regression.md).

The minimal sequence creates three native tmux-backed panel terminals using
the GUI, reloads through the Command Palette, closes the new renderer using
the native close shortcut without waiting for restoration, and reopens the
same profile. It requires three visible terminals and exactly three tmux
clients. The three terminals intentionally share one tmux session. There is
no forced kill between the GUI close and reopen.

Run on the configured ArchSurface test account using the shared GUI harness:

```bash
VSCODE_TEST_MODE=reload-close-during-startup \
VSCODE_NATIVE_HANDOFF_BASE="$HOME/choose-a-fresh-evidence-directory" \
VSCODE_BINARY=/absolute/path/to/code-oss \
VSCODE_LAUNCHER=/absolute/path/to/bin/code-oss \
bash native-tmux-bidirectional-restart.sh 19520
```

Preserve evidence, establish an unfixed reproduction, and research upstream
issues/PRs before diagnosis or a fix. Names are markers for inspection, not a
separate title-persistence assertion in this minimized topology probe.
