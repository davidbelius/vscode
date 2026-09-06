# Vibe-coded fix for an apparent VS Code incomplete terminal revival bug

Independent Insiders branch: `fix/terminal-panel-incomplete-revival-current`.
Current candidate: `b63e9f4cc483306cf4fcb09b501a6fbddb928ac5`.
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
resource tasks before bundling. Resume92053 is running on the same checksummed
canonical source. The matching server build is prepared but not run yet.
Windows GUI regression, Insiders integration and full matrices, Stable
backport/full matrices, and the Windows freestyle acceptance loop remain
pending. No personal installation or Stable branch has been updated.
