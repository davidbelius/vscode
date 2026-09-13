# Vibe-coded GUI regression for an apparent upstream VS Code disposal bug

Test-only branch, based directly on raw Insiders1512d0c4. No production change,
Terminal Sessions, tmux or private VS Code API. PR333397 already fixes this
defect on this Insiders base; raw Stable08d4889 is the expected RED control.
The independent source RED and exact-PR source GREEN remain separate evidence.

The minimal fixture creates an extension-owned terminal through a visible
Command Palette command. It counts public Pseudoterminal event subscriptions
and displays them in an ordinary JSON editor through a second visible command.
The fixture deliberately does not clear VS Code-owned subscriptions in close():
VS Code must dispose its own listeners when it closes the terminal. Fixture
deactivation clears retained test state only after observations are finished.

## Prescribed native GUI sequence (not yet executed)

1. Install only the pinned fixture in an isolated local/remote extension host.
2. Via Command Palette, select Regression: Create Disposal Terminal.
3. Inspect the visible disposal-probe-1 panel tab and ready text.
4. Via Command Palette, select Regression: Show Disposal Report. Inspect one
   open/live record and four subscription counts of1 (positive control).
5. Select the same panel terminal and click its native trash button. Verify
   that tab disappears; do not call terminal.dispose() from the test controller.
6. Open a new report through the Command Palette. Require opened=1,
   closeCalls=1, terminalClosed=true, liveTerminal=false, and all four counts0.
7. Repeat with a second terminal; the first must remain fully released.

All Windows acceptance actions use real mouse/keyboard; DOM is observation
only. Preserve both report editors, original screenshots and extension identity.
Expected raw-Stable defect: closed terminal retains subscriptions; do not accept
an absent/unactivated fixture, empty report, or destroyed extension host as GREEN.
Qualify raw Insiders first, then unchanged raw Stable RED and the independent
upstream Stable backport, in both enabled lanes. No GUI pass is claimed yet.
