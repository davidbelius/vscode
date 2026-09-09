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

Local packaged GUI regression PASS05:18:53UTC, original column44→44 with
unchanged scale and the complete prompt still fitting. Run:
`native-cursor-tab-list-fix-local-20260909-r1`, with its own four-cycle smoke.
Original-resolution final PNG was inspected and shows the cursor after the
complete prompt, not inside it; SHA256
`d96024dc925810c6afcaf2f298978eb43c7f427b78132bede0c4e7811c22fb73`.
System Bash and Readline hashes remain the original diagnostic baseline;
both actual Bash processes2463749/2463837 mapped the system Readline library.
Windows packaged GUI PASS05:52:57UTC on the exactbea1 client/matching server:
`cursor-automatic-fix-windows-20260909-r1`, final cleanup05:53:04. The unchanged
regression records44→44, same scale and prompt fitting. Original physical PNG
shows the cursor after the complete prompt, SHA256
`f1f724663ac58a263c90177ef345b35a8d2736d17087027e656b56df85875cfb`.
The ordinary `/bin/bash` profile has no private Readline dependency override.
Raw-production automatic Windows r2 is RED44→36 with original physical PNG
SHA256`d0501d8b27537282c0c015b7664e554b97ef23618dc1a669de46bdcdf67bfab8`.
The new shared full runner also executes this exact native regression before
all33 pre-existing dispatcher cases. Automatic local qualification passed
05:30:36. The Windows foreground harness failure/repair is retained separately;
it does not weaken the cursor oracle or count as a product pass.

The27-fix Insiders integratione2db3a2bc771fab9264e42e8dac669369c65b6fb
passed the full34 checks in both enabled GUI lanes: local07:02:06UTC and
Windows RemoteSSH08:33:33UTC on September9, with smoke, frozen-input checks
and cleanup. Receipts are under`evidence/cursor-tab-list-integration-full-local-20260909-r1`
and`evidence/cursor-tab-list-integration-full-windows-20260909-r1`.

Required next gates: independent Stable backport and its full enabled
matrix; fresh Windows freestyle and exact personal handoff. Linux→Remote SSH
remains user-disabled. No personal installation or launcher is changed.
