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

The same minimized test **passes** on candidate integration
`2e6e8d3254163d76dc06ec1b2e00c3c2143cc6b2` (ArchSurface
`~/vscode-native-rapid-close-integration-20260906-r1`, tool94580 exit0).
It is therefore already covered by the combined candidate; do not count it as
a new required production fix without diagnosing a remaining failure. Retain
the regression and determine its relationship to existing fixes. The original
mixed SaveAs sequence also needs classification without forced cleanup.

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

## Windows editor variant (2026-09-06)

The editor variant remains red on the combined candidate: create three native
tmux-backed terminals, move the third into the editor area, reload, close the
new renderer with native Alt+F4, wait for the original desktop to exit normally,
and reopen. The two panel terminals return but the editor terminal is missing.
Candidate evidence: `~/vscode-native-rapid-close-mixed-windows-integration-20260906-r1`.

The failure also reproduces on unmodified Insiders with an already-saved
workspace file, removing Save Workspace As from the action sequence entirely.
Set `VSCODE_RAPID_CLOSE_MIXED_WORKSPACE=1` and
`VSCODE_RAPID_CLOSE_INITIAL_WORKSPACE_FILE=1`. Upstream evidence:
`~/vscode-native-rapid-close-editor-windows-upstream-20260906-r1`.
The final stored and visible topology is `panel=1,2 editor=none` instead of
two panel terminals and one editor terminal. Neither test enables Terminal
Sessions. Isolated Windows logs and workspace databases are preserved locally
under `evidence/rapid-close-editor-windows-upstream-20260906-r1`.

Diagnosis branch: `diagnose/terminal-editor-close-during-startup-current`, based
on integration `2e6e8d3254163d76dc06ec1b2e00c3c2143cc6b2`. The pending-attachment
serialization path is a hypothesis, not a confirmed cause. No fix or Stable
backport for this remaining failure has been accepted.

### Additional regression-stage research

Searched upstream issues/PRs for editor shutdown, terminal editor closing, and
restoration shutdown. No candidate claims to fix this exact normal GUI-close
failure. The following nearby results were checked; neither warrants applying
its patch as a claimed solution to this regression:

#### [PR #96820](https://github.com/microsoft/vscode/pull/96820)

- problem: Undefined deserialized editors in the MRU list could throw during shutdown and prevent closing the window.
- similarity: Both involve editor restoration state during window shutdown.
- difference: This PR filters undefined MRU entries, whereas our window closes successfully but loses a terminal editor.
- verdict: not same bug (merged in 2020; linked issue #96725).

#### [PR #331860](https://github.com/microsoft/vscode/pull/331860)

- problem: Startup profiling could exit before storage had flushed.
- similarity: Both involve saving state when a recently started window exits.
- difference: Its storage flush is specific to profiling and deliberate nativeHost.exit, neither of which our normal GUI-close reproducer uses.
- verdict: not same bug (does not change ordinary startup/shutdown).

## Remaining acceptance gates

Compare the current integration; diagnose separately if still red; repeat
upstream research; test any credible PR before writing a fix. All independent
fix, integration, Insiders/Stable and three-environment GUI gates, plus the
outer Windows freestyle gate, remain required. This document is not an
acceptance report or a claim that every reported terminal loss has this cause.
