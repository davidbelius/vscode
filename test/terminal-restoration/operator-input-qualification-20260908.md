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

Live Windows qualification passed in fresh frozen run
`~/native-panel-roundtrip-windows-20260908-r2` (tooling `b5221865da3`).
Real Ctrl+End moved the README cursor to line 2, column 1; Ctrl+Home returned
it to line 1, column 1. At 03:07:19 UTC Backspace removed the trailing newline
and moved to line 1, column 27. Ctrl+Z restored line 2, column 1 at 03:08:20.
Read-only status-bar observations and individual OS-input receipts establish
the effects, not just successful input-helper exits. The expendable file was
restored; the final capture is `operator-6c40e31c147442c894e326e600f8cf28-capture`.

Separately, source preparation r1 at 02:57 UTC failed before execution because
the isolated tree lacked `build/node_modules` (missing esbuild). This is a
second actual harness failure, not the expected regression RED. Matching both
root and build lockfiles, linking the corresponding installed dependencies,
and probing esbuild/glob qualified the correction; source r2 transpiled and
reached the intended failing assertion. Both original failure timestamps stay
in the rolling history. No third-failure trigger has fired in this interval.

After that, continue the native reduction documented in
`remote-revived-id-workspace-failure-20260908.md`. This harness repair neither
accepts the failed full Windows matrix nor resolves the Stable guard audit.
