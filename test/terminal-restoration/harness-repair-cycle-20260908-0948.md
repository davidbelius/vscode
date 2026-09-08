# Harness repair cycle — 2026-09-08 09:48 UTC

Status: QUALIFIED at10:05:32 UTC. Product work resumed automatically in the
fresh Windows operator. The original failed operator remains finished, with
its controller/child gone. No product failure or acceptance is claimed here.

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

## Qualification progress

Canonical tooling regression commit ef6d1c5607a; implementation e3bc08f2404.
The Workspace setting request is validated data (`setting.id=true|false`), not
source text. The helper uses the existing native-input adapters and a shared
read-only JavaScript observer. Unknown/ambiguous state cannot toggle a setting,
and a missing acknowledgement never replays input.

Local and Arch units passed:78 runtime,8 operator,5 Settings scenarios with
failure subcases, and4 JavaScript observation controls. These deliberately
injected failures are not actual harness attempts for frequency accounting.
The runtime suite still emits the previously documented SQLite ResourceWarnings;
do not describe it as warning-free. Logs are in
`evidence/harness-settings-repair-20260908-r1` and Arch's matching directory.

Local fresh GUI qualification `~/harness-settings-local-20260908-r1` passed
smoke09:59:30. Workspace setting false request4c21b3176ddf4b6c9662f9a1f35190f8
completed10:00:15; capture3dbd95fd9a01419cadfa1f6a6fdbeddf was inspected and the
workspace JSON confirms false. Setting true request95fe8c03f2f34a05b68124b471f95c8f
completed10:01:12; capturee6562432979c461e8e75316ef931a56c was inspected with the
checkbox checked and Workspace still selected. Finished10:01:36; controller
1500507/start32507537 and operator1502779/start32514898 gone.

Windows qualification is running in fresh native operator candidate
`~/missing-pty-setting-windows-20260908-r2`: controller1504165/start32529228,
smoke child1504320/start32530198. It will first qualify off/on Settings changes
in an empty workspace, then resume the missing-PTY probe under the same frozen
helper if qualification succeeds. No product test is accepted during repair.

Windows smoke PASSED10:04:12; operator1506540/start32543079 is live.
Off request86fce670491540aea1b843b98aa9d62f completed10:04:42, inspected capture
27fffd816caf41f3b4c3d837f7eae0ab confirms Workspace selected and unchecked.
On request97766da1d6a84735ab814c822b025cd0 completed10:05:32; inspected capture
66d049a489604bf79ec659cb4ec68e85 confirms Workspace selected and checked.
Workspace JSON also confirms true before any terminal creation. No new actual
harness failure occurred during qualification. Native Escape request
a91a7d00e8b1402aae7d38038d5ada50 closes the modal Settings after qualification.
The empty-workspace probes qualify Settings control, not restoration. Resume
the Windows missing-PTY probe in this same isolated, unchanged frozen run.
