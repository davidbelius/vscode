# Manual GUI input qualification — 2026-09-08

This is harness work, not a VS Code fix. The shared runner's operator mode
(tooling `8a8bb07c967`) adds manual exploration using the same frozen launch,
lock, preflight, smoke, OS input and lifecycle helpers. It never grants product
acceptance. Seven protocol checks passed in the workspace and on ArchSurface;
56 runtime and six lifecycle checks also passed.

## One failed live attempt

`~/native-panel-roundtrip-windows-20260908-r1` passed the full Windows GUI
smoke gate, then entered native operator mode. At 02:47:18 UTC, a Ctrl+End
request failed because the existing Windows adapter's key dictionary did not
include End. The failure receipt and input log were retained, the operator
stopped, and the controller completed scoped cleanup at 02:47:26 UTC.
Count this as **one actual harness failure** in the rolling window. The later
rejected Backspace request and unavailable DevTools page refer to this same
stopped attempt, not new attempts. No third-failure trigger fired.

During setup, typing an entire JSON document also showed why keystrokes are
not equivalent to paste: editor auto-closing left an extra brace and the
multi-line Unicode input appeared on one line. That configuration was not
used for a product test. The native operator fixture now starts with ordinary
bash as default plus three explicit tmux profiles. Future settings changes
should use the settings GUI or focused edits; do not count malformed settings
as a product failure or silently edit live settings outside the GUI.

## Repair

Added common navigation/editing keys, letters, digits and function keys to the
Windows adapter. Navigation keys carry the extended-key flag; already pressed
modifiers are released if a later keydown fails. The focused key tests fail
on the old adapter and all ten input checks pass after repair. The protocol
and runtime suites are also rerun before live requalification.

Key constants and event flags were checked against Microsoft's
[virtual-key reference](https://learn.microsoft.com/en-us/windows/win32/inputdev/virtual-key-codes)
and [KEYBDINPUT reference](https://learn.microsoft.com/en-us/windows/win32/api/winuser/ns-winuser-keybdinput).

Live Windows qualification is still required in a fresh frozen operator run.
After that, continue the native reduction documented in
`remote-revived-id-workspace-failure-20260908.md`. This harness repair neither
accepts the failed full Windows matrix nor resolves the Stable guard audit.
