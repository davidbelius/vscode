# H-032 — Windows native pointer occlusion

Triggered September 13, 2026 at 10:56:03 UTC. Subsystem: GUI input/foreground
and OS obstruction observation. Qualified by parent evidence review11:16 UTC.

Three actual attempts failed within 30 minutes:

- 10:37:51: TERRA-016 profile menu absent after native click.
- 10:48:18: parent diagnostic OS capture refused a nonforeground desktop.
- 10:56:03: TERRA-020 pointer guard detected Welcome to Dropbox covering
  the target and refused input. Controller terminated and cleanup verified.

Retain all three failures; the last is a useful guard, not a product pass.
The original OS capture and unit RED/GREEN records are linked in
[pointer diagnosis](harness-pointer-occlusion-20260913.md).

Correction: the earlier Alt+F4 returned success but did not prove dismissal.
The same welcome window remained visible in the next run. Do not describe it
as cleared until native window state and real GUI evidence establish that.
No Dropbox sync process has been killed and no account settings changed.

TERRA-021 passed 15 input controls and shell syntax at 10:59:37 UTC;
[raw record](evidence/h032-window-inspection-units-20260913-r1.txt).
A read-only window geometry action permits precise inspection without focus
changes. Dedicated temporary task VSCodeH032WindowDiagnosis owns diagnosis.
Parent verified 259,209,330,688 bytes available on ArchSurface before staging.
Native clicks reached the exact welcome HWND132068 but did not yet establish
minimization. Real Windows qualification remains required before resuming the
Stable2600 focused gate; all later integration/freestyle gates remain open.

By11:10 UTC the parent used a one-off Windows window-management setup helper
to minimize only HWND132068 after verifying PID5840 and exact title. Its receipt
reported success; independent read-only inspection confirmed minimized=true,
client origin[-16000,-16000], zero client size. Dropbox remains running.
Native pointer/keyboard attempts did not prove dismissal and were not accepted
as successful GUI actions. This API operation is external environment repair,
not a substitute for any VS Code GUI regression action. Both temporary tasks
VSCodeH032WindowDiagnosis and VSCodeH032MinimizeObstruction were deleted after
ending the diagnostic input worker. The repair still requires a fresh native
Windows GUI smoke/focused run with real keyboard and mouse actions.

TERRA-022 passed15 input controls and shell syntax, then fresh Windows r3
preflight11:12:09, snapshot11:12:17, smoke11:14:18 and focused profile case
11:15:04; run ended11:15:05. Controller3715685/start76150671 was absent at
11:15:24. Parent inspected original preflight (matching2600743 client/server,
Terminal Sessions not required), focused log, selection JSON and original PNG.
The second created regression-bash-2 is selected with terminal input focused;
all three expected rows remain. PNG SHA256
b5faf431935f1b4b3bab3e1be5f8f4d737d09a53d9ee0b2f9b829c3fad81c90c.
Evidence: `evidence/stable-profile-independent-focused-windows-20260913-r3/`.

H-032 is qualified at this scope. The earlier failures remain counted. One
post-repair focused attempt passed; this is not enough to claim a long-term
failure-rate reduction. No new comprehensive IMPROVE trigger is due (one cycle
since I-017). Resume pending disposal GUI qualification and combined Stable
gates; neither this focused pass nor the repair completes the master workflow.
