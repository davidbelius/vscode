# Vibe-coded regression test for an apparent terminal cursor/resize bug

Branch: `test/terminal-cursor-tab-list-resize-current`, directly based on raw
Insiders `1512d0c4bf14ee644cf3e8617930beae20999e00`. No production fix or
diagnosis logging is included. Cause is not yet established.

## Observed GUI failure

Windows 11 → Remote SSH to ArchSurface, with raw-production client/server
`f7de0d02fdfb66cf37722476a2cbfc97a4c4ff3a` (only contributed-focus test files
above raw1512, no production changes). Native operator
`native-cursor-resize-upstream-windows-20260909-r1` passed its own four-cycle
GUI smoke. Terminal Sessions was neither required nor activated. No test
extension, tmux, shell typing, reload or restored process was used.

Opening ordinary bash showed a complete prompt and cursor at column44.
Dragging the primary-sidebar sash by60 and then120 CSS pixels preserved
column44. Restoring its width also preserved the prompt/cursor. Clicking
native + created a second ordinary bash terminal and revealed the terminal
list; the original terminal's cursor moved to column36. Selecting that first
row showed the cursor inside the unchanged prompt. Display scale remained2,
cell width7.5CSS pixels; the563CSS-pixel terminal remained wide enough for
the original330CSS-pixel prompt.

Native physical-screen capture `e182be0188b7415ca1d7a672995e34a2`, inspected
at original resolution, SHA256:
`f191d6cc338bb9a651909371ef8f61f7c0b6a43f6bb8b4a3f94226b78c5750c9`.
The initial-hint widget was not visible on the reselected first terminal;
this shows a cursor problem independent of a visible Copilot hint overlay.
The earlier hint-overlap observation may share this mechanism but that is not
yet a diagnosis. The known contributed-profile focus race is not required.

Workspace evidence: `evidence/native-cursor-resize-upstream-windows-20260909-r1`.
Original Windows profile and Arch case state are retained. Operator cleanup
completed01:24:43UTC September9, with controller2351338/start38003182 and
child2353766/start38022454 gone. An operator exit zero is NOT product acceptance.

## Minimal regression and remaining gates

`cursor-tab-list-regression.py RUN_ROOT` runs inside a new native operator
provided by the common matrix runner. It opens ordinary bash, clicks the
visible native +, and reselects the original row. No preparatory sash drags
are included. It records GUI receipts, native captures and read-only DOM
cursor geometry, requiring the original column with unchanged scale and a
prompt that still fits. It refuses an occupied operator and never replays an
unacknowledged action. Final screenshots still need original-image inspection;
DOM geometry alone is not a visual-content or whole-product acceptance claim.

This new minimal script has not yet run; do not label it RED from the longer
manual sequence. Run it on both enabled raw-production GUI controls. Once RED
is established, perform the regression-stage upstream issue/PR search, create
a separate diagnosis branch, then repeat research using the actual mechanism.
Test any credible solving PR at its exact head before implementing a fix.
Retain the already-recorded hint/DPR PR candidates as untested hypotheses, not
as established matches. Linux → Remote SSH remains user-disabled.
