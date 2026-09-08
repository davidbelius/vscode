# Harness repair cycle — 2026-09-08 09:48 UTC

Status: OPEN. Product testing paused; the Windows operator has been finished
and its controller/child are gone. No product failure or acceptance is claimed.

## Trigger and retained evidence

The previous actual diagnostic failure was at09:25:01 (see the0925 note).
Qualification did not erase its timestamp. Subsequent actual failures were:

- 09:47:55: nested shell quoting removed Python string quotes in an ad-hoc
  operator request. Python failed before dispatching any GUI input.
- 09:48:25: request8454928fe413444e8b4336cf8724b7ed clicked screenshot-derived
  coordinates640,284 rather than the Workspace tab. Capture8670cf3a6dd34ee7b90451ec75319b72
  shows User scope still selected. Actual screenshot size2734×1728, browser
  viewport1367×864, devicePixelRatio2; the displayed image was additionally
  resized. Native input expects client coordinates, not displayed-image pixels.
- 09:50:53: requestf3833b22f43c4e9fafb6b6f45bfd9ab5 sent a corrected native
  click, but its following inline JavaScript observation had malformed quoting.
  CDP returned SyntaxError; the wrapper then raised KeyError instead of recording
  a structured observation failure. No checkbox input followed.

The third retained failure was already at09:48:25, not09:50:53. Accounting was
assessed late: the next read/click attempt should not have occurred before the
repair pause. Record that lapse rather than resetting the window or dropping
the earlier repaired diagnostic failure. Duplicate tool error text is not an
additional failed attempt; read-only file searches are not GUI test attempts.

Run `~/missing-pty-setting-windows-20260908-r1` retains the receipts, screenshots,
profile and logs. Capture192792e643c4460f8047969a373a9ad5 preceded finish request
0d25a116801d42298b86c28ec5e2ca49 at09:51:35. Controller1485541/start32339284 and
operator1488039/start32352424 were gone by09:51:45. Its mechanical operator
completion is not acceptance: `acceptance_passed:false`. The intended Windows
missing-PTY close/reopen was never reached. The successful local probe remains
separate evidence.

## Repair scope

Replace ad-hoc Settings scripts with a shared, tested native-GUI helper:
read-only DOM observation in a syntax-tested module, unique visible Workspace
scope and checkbox matching, browser/client coordinate extraction, explicit
scope and setting-value acknowledgement, and no replay of an unacknowledged
click. Dispatch through the existing recorded operator and OS-input adapters.
Do not alter the frozen failed run or any product assertions. Qualify with
failure-injection controls and fresh local/Windows GUI smoke and setting probes,
then automatically resume the missing-PTY coverage audit.
