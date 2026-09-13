# Windows pointer occlusion diagnosis — September 13, 2026

11:11 UTC correction/update: the earlier dismissal below was not verified.
TERRA-020 hit the actual Dropbox occlusion guard at10:56:03, triggering H-032
with the two earlier failures. The welcome was later verified minimized by a
scoped external window-management setup operation; Dropbox remains running.
TERRA-022 owns fresh native GUI qualification. See
[formal repair](harness-repair-cycle-20260913-1056.md). Historical claims below
describe their original checkpoint, not present qualification.

Scope: GUI pointer targeting and evidence. Not a VS Code product defect or a
new comprehensive IMPROVE qualification.

The Stable2600 native-profile run stopped at 10:37:51 UTC: the dropdown click
did not reveal the requested menu. Its prerequisite smoke passed. Fixture
installation/uninstallation succeeded; the DOM menu array was empty. The
original CDP screenshot contains no obstruction, but captures only VS Code.
Evidence: `evidence/stable-profile-independent-focused-windows-20260913-r1/`.

TERRA-017 prepared a separate native diagnostic operator; parent accepted
controller3702632/start75970283 and actor3705591/start75989405 at10:46 UTC.
After native Toggle Terminal, read-only DOM geometry showed DPR2,
viewport1367x864, focus=true, terminal textarea focused, and dropdown rectangle
x907/y558/w16/h22. OS screenshot request68cf241fd8b547eba376272350e9d9ce at
10:46:47 revealed a Welcome to Dropbox window covering that exact target.
Parent viewed the original-resolution capture in
`evidence/profile-menu-diagnosis-windows-20260913-r1/`.
This demonstrates a real occlusion invisible to the browser screenshot; the
failed acceptance run lacks OS pixels, so attribution of that earlier missed
click to the same popup is a supported inference, not direct capture evidence.

The input helper checks foreground selection but records WindowFromPoint only
after sending mouse events and ignores a foreign root in its success result.
The wrapper discards successful pointer receipts. Thus a topmost unrelated
window can absorb the click while the harness reports successful input.

Parent dismissed only the visually identified Welcome to Dropbox dialog using
native Alt+F4 targeted by its title, without stopping Dropbox processes or
changing sync settings. A following read-only OS capture at10:48:18 refused
because VS Code was no longer foreground; the operator terminated at10:48:24.
This second unexpected harness attempt is retained. It is not a product RED
or a successful operator completion; reestablish foreground before a future
read-only capture. Do not weaken the capture guard.

Two unexpected attempts fall inside the rolling30-minute window. No third
attempt or confirmed recurrence of the previously repaired transport mechanism
has occurred. Address the input gap before acceptance rerun; preserve counters.

Regression first: add controls that require zero mouse events when the target
is covered by another top-level window or has no window; retain a same-root
child-window click success control. TERRA-018 owns the unfixed unit check.
Next fix validates WindowFromPoint/GetAncestor before mouse input, then
qualifies unit controls and real Windows GUI with the obstruction cleared.
No product assertions, intentional race timing or native GUI requirement change.

At10:50 UTC TERRA-018 established exactly two intended REDs (mouse input reached
the foreign/unknown window) and twelve passing controls on the unchanged helper.
The helper now rejects a foreign/missing root before any mouse movement; valid
child windows under the selected top-level window remain allowed. TERRA-019
passed all14 input tests,106 runtime tests and profile-menu sequence/refusal
controls. These injected failure messages are expected tests, not operational
failures. Raw outputs are `evidence/pointer-occlusion-units-{red,fixed}-20260913-r1.txt`.
The OS obstruction capture SHA256 is
8a477cd4c4407f2674050809fa715ecba960e4814f7c86cbcb5113f1a2d90faf.

TERRA-020 is running a fresh original Stable2600 Windows profile-focus gate,
including its prerequisite smoke, using frozen helper SHA256
de8201c635d32167ce5598281e52bbe4f5a06d621ad23f92608815cc3b72f4da.
Qualification remains pending its actual GUI evidence. No timing, scenario or
product assertion was weakened to get past the missing menu.
