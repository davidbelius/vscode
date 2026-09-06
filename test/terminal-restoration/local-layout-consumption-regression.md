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

