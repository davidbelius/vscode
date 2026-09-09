# Vibe-coded bug fix for an apparent VS Code terminal-list resize bug

Independent branch: `fix/terminal-tab-list-transient-resize-current`, based
directly on raw Insiders1512d0c4bf14ee644cf3e8617930beae20999e00, with only
the isolated cursor regression history and this production change. No other
terminal-restoration fix or diagnosis instrumentation is included.

The visible cursor displacement is a known Readline bug. Its upstream fix
passed both controlled shell tests and the actual Windows Remote-SSH GUI
regression. That private dependency was used only for diagnosis; it is not
required by or shipped with this VS Code change. See
`cursor-tab-list-diagnosis-20260909.md` for upstream report/fix comparisons.

VS Code triggers the defect by temporarily allocating half the terminal
panel to a newly visible list, then restoring the intended list width. The
source regression on raw production confirms terminal widths654→350→580
when the final width should simply be580. All six left/right and
default/narrow/saved-width cases fail at the intended assertion;1197 other
checks pass,15 are pending. Evidence: source-cursor-tab-list-red-20260909-r2,
completed04:48:23UTC. The first fixture-setup failure is separately retained.

The fix passes the final saved/default size directly to SplitView.addView
when revealing the list. Initial construction retains its existing sizing
behavior. It adds no debounce, delays, prompt rewriting, shell changes,
terminal replacement or new storage state. This removes the unnecessary
resize trigger; it is not a general Readline fix for arbitrary user resizes.

Source gate PASS at04:54:04UTC on September9 for
bea1e03ff38b1e09c1869432e83aac9bdc0a88b2. Typechecking, layer checks,
transpilation and all three Electron suites passed:1203 terminal-suite checks
including all six new resize cases, with15 upstream pending tests; the separate
storage and extension-host suites passed10 and3 checks respectively. Evidence:
`evidence/source-cursor-tab-list-fix-20260909-r1/`. The controller and child
have exited. This is not packaged-GUI acceptance.

Required next gates: independent local/Windows GUI checks using the original system
Readline; full Insiders integration; Stable backport and its full enabled
matrix; fresh Windows freestyle and exact personal handoff. Linux→Remote SSH
remains user-disabled. No personal installation or launcher is changed.
