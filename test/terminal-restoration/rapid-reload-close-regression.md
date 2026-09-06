# Vibe-coded regression test for an apparent VS Code reload/close bug

## Demonstrated result

On 2026-09-06, unmodified Insiders production code at
`1512d0c4bf14ee644cf3e8617930beae20999e00` (packaged control ade8b90918)
restored one panel terminal instead of three after:

1. Creating three native tmux-backed panel terminals through the GUI.
2. Running Developer: Reload Window through the Command Palette.
3. Closing the newly created renderer through native Alt+F4 before waiting
   for terminal restoration.
4. Waiting for the original desktop PID to finish normal shutdown, then
   reopening the same profile/workspace.

There is no Terminal Sessions dependency, Save Workspace As, editor terminal,
or forced process termination between close/reopen. The three terminals
intentionally attach to one tmux session. The assertion requires three visible
panel terminals and exactly three clients. Observed final stored and visible
topology was `panel=1 editor=none`; a GUI screenshot confirms it.

Independent regression branch: `test/terminal-reload-close-during-startup`,
commit `35d36059c26`, worktree `/home/dev/vscode-test-reload-close-current`.
Evidence: ArchSurface `~/vscode-native-rapid-close-upstream-20260906-r4`, with
`artifacts/observed-after-reopen.png` and the sibling `-trace.log`.
Run r4/tool53954 completed exit1 with the explicit topology assertion failure.

Earlier attempts are **not** product reds: r1's renderer shortcut was ignored
before keybindings existed; r2/r3 aborted at a premature GUI inspection. The
current test uses the OS close action, observes normal desktop exit, and
reaches the actual restoration assertion.

The combined-candidate stress failure that motivated this probe also exposed
a harness readiness gap: local checks accepted old SQLite layout while the
GUI was still blank. Its settled-window counterpart passes after requiring
visible topology. That does not dismiss the independent rapid-close failure.

The same minimized test is now being checked against candidate integration
`2e6e8d3254163d76dc06ec1b2e00c3c2143cc6b2`; a new production fix is not yet
justified until that comparison and diagnosis are complete.

## Regression-stage upstream research (2026-09-06)

Searched GitHub web and REST issue/PR search for terminal loss on reload plus
close, startup/shutdown races, restoration and terminal-persistence. Narrowed
REST searches to title/body and terminal-persistence labels to exclude the
many unrelated agent-session results. No PR found claims to fix this exact
ordinary-terminal single-window rapid-reload-close loss. Repeat the search
after diagnosis using the identified code path.

Only the most relevant nearby work is retained:

### [PR #188191](https://github.com/microsoft/vscode/pull/188191)

- problem: Local terminal initialization waiting for complete window restoration prevented opening some older Remote SSH workspaces.
- similarity: Both concern terminal initialization ordering during workbench restoration.
- difference: Its linked [issue #8586](https://github.com/microsoft/vscode-remote-release/issues/8586) concerns SSH connection timeout, not closing a local renderer during startup and losing its saved layout.
- verdict: not same bug (its merged commit e9af68ea02b is already an ancestor of the failing Insiders base).

### [PR #307472](https://github.com/microsoft/vscode/pull/307472)

- problem: Closing one of several windows can terminate PTYs used by another window.
- similarity: Both concern terminal lifetime when a window closes.
- difference: Its proposed guard runs only when other windows remain, whereas this reproducer closes the sole test window while it is restoring.
- verdict: not same bug (head 1fbe665d0507023b0c5ca6fded27797292bd5fdf does not claim to handle this scenario).

Also inspected [PR #312482](https://github.com/microsoft/vscode/pull/312482),
head `1ac34e230de24df25680f2fa88a138a5815c501f`: it introduces opt-in daemon-backed
stateful terminals via a new command rather than fixing this ordinary-terminal
layout-restoration sequence. It is not a candidate patch for this reproducer.
No candidate PR test has been skipped for a PR claiming this demonstrated fix.

## Remaining gates

Compare the current integration; diagnose separately if still red; repeat
upstream research; test any credible PR before writing a fix. All independent
fix, integration, Insiders/Stable and three-environment GUI gates, plus the
outer Windows freestyle gate, remain required. This document is not an
acceptance report or a claim that every reported terminal loss has this cause.
