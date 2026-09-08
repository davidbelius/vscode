# Reopened oversized Windows configuration request —16:45UTC September8

The Windows build50fa succeeded16:44:03.997UTC (taskReady/result0). Its next
configuration request was too large even for compressed EncodedCommand and
was rejected locally by the transport helper before SSH. No Windows package
file was changed. Preserve this actual failed setup attempt at approximately
16:45:55UTC; it is not a product failure or a failed Windows build.

The same oversize-request mechanism occurred during repair0506 (~05:15).
The safe guard remains correct, but the caller again inlined too much work
instead of staging a script. This recurrence immediately opens repair1645;
do not wait for three failures or erase16:01's retained history. Local focused
r1/r2 already passed and remain valid. The newly opened local neighbor operator
was finished through its recorded finish action at16:47:01 before running the
neighbor actions; it is not a neighbor regression pass.

Move the bounded Stable package configuration into the reusable
`configure-stable-windows-remote-package.ps1`, invoked with short parameters.
It verifies completed-build and actual package identity, original-template
hash/base, main/workbench/executable payloads, and absence of a running target.
It preserves original metadata, configures only the isolated package, and
verifies that production payload hashes did not change. It refuses repeated
configuration or mismatched inputs. No transport limit is raised or disabled.

Qualification requires real Windows fixture checks, then configuration of the
actual50fa package and its Windows GUI smoke. Preserve all receipts and resume
the native neighbor/focused/full/freestyle gates automatically afterward.
