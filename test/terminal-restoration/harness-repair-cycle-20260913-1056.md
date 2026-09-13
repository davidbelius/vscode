# H-032 — Windows native pointer occlusion

Triggered September 13, 2026 at 10:56:03 UTC. Subsystem: GUI input/foreground
and OS obstruction observation. Status: repair in progress, not qualified.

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
