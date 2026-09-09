# Vibe-coded regression test for an apparent terminal cursor/resize bug

Branch: `test/terminal-cursor-tab-list-resize-current`, directly based on raw
Insiders `1512d0c4bf14ee644cf3e8617930beae20999e00`. No production fix or
diagnosis logging is included. The later shell-only diagnosis and upstream
Readline fix controls are in `cursor-tab-list-diagnosis-20260909.md`.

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

The unchanged script (SHA256e0518419495ad056d94094fdfa67070f64e8de15931c691c2e2bc57ace31460b)
now ran in both enabled raw-production controls, each after its own GUI smoke:

- Windows `native-cursor-tab-list-upstream-windows-20260909-r1`: RED01:32:46UTC,
  column44→36, same scale, original prompt still fits. Physical final capture
  `8fa1874c16d645d1ab285cae8883c993`, SHA256
  `c1808b733c21661d73953ccff302ed1776d240c1a9e816683a1ed8372b1873bf`,
  inspected at original resolution and confirms the cursor inside the prompt.
  Cleanup01:33:23, controller2357966/start38092005 and child2360252 gone.
- Local `native-cursor-tab-list-upstream-local-20260909-r1`: PASS01:36:00UTC,
  column44→44. Original final screenshotfbcbcc1ed9dd4f9db2a1944bb7f06c97
  shows the cursor after the complete prompt. Cleanup01:37:14,
  controller2361703/start38120197 and child2363769/start38127350 gone.
  Original final PNG SHA256:
  `f7fd0e64b85b3df3cacc879483a2cec213d2569f22cb7f34769231376973f215`.

This separates the initial manual resize controls from the minimal automated
RED. Operator exit success only records cleanup, not acceptance of the failed
regression. Both final records/captures are preserved in workspace evidence.

First upstream research is in `cursor-tab-list-upstream-search-20260909.md`.
PR334344 is a credible remote-resize candidate, with a different reported
trigger. Its exact head now passes locally and reproduces the same44→36 RED
on Windows (03:03:29UTC, original physical image inspected), so it does not
resolve this regression. Exact base controls are complete: local PASS44→44,
Windows RED44→36. See the search note for package identities, capture hashes
and retained failed harness attempts. The PR is not adopted as our fix.

Separate diagnosis branch `diagnose/terminal-cursor-tab-list-resize-current`
starts at current integration966d68056426fd743750419c9b876f13e4422486.
Existing remote PTY traces show a transient43-column width and eight actual
backspace bytes; the passing local trace reaches only45 columns. A UTF-8
shell-only reduction now matches a known Readline prompt-wrap bug, and exact
upstream dependency head/base controls give GREEN/RED respectively. Its Windows
GUI control now passes44→44 with the private fixed library. The later independent
VS Code mitigation is documented in`terminal-tab-list-transient-resize-fix.md`. Diagnosis-stage
research is recorded separately. Linux → Remote SSH remains user-disabled.

## Source-level resize invariant

The same isolated test branch now adds
`src/vs/workbench/contrib/terminal/test/browser/terminalTabbedView.test.ts`.
It constructs the actual TerminalTabbedView and SplitView with observed
terminal layouts, then emits the ordinary instance-change event that reveals
the list. Six cases cover left/right placement and default/narrow/saved widths.
Each asserts the complete delivered width sequence, not just the final list
width: there must be one direct resize to the final allocation, with no
temporary minimum-width or equal-split allocation. This is a VS Code layout
invariant; it does not claim to fix Readline for arbitrary terminal resizes.
The source regression's actual RED result is recorded below.

First source attempt `source-cursor-tab-list-red-20260909-r1` completed
04:44:03 with1197 other checks passing/15 pending, but all six new cases
failed during setup: assigning to TerminalConfigurationService's getter-only
`config` property is invalid. This is one fixture/harness failed attempt, not
six product failures. The fixture now uses the existing
TestTerminalConfigurationService.setConfig API; product code and resize
assertions are unchanged. A fresh run must establish the actual source RED.

Fresh r2 at55e1ceb6744 completed04:48:23: all six cases fail only at the
intended width-sequence assertion. The default-width case observes
654→350→580; narrow observes654→350→654; saved240 observes654→350→460.
Both sides agree, and the final list widths themselves are correct.1197
other tests pass/15 pending, with no new setup/console/disposable failure.
This qualifies the fixture repair and establishes the source RED separately
from the pre-existing Windows GUI RED. Controller2447344 and child2447961
are gone; original r1 remains failed. Independent fix implementation is on
`fix/terminal-tab-list-transient-resize-current`; no fix pass is implied here.
