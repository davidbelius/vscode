# Vibe coded regression for an apparent Stable backport/integration bug

This is not currently classified as another upstream VS Code bug. It is
Terminal Sessions-independent. No production fix has been made.

## Native GUI reproduction

Actual Stable5c2e8e2eb17082abeae7f45c689eb36ee9c9b8f1, local native operator
`~/persistence-reload-control-stable-local-20260908-r1`:

1. Disable persistent sessions through native Workspace Settings.
2. Create ordinary bash. Its backend creation flag is shouldPersist=false.
3. Re-enable persistence in Workspace Settings, keeping that bash open.
4. Use the native profile picker to create two tmux terminals, rename a and b.
   Both backend creation flags are true; original sessions have one client each.
5. Reload Window. Do not create/rename/move another terminal afterward.

Before-reload captured02072faf3054639a865a6b48ed6be3e shows bash,a,b.
The after-reload labelling check fails after its bounded observation window;
capturef8c5b2a4466f4858b8a0c999f7e67820 at14:27:18UTC shows only ordinary bash.
Both original tmux sessions have zero clients, while panes%1779/%1780 and
shells1783409/1783774 survive with unchanged cwd. No normal-close continuation
was performed after that failure. Original images were visually inspected.

Evidence: `evidence/persistence-reload-control-stable-local-20260908-r1/`,
including all native input receipts, settings/captures, exact original-session
snapshots, the failed control result, creation-policy records and a read-only
SQLite backup. The complete original profile remains on ArchSurface. Scoped
operator cleanup finished14:29:58; its clean operator exit is not a product pass.

The identical checked GUI control PASSED on Insidersf884 in both local and
Windows→SSH, including Reload and full normal close/reopen. See
`stable-readiness-guard-composition-audit-20260908.md`. The actual Stable
Windows control is still pending. Linux→SSH remains user-disabled.

## Isolated regression branch

Canonical branch `test/stable-nonpersistent-neighbor-current`, worktree
`/home/dev/vscode-stable-nonpersistent-neighbor-test`, direct base the actual
affected Stable integration5c2. This is a test-only branch for a downstream
composition defect, not an independent upstream fix branch or an upstream RED.

The branch retains the native GUI control and adds one source assertion:
an ordinary, fully allocated, intentionally non-persistent terminal must not
prevent a different persistent terminal's valid layout from being published.
It supplements rather than replaces the pending-restoration regression.
Source execution is pending; do not claim source RED from inspection alone.

Required next gates: actual Stable Windows GUI result; source RED on the
affected candidate and upstream/Insiders controls without inserting our faulty
guard; first upstream research; separate diagnosis; second research; correction
of the independent Stable backport composition from verified Insiders behavior;
focused/full enabled Stable gates and final Windows freestyle/handoff. Preserve
the separate paired-snapshot backport audit and local panel-paint observation.
