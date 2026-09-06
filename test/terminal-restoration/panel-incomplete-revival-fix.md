# Vibe-coded fix for an apparent VS Code incomplete terminal revival bug

Independent Insiders branch: `fix/terminal-panel-incomplete-revival-current`.
Current runtime candidate: `2689ba4015d5b5de88cc4e7733dfcdd487eae6fa`.
Direct upstream base: `1512d0c4bf14ee644cf3e8617930beae20999e00`.
This branch contains no other terminal-restoration production fixes.

See `panel-incomplete-revival-diagnosis.md` for the upstream GUI RED, source
regressions, separate diagnosis branch, and both upstream issue/PR searches.

## Candidate behavior

- Shutdown waits for pending restored processes within the existing2000ms
  deadline; a disposed terminal does not keep that wait alive.
- Backend readiness now follows restored-process readiness. Persistence cannot
  snapshot an incomplete attached-PTY map before that point.
- Both backends retain the previous buffer/layout recovery records instead of
  deleting them as soon as server processes have been revived.
- The first complete layout save refreshes process state before replacing the
  retained layout, so retaining the fallback is not permanent stale-state reuse.
- A cancellation token prevents a timed-out serialization response from writing
  storage. Cancellation while waiting for backend readiness sends no late RPC.
- Layout publication is suppressed while restoration or attachment is pending.

These are candidate changes, not a claim that all races are fixed. Integration
with the existing atomic persistence and shutdown-layout fixes still needs
review and testing; diagnosis logging is not included on this branch.

The initialization-cancellation review obligation now has a focused test: the
earlier candidate published backend readiness after shutdown (clean RED,
tool20968). Commit2689ba4015d adds cancellation checks after replay and
performance-mark awaits. All16 focused tests passed afterward (tool44031).
This is additional coverage of the candidate, not a separately numbered defect.

## Verified checks

- Four original regression assertions failed on upstream behavior: two shutdown
  attachment timings, empty pending layout publication, and actual remote
  backend removal of recovery records before attachment.
- Candidate full client typecheck, valid-layers-check, and transpile passed
  (tool14585, exit0). Initial fixture typing errors were corrected beforehand.
- Candidate TerminalService and real remote-backend unit suites:15passing.
  Includes readiness cancellation, late serialization cancellation, and
  successful replacement of retained records.
- Local Linux source GUI probe13934 passed: three explicitly named native tmux
  terminals, normal close, reopen, immediate normal close, reopen. Exact count,
  full names, and three tmux clients were checked; final screenshot inspected.
  Evidence: `evidence/panel-revival-independent-local-r1/` and Arch
  `~/vscode-native-panel-reopen-close-local-independent-20260906-r1`.
- Linux → Remote SSH: SKIPPED (user-disabled).

## Pending gates

Windows independent build82128 stopped because the fresh source subtree lacked
the generated codicon font. The staging helper now runs the upstream generated
resource tasks before bundling. Resume92053 completed successfully at21:37:50
UTC+02, packagingb63e9f4cc48. The latest2689ba4015d changes only TerminalService
production code relative to that package. Refresh7188 verified all295 baseline
core files and is compiling the new core, preserving the old core and metadata.
The matching2689 server source is prepared but its build has not started.
Local GUI r2 on2689 completed PASS: all three named terminals survived normal
close, reopening, immediate close during revival, and reopening again.
Artifacts: Arch `~/vscode-native-panel-reopen-close-local-independent-20260906-r2`.
Windows GUI regression, Insiders integration and full matrices, Stable
backport/full matrices, and the Windows freestyle acceptance loop remain
pending. No personal installation or Stable branch has been updated.

## Independent Windows rejection — 2026-09-06

Refresh7188 and matching server build14529 completed successfully on2689.
Source40996 verified that exact candidate: typecheck, layer checks, transpile,
and16 unit tests passed. Upstream test7a3 also typechecked and transpiled;
run12107 produced all four intended RED assertions after the fixture type fixes.

Native Windows GUI run87036 nevertheless FAILED. Three named terminals were
created; after normal close, reopening, another normal close4s after renderer
readiness, and reopening, both visible and stored panel counts were one.
The inspected screenshot shows one fresh `tmux - workspace` terminal. A copied
workspace database contains Check remote21/22/23 and fresh tmux25, rather than
the three original named terminals. This is not a passing independent fix.

Evidence: `evidence/panel-revival-independent-windows-r1/`. The database copied
after the failure is observational evidence; it is not a seeded test input.
The original GUI and server evidence remain on Arch/Windows.

Iterative diagnostic branch `diagnose/terminal-panel-revival-candidate-current`
at0224842c601 is based on the rejected independent candidate2689 and adds only
logging. The original integration-based diagnosis branch remains preserved.
The extra trace covers recovery reads, readiness, snapshot request/response,
layout writes, and shutdown. No new numbered defect is assigned yet: determine
whether this is an unhandled part of the same race before changing the fix.

Additional regressionf76fdc18c3c (`test/terminal-save-workspace-early-close-current`)
checks that shutdown just after attachment pairs the new process IDs with the
new layout. Upstream4521 typechecked, transpiled, and produced five expected
RED assertions. The rejected candidate plus this test,6665abb99e5, also fails
the new assertion (23707): saved process IDs8/9/10, saved layout5/6/7.

Research repeated2026-09-06 after this reduction: GitHub API queries scoped to
`repo:microsoft/vscode`: `is:pr terminal revival layout` returned only271983
(already reviewed background forcePersist feature); `is:pr "terminal" "revived"
"layout"`, `is:issue "terminal" "layout" "revival"`, and `"terminal"
"persistTerminalState"` returned zero. A web search of shutdown/revival/layout
also found no credible matching fix PR. Keep the existing concise271983
comparison in the diagnosis document; do not add unrelated search hits.

### Candidate trace conclusion

Diagnostic022484 reproduces the loss. In workspace57a7ce25aa15a6dccca139e5c7721ea7
(timesUTC+02),22:05:48.455 reads matching5/6/7. Shutdown begins22:05:51.981
while restoration is pending. The readiness gate correctly waits until
22:05:52.973 and serializes8/9/10 plus background11/12/13. That response is
written22:05:53.149, then willShutdown fires22:05:53.160. No updated layout
write occurs in between: the500ms debounced first save cannot run before exit.
At22:05:58.268 the next window reads buffer8/9/10 but still layout5/6/7.

Thus the original incomplete-process snapshot guard worked in this trace, but
the candidate failed to commit the associated restored layout during shutdown.
The independent fix needs minimum consistent-pair publication infrastructure,
not the wholesale inclusion of another fix branch. Its timeout/cancellation
contract must still preserve the previous complete recovery pair if the new
save cannot finish. Do not merely remove the readiness guard or relax the GUI
assertions. Integration must reconcile this with the existing topology-save
and layout-rewrite fixes rather than duplicate competing save paths.

Evidence: `evidence/panel-revival-candidate-diagnosis-r1/windows-logs/`, especially
`20260906T220545/terminal.log` and `20260906T220555/terminal.log`.
No implementation change beyond6665abb99e5 (new RED test on candidate2689)
has been made yet.
