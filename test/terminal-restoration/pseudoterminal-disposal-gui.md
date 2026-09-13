# Vibe-coded GUI regression for an apparent upstream VS Code disposal bug

Test-only branch, based directly on raw Insiders1512d0c4. No production change,
Terminal Sessions, tmux or private VS Code API. PR333397 already fixes this
defect on this Insiders base; raw Stable08d4889 is the expected RED control.
The independent source RED and exact-PR source GREEN remain separate evidence.

The minimal fixture creates an extension-owned terminal through a visible
Command Palette command. It counts public Pseudoterminal event subscriptions
and displays them in a compact plain-text editor through a second visible command.
The fixture deliberately does not clear VS Code-owned subscriptions in close():
VS Code must dispose its own listeners when it closes the terminal. Fixture
deactivation clears retained test state only after observations are finished.

## Prescribed native GUI sequence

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
upstream Stable backport, in both enabled lanes. Verified Insiders GUI results
are recorded below; Stable GUI qualification remains pending.

The existing f7de0d02fd control packages retain raw1512d0c4 production sources;
their only source differences are test files and documentation. They may be
used for the raw-Insiders GUI control without a redundant package build. Record
the actual package commit and the source diff rather than calling it1512 bytes.
The fixture report uses three short lines per terminal so all observed fields
fit in the visible editor. Its exact report validator rejects omitted/extra
records, live terminals masquerading as closed, and retained subscriptions.

## Local Insiders result — September13 11:28 UTC

`disposal-insiders-local-20260913-r1` passed the native GUI sequence at11:28:42;
controller3722863 was absent at11:28:43. Parent inspected matching f7de product
identity, pinned fixture identity (317a9694 VSIX,9ff3ff72 extension.js), report
JSON and the original second-close PNG. Both records show opened1/closeCalls1,
terminalClosed=true, liveTerminal=false and all four listener counts0.
Original PNG SHA256 c1b551deda45e31f571bd42c33a9be34c78b6b35cf1c9107c84248410a707244.
The fixture's open-positive controls also passed. No Terminal Sessions loaded.
Evidence: `evidence/disposal-insiders-local-20260913-r1/`.
Raw Stable and independent backport GUI checks and full integration acceptance
are not implied by this local pass.

Windows run `disposal-insiders-windows-20260913-r1` passed11:34:08;
controller3726149 absent11:34:22. Parent reviewed matching f7de client/server,
fixture identity, exact report and original PNG at full resolution. Both
closed records again have no live terminal and zero retained listeners.
PNG SHA2563081207651e3a0a9da522c00d70829e39df47615ad02c60b975702aa1d3d744b.
Both enabled raw-production Insiders GUI controls now pass; no Terminal
Sessions or corrective state injection. Next expanded35-check e2db integration
matrices must pass before remaining Stable GUI/backport integration gates.

## Raw Stable local GUI RED — September13,14:16 UTC

After both expanded Insiders matrices passed, built raw-production control
2e3cb7a02770a66c47af9a9b1d67fbd4b6025461 (Stable1.135.0) in a fresh directory.
`disposal-stable-local-red-20260913-r1` passed preflight and its GUI smoke,
then failed the intended closed-report assertion at14:16:08; run terminal
14:16:09, controller3930249 exited. Parent inspected original PNG and JSON:
opened1/closeCalls1/terminalClosed=true/liveTerminal=false, but write, close,
dimensions and name subscriptions all remain1. The open-positive control
also had all four subscriptions1. This is the known upstream disposal bug,
not a fixture/setup failure or another new product issue.

Evidence: `evidence/disposal-stable-local-red-20260913-r1/`. No assertion was
changed and no retry run occurred. Matching raw Windows/remote control and
independent fixed GUI controls in both enabled lanes remain pending.
Original closed-report PNG SHA256:
9a06e5b8b1ed41f992646a7cc0ba1bee19fc9ed34bf952b6c882d45a62aaedce.

## Raw Stable Windows Remote SSH GUI RED — September13,15:02 UTC

`disposal-stable-windows-red-20260913-r1` used raw-production Stable
2e3cb7a02770a66c47af9a9b1d67fbd4b6025461 for both client and private remote
server, version1.135.0. Preflight, Windows snapshot and own GUI smoke passed.
The native disposal assertion then failed; controller3967881/start77514300
terminated15:02:31UTC, elapsed186.9s. The run remains acceptance_passed=false:
it is the intended negative control, not a passing product.

Parent inspected the original2734×1728 screenshot and closed-report JSON:
opened=1, closeCalls=1, terminalClosed=true, liveTerminal=false, while all four
write/close/dimensions/name subscriptions remain1. The visible text at the top
of the editor (approximatelyx830–1760,y145–245) agrees with the JSON. The
open positive control had closeCalls0/liveTerminaltrue and four subscriptions1.
No Terminal Sessions extension is involved in this native fixture case.

Original evidence: `evidence/disposal-stable-windows-red-20260913-r1/`.
Closed PNG SHA256:1a2e96604ab06c43bba9ce8d50ff9fa69eb6dd59a6531b029e0b6f70b5bc198f.
Client product SHA256:27efd89eb9a1cff0a1d75fe3a55a3a8dc3dfc70b7bf7c0f38ada515346007960.
Preflight records matching server identity and signing self-test PASS.
Worker confirmed controller exit and prescribed cleanup; no retry or assertion
change occurred. This is the already-known upstream disposal defect, not a
new defect or harness failure. Both raw Stable GUI controls are established.
Independent c107 backport GUI GREEN in both lanes and combined Stable/full/
freestyle/personal-handoff gates remain pending.

## Independent Stable local GUI GREEN — September13,15:24 UTC

Packaged independent upstream backport c107dba2e6cd7f1204941df141dd28bf0c0b81c7,
Stable1.135.0, passed the local focused GUI control at15:24:36UTC after its own
preflight and smoke. Controller3999119/start77652392 exited, elapsed130.4s.
Both native create/trash cycles report closeCalls1, terminalClosedtrue,
liveTerminalfalse and write/close/dimensions/name subscriptions all0.
Parent inspected both original JSON reports and the1440×900 second-closed PNG:
the two reports are visibly correct aroundx418–930,y78–200.
PNG SHA256:71e1d8a93cdaa4a5523fc447a27a1f5d9c28c4cfc0b04cf16a970fcc5d851fad.
Evidence: `evidence/disposal-stable-local-fixed-20260913-r1/`.
No Terminal Sessions, retry or assertion change. The fixed Windows RemoteSSH
gate remains pending; local success does not substitute for it.

## Independent Stable Windows Remote SSH GUI GREEN — September13,16:10 UTC

Matching client/server c107dba2e6cd7f1204941df141dd28bf0c0b81c7, Stable1.135.0,
passed preflight, Windows snapshot, own smoke and both native disposal cycles
in `disposal-stable-windows-fixed-20260913-r1`. Controller4029013/start77919301
terminated16:10:26UTC after211.3s. Focused status passed; acceptance_passed=false
is intentional because the dispatcher reserves that flag for full matrices.
This is focused acceptance, not full-release acceptance.

Parent inspected the2734×1728 second-closed original PNG and JSON: both probes
have closeCalls1/terminalClosedtrue/liveTerminalfalse and all four subscriptions0.
Visible report region approximatelyx830–1760,y145–400 agrees with JSON.
PNG SHA256:4f879f488c39a7da6b0f56d1feb7f4be008dffd9dfd0aac0f5eeee6d5cbdf072.
Evidence: `evidence/disposal-stable-windows-fixed-20260913-r1/`.
Preflight client product77e1a8f1… and server21378cc9… confirm matching c107;
signing self-test passed. Worker verified controller absence and collected
original logs and GUI evidence without retries or assertion changes.

Both independent Stable fixed GUI lanes now pass against their raw RED controls.
No new product issue was observed. This completes this backport's focused gate;
the combined Stable source/build/full35 matrices and fresh freestyle remain.
