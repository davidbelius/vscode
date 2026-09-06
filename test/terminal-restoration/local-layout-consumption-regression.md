# Vibe-coded regression probe for an apparent local terminal layout race

The source regression is test-only, based on unmodified Insiders
`1512d0c4bf14ee644cf3e8617930beae20999e00`. In branch
`test/terminal-late-panel-layout-loss-current`, commit `b1eec028fbe` holds an
old revival layout RPC pending, persists a newer layout, then completes the
old RPC. The newer storage value becomes absent instead of being retained.
Electron unit run70981 failed at that assertion (not setup); evidence is
`evidence/ts-graceful-panel-anomaly-r2/source-layout-consumption-red.log`.
No Terminal Sessions code is used by this source regression.

The original integration GUI profile lost its stored panel-layout key and
reopened with three editor terminals and an empty panel. This is confirmed
visually, but the source race has NOT yet been causally linked to that run.
Repeated fresh-profile GUI probes have passed so far. The legacy graceful
helper could hard-kill the desktop; corrected test stimuli use native GUI
close plus exact-process exit observation. Do not conflate these findings.

## Regression-stage upstream search — 2026-09-06

Web searches were followed by GitHub REST issue/PR title/body searches for
`getTerminalLayoutInfo` (8 results), `LocalTerminalBackend` (55, both pages
reviewed), `terminal.integrated.layoutInfo` (0), and `is:pr terminal layout
race` (17). Relevant discussions and PR patches were inspected. No PR found
claims to preserve a newer layout from completion of an older consumption
request; therefore no credible competing fix remains untested at this gate.
Repeat the search after runtime diagnosis.

### [PR #117496](https://github.com/microsoft/vscode/pull/117496)

- problem: Switching folders could retain stale terminal layout references after disposing terminals.
- similarity: Both involve terminal layout lifetime across workspace lifecycle transitions.
- difference: This PR clears stale PTY-host layout on disposal rather than protecting a newer storage value from a late revival request.
- verdict: not same bug (historical layout cleanup).

Head `6bca00f4c626cd64f875ae4393af7788e3694113`, merge
`d83895acf799b57b373fb5446743f91610ee9332`; merge is already an ancestor of
our unmodified red Insiders base. Its patch does not claim the tested invariant.

### [Issue #187282](https://github.com/microsoft/vscode/issues/187282)

- problem: Reload/restart failed to reconnect terminals in a 2023 OSS build.
- similarity: Investigation also encountered missing layout information during reconnection.
- difference: Its discussion traces PTY detachment, revived-ID lookup and null parsed process state, not deletion of a newer local storage snapshot.
- verdict: not same bug (based on the documented mechanisms; not evidence against our race).

Issue314132 and scope issue186731 were inspected but excluded from the main
comparison list: rendering/disposal errors and machine-versus-user storage
scope do not match the demonstrated newer-value deletion.

## Diagnosis checkpoint — 2026-09-06

The corrected test-only branch `2a47c91ecd6` passes the client typecheck and
still fails the intended missing-new-layout assertion on unmodified production
code. Diagnostic branch `90704802129` records the controlled sequence:
consume-start(1), stored-new-layout(2), consume-remove(1). It keeps the events
in the assertion message rather than printing unexpected console output.

This is not yet a proven transport-realistic GUI regression. The mock allows
the later RPC to complete before the earlier RPC. The real PTY setter has no
internal await, and same-channel calls normally complete in order. The local
backend can switch from its shared-process proxy to a direct message-port
proxy, which needs investigation before attributing the original failure to
the mocked interleaving. Do not implement a fix solely on that assumption.

Diagnostic packaged desktop `8ffbb3e4ba4` passed a fresh three-hard-restart
GUI replay with final late topology sampling; the screenshot confirms panel
#1 and editor #2/#3/#4. Observed consumption events had equal consumed/current
values. Artifacts: `evidence/local-layout-consumption-diagnosis-r2/`. A native
Alt+F4 close/reopen diagnostic replay is running separately. Neither passing
replay explains the preserved original missing-layout profile.

Follow-up narrow searches for `LocalTerminalBackend layout remove` and
`TerminalLayoutInfo race` returned no web matches. GitHub REST search
`repo:microsoft/vscode is:pr terminal layout storage` returned 20 results.
PR187078's full patch was inspected: it handles absent parsed remote revival
state and adds error/performance logging; it retains the unconditional layout
removal and does not claim to protect newer local layout writes. No new exact
candidate PR was identified. Complete the mechanism-specific research gate
after resolving transport plausibility and the GUI causal link.

## Further runtime and source checks — 2026-09-06

Diagnostic071c replay `~/vscode-layout-storage-diagnosis-hard-20260906-r1`
completed three hard restarts with exact topology checks. Its main-process
storage instrumentation recorded deleted-layout intervals of 632, 653 and
726 ms, each followed by a durable nonempty layout. These are measured
transient gaps, not reproductions of the original persistent loss.

The preserved original PTY log records the consumed layout request/response
at 16:46:42.712, then `getTerminalLayoutInfo` at 16:46:43.999–44.004, and
subsequent nonempty panel-3 writes at 16:46:46.373, 46.627, 48.406 and
49.156. Because consumption precedes returning the original layout, its
unconditional removal alone does not explain deletion after these later
writes. The original lacks renderer/main storage-publication instrumentation,
so PTY replies cannot prove those writes reached SQLite.

Source audit of candidate5c600 also excludes delayed external-change
notifications as the workspace-cache explanation: `WorkspaceStorageDatabaseClient`
uses `Event.None` for external changes. The storage flush delayer is 100 ms,
not a multi-second default. Neither fact proves delivery or disk durability
under the original legacy forced teardown. Keep the original anomaly open;
do not turn the mocked interleaving into a claimed GUI root cause or implement
a speculative fix from it.

## Targeted diagnostic probe (prepared; GUI run pending)

`local-layout-gap-crash-probe.sh` is a local-only diagnostic override for the
native harness's `VSCODE_RAPID_CLOSE_SCRIPT`. It creates and renames a native
tmux terminal via the GUI, then reloads through the GUI. A read-only SQLite
observer waits for the previously present layout key to disappear and injects
one abrupt desktop exit through a validated Linux pidfd. The next GUI reopen
checks the terminal count, attachment count and explicit name.

This deliberately timed crash is diagnostic, **not a GUI acceptance test**,
not a reproduction of the user's normal close action, and not proof of the
original anomaly's cause. The observer never edits VS Code storage. Four helper
tests passed using disposable child processes: exact-profile targeting,
missing initial layout, timeout and target exit. No live probe has run yet.

After the Windows matrix finishes, use a fresh local evidence root and the
071c diagnostic binary, with:
`VSCODE_TEST_MODE=reload-close-during-startup` and
`VSCODE_RAPID_CLOSE_SCRIPT=$HOME/vscode-source-terminal-restore-test/local-layout-gap-crash-probe.sh`.
Do not run it concurrently with a matrix. A missing observed gap is inconclusive,
not a pass or a product failure. Preserve the journal and before/after images.
