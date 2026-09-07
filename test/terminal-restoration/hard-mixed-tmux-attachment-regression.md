# Hard mixed terminal-revival tmux attachment regression

This is a native VS Code regression case: no Terminal Sessions extension is
installed or enabled. `tmux` is only the observable process which survives the
desktop's hard exit.

## Scenario

1. Start three terminals with one shared native tmux session.
2. Move the first two terminals into terminal-editor tabs using VS Code's
   native commands; leave the third in the panel.
3. Hard-close the desktop main process, preserving the pty host.
4. Reopen the same workspace and wait until restoration settles.

## Required invariant

The restored topology is one panel terminal and two terminal-editor tabs, and
the shared tmux session has exactly three attached clients. The process-client
count is essential: a plausible restored layout alone can hide a terminal that
was recreated without reconnecting to its persisted process.

## Automated GUI reproducer

The portable, extension-free test lives with the shared restoration harness:

```bash
VSCODE_RESTART_MODE=hard \
VSCODE_TEST_MODE=mixed-id-collision \
VSCODE_NATIVE_HANDOFF_BASE="$HOME/vscode-hard-mixed-regression" \
native-tmux-bidirectional-restart.sh 19702
```

It drives the native UI, checks the post-restart layout, and calls
`assert_exact_native_clients 3` against `native-handoff-19702`.

## Observed release-line result

On 2026-09-07 the test failed on Stable integration
`929a75ede5693a27479252c3a79355b8974e862f`: the layout showed panel `3` and
editor IDs `1,2`, while tmux had only two attached clients. The same test passed
on the current Insiders integration package built from
`08553e67e096bcc1829af629388971f704119806`. This is therefore a
Stable-only integration/backport divergence until diagnosis proves otherwise.
