# Vibe-coded regression test for apparent VS Code missing-PTY editor bugs

This test-only branch is based directly on current upstream Insiders
1512d0c4bf14ee644cf3e8617930beae20999e00. It strengthens GUI coverage for the
existing original-command fallback and static-title fixes; it is not a new
production fix or a newly classified defect. No Terminal Sessions dependency.

The isolated case files here use the shared GUI harness at canonical branch
`tooling/terminal-restoration-harness`, commit155d668a9fa. That harness provides
the native mouse/keyboard adapters, ordinary terminal creation and rename,
Workspace Settings observation, SQLite read-only lookup, process identity,
screenshots and lifecycle helpers. It also includes these same case files and
dispatches them from `native-tmux-bidirectional-restart.sh`. Do not substitute
its installed candidate for the source revision being tested: a manifest must
pin the actual desktop and matching remote server.

Run through the shared runner on ArchSurface with a matching candidate manifest:

```bash
python3 run-restoration-matrix.py harness-candidates/insiders-launch-metadata-current.json \
  --lane local --mode focused \
  --case native-missing-pty-editor-title \
  --case native-buffer-revival-editor-title \
  --run-root "$HOME/missing-pty-causal-local-new" --detach
```

Repeat with `--lane windows-remote` and a fresh root, sequentially. This example
manifest pins integrationf884968bbeef, not unmodified upstream. The fresh
automated GUI qualifications are pending; the evidence/helper unit REDs are
not themselves an unfixed VS Code GUI RED. Existing isolated source-regression
branches for the original defects remain separate and retained.

## Causal invariant

Create an explicit native tmux profile while ordinary bash is the default;
rename in the GUI and move into an editor. Disable persistence in Workspace
Settings after creation, then close Settings with Escape. Assert saved editor
title, original executable/arguments, process and shell identities before
normal close. Before reopening, prove the old client is gone and the same
original shell and saved editor remain. After reopening, require exactly one
correctly named editor, a new single client on the same pane/shell/cwd, and an
actual failed-attachment warning tied to the old saved ID/PID. Do not require
the replacement non-persistent editor to serialize again.

No tmux detach/kill or database mutation is used as a test stimulus. The old
ordinary buffer-revival case is preserved separately; its pass cannot establish
that missing-PTY fallback ran. Initial-content screenshots are retained and
must be inspected. Windows OS capture does not focus/redraw/input; the shared
launcher still sends its normal Escape after workbench readiness.

The earlier Windows blank-surface description was withdrawn11:21UTC after
re-opening the original retained images: they show the complete prompt, and
workspace hashes match ArchSurface originals. This was a mistaken visual
interpretation, not an established product defect. Do not infer GUI content
from an earlier prose summary instead of inspecting the actual frame. See the
workspace `missing-pty-initial-output-observation-20260908.md` correction.
