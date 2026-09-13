# Vibe coded regression test for an apparent VS Code bug

Observed September13,2026 in Windows→Remote SSH freestyle on Stable63bb58a:
setting Persistent Session as the default profile, creating/renaming a panel,
splitting and moving the second terminal to an editor, then Reload Window
replaced the panel with a newly created session. Full close/reopen did so again.

This independent regression branch starts at raw Insiders1512d0c4bf1 and adds
no production fix. The source test asks the real profile service to preserve
an attachPersistentProcess target despite a contributed default. The control
case still expects a new empty launch configuration to select that default.

The GUI reduction uses only the public-API Regression Bash Profile fixture:
select it as default in the GUI, open one panel, rename it retained-panel,
type a marker, Reload Window, and then full native close/reopen. Compare exact
visible labels with the before state and retain original screenshots. No
Terminal Sessions, duplicate names, split, editor move or tmux is required by
this proposed reduction; its RED remains to be demonstrated, not assumed.

The shared runner case is native-contributed-default-restoration. Both enabled
lanes must run on unfixed Insiders before diagnosis/fix acceptance. Linux→SSH
is skipped by user request. Source and GUI test results are pending.

After RED, search upstream issues/PRs; then create a separate diagnosis branch,
repeat the search with the demonstrated mechanism, and test any claimed fix
before implementing our own independent Insiders fix. Stable comes later.

## Initial qualification, September13

TERRA070 local f7de0d02fdf (production-identical to raw1512): PASS20:56:15,
not the proposed RED. Initial profile regression-bash-1 renamed retained-panel;
exact label retained through reload/full reopen. Parent reviewed the original
full-reopen image (marker, history-restored separator and fresh Bash prompt).
This does not establish a local failure. The filename `local-red` is historical
intent, not the outcome.107 harness unit tests and shell syntax passed.

TERRA071 Windows→SSH r1: setup failed21:01:52/status2 before any restart.
Initial created-label proof passed; final palette observation is Rename.
The next one-shot focus check did not produce a retained diagnostic. There is
insufficient evidence to distinguish an observation error from wrong focus;
do not call this a product RED or a proven recurrence of an old harness defect.
Controller and actor dead21:02:07, final collection21:03:34.

Correction in test branch2b10113967e/tooling47c1b47: explicit native Focus
Terminal after rename, bounded read-only focused-label proof with JSONL and
diagnostic screenshot, then marker. This is fixture establishment before the
restart, not a retry, corrective restoration action or weaker title assertion.
Fresh Windows r2 is TERRA072; no unchanged retry. Keep the failed r1 evidence.
One unexpected setup failure in the current rolling30minute window; no formal
frequency trigger. Reassess recurrence if stronger evidence identifies one.

Source unit test remains pending on raw-based9edda8d;2b101139 only changes the
GUI test. No production fix has been implemented.

## Windows minimal RED accepted

TERRA072 r2 failed the restoration assertion at21:09:15UTC; cleanup and
collection completed21:10:19. Original before PNG shows retained-panel -
workspace and the printed contributed-default-marker. Original after Reload
PNG shows regression-bash-1 - workspace and a new empty prompt. The exact
label assertion agrees. Parent reviewed original-resolution images, not just
the runner summary. Preflight verifies matching f7de client/server and public
fixture cd64925f; terminal_sessions_required is false. This establishes the
minimal Windows failure, not a local failure or a diagnosed cause. Full close
was not reached in this minimal attempt because it stops at the first failure;
the preceding full freestyle independently preserved that failure mode.

Evidence: evidence/contributed-default-windows-red-20260913-r2/run-tree/.
TERRA073 is running the separate source regression. Upstream research follows
this RED before creating the diagnosis branch.

## Source RED and first upstream gate — September13,21:20UTC

TERRA073: raw-based9edda8d06c52f44bd9c7750832703365faf19d04 transpiled
successfully; explicit terminalProfileService.integrationTest selection gave
0 passing/1 failing. Both existingProcess and revivedProcess selected the
contributed debug profile instead of undefined; the new-terminal control
selected it as intended. Parent read the original assertion output in
evidence/contributed-default-source-red-20260913-r1/electron.stdout.txt.

Searched GitHub issues and PRs via web search and GitHub search API, scoped to
microsoft/vscode: contributed/terminal/restore, default profile/reconnect,
default profile/restore, attachPersistentProcess/getContributedDefaultProfile,
and contributed/terminal PR titles. Title/body narrowing excluded unrelated
comment matches. No PR claiming to solve this demonstrated restoration
failure was found. This is a bounded search result, not proof none exists.

### [195854](https://github.com/microsoft/vscode/issues/195854)

problem: Remote editor terminals restore using the wrong shell profile.
similarity: Restart replaces the user's intended terminal profile.
difference: The report concerns editor shell restoration, not an extension-contributed default replacing a panel attachment.
verdict: not same bug (identity is not established; closed as duplicate of190749).

### [PR210799](https://github.com/microsoft/vscode/pull/210799)

problem: Embedder terminals need to bypass contributed-profile startup checks.
similarity: The change bypasses contributed-profile selection in terminal creation.
difference: It opts embedder terminals into a bypass and does not handle persisted-process restoration.
verdict: not same bug (merged head36fbbb1e149868ae8c7e360b671822186e6ff94e; not a claimed fix for this reproducer).

Reviewed PR210799's actual three-file diff before excluding it as a candidate.
Issue226878 was also screened: it explicitly says the terminal persists and
reports missing API events, unlike this replacement; excluded from the
comparison list to avoid collecting merely related reports.
