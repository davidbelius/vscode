# Automatic harness repair — September9 03:58UTC

The third actual failed attempt in30minutes triggered the second formal repair
activation of September9. Product/release progression pauses for qualification.

1.03:45:54, private Readline base build: undeclared termcap dependency, exit127.
2.03:47:23, private Readline base r2: misspelled configure option, ELF checkexit1.
3.03:58:19, Windows native operator: `esc` is not a worker key name; it accepts
  `escape`. Request1239863c225a4a86bef821860d714ce3 hasexit1; the controller
  stopped and cleaned up at03:58:27. No cursor regression ran in that attempt.

All failures are retained. September9 total9actualfailedattempts,2formalrepair
activations. The library setup repair was already qualified by two real builds
and Bash loader/probe checks before the shortcut failure; see
`harness-readline-control-build-20260909.md`. This does not erase its timestamps
from the rolling window. These are not new VS Code or Terminal Sessions defects.

## Shortcut diagnosis and change

The agent sent a familiar abbreviated key name without first checking the
worker's vocabulary. The protocol previously validated only nonempty strings,
so this reached the worker, which focused the test window before rejecting
the unknown key and stopping the entire operator. The probe's settings were
saved only in its fresh test workspace; no personal state was affected.

`operator_workbench.py` now normalizes `esc` to `escape` before queueing and
rejects unsupported or malformed chords before writing any pending request.
Queued requests must use the canonical spelling. Actual native input failures
still retain receipts and stop the attempt; no automatic input replay or test
assertion weakening was introduced. Future manual actions must be selected
from the supported vocabulary before dispatch, not in the same tool call as
the inspection intended to discover it.

Two focused fake-helper tests were RED before the change: alias reached the
worker unchanged, and an invalid key was queued rather than rejected. Their
GREEN qualification plus existing operator/Windows-input tests are required.
Real local and Windows operator Settings→esc checks must qualify before resume.
Windows then repeats the isolated Readline GUI control in a fresh run, retaining
its full cursor assertions and original physical screen capture requirement.

## Qualification progress04:13UTC

Eleven operator protocol tests pass on Docker and ArchSurface, eleven
Windows-input boundary tests and100 runner tests pass on Docker. Canonical
named navigation keys also have explicit X11 mappings instead of relying on
case-sensitive keysym lookup. The deployed three modified Python files match
the workspace SHA256 values; no frozen failed run was edited.

Fresh local `harness-shortcut-local-20260909-r1` passed its own four-reload,
four-native-close/three-reopen smoke. Native Settings opening receipt
fcafa4bd1c44495797fdee6dc3d1497e shows the dialog; shortcut receipt
41b8f6d4d727482494e310ad450d766e records the normalized `escape` and exit0.
Read-only GUI observation changes settings1/dialog1 to settings0/dialog0.
Original capture d44494bc7bb1440882253af9edf696f3 was inspected: the empty
workbench is visible with no Settings overlay or terminal. Scoped cleanup
completed04:13:11; controller2431925/start39057941 and child2433982 are gone.
Its `acceptance_passed:false` remains correct: this is harness qualification.

Windows remains required before repair closure. A fresh native operator
`native-cursor-readline-head-windows-20260909-r2` starts with the same raw
production candidate and repaired frozen harness. Verify its own smoke,
Settings→esc action and live resulting state before the dependency experiment.

Update04:17UTC: that Windows run passed its own four-cycle smoke, then opened
Settings through native command receiptfc7c9cf6f8b0403280e30767bd3eaa67.
Shortcut receiptfdbcd22d9d5a4e56b7c56b4c08b9ad39 records `escape`, exit0 at
04:17:05. Read-only observation confirms settings0/dialog0/terminals0 after
previously observing settings1/dialog1. This qualifies the repaired actual
input boundary in both enabled lanes. The live Windows operator remains
available for the separate dependency experiment; its final cleanup is still
required and is not claimed yet. No product assertions or input retries were
introduced, and the failed r1 remains failed.

Final04:25:37: the Windows operator completed its separate dependency control
and scoped cleanup successfully. Its controller2435246/start39079634 and
operator2437576/start39093747 are gone. The original OS qualification capture
88c18fe32a1f46de8bd56413d74ce2bf was inspected with Settings absent. The repair
is fully qualified; resume the master workflow with all product gates intact.
No additional failed harness attempt occurred during these qualifications.
