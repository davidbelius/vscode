# Automatic harness repair — September9 05:35UTC

The background-console mechanism recurred after its03:04 qualification. This
immediately reopens repair under the recurrence rule, without waiting for
three failures in30minutes. September9 now has11 actual failed attempts and
3 formal repair activations. Multiple input/cleanup messages in the same
attempt count once. The prior04:44 fixture failure is outside this window.

Failed attempt:`cursor-automatic-raw-windows-20260909-r1`. The first smoke
stage's terminal failure is recorded05:32:23UTC; cleanup also failed05:32:43.
No cursor regression ran. Its controller2469440 and smoke child2469537 are
gone, but the scoped Windows desktop13868 remains. Original failure status,
logs, frozen helpers and test profile are retained; nothing is relabeled PASS.

Input-free interactive observer receipt`input-desktop-20260909-0534.json`
at05:34:18UTC reports Default input/thread desktops. Foreground HWND113705042
belongs to elevated PowerShell7356, title`npm ls`, ConsoleWindowClass. This is
the current independent Windows build's parent, not the test GUI. The same
hidden build remains running; do not restart it because the GUI failed.

The console is not listed as visible by EnumWindows, yet owns the foreground.
Thus`-WindowStyle Hidden` alone does not isolate background jobs from the GUI.
The earlier repair/qualification was insufficient; this is not a VS Code,
Terminal Sessions or cursor-oracle defect.

Next repair candidate: run build/cache-copy tasks on a non-interactive task
desktop, retaining the explicit current-user identity and scoped paths. The
[Task Scheduler logon-type documentation](https://learn.microsoft.com/en-us/windows/win32/api/taskschd/ne-taskschd-task_logon_type)
states that S4U uses a non-interactive desktop without storing a password, but
also documents network/encrypted-file restrictions. Do not silently adopt it
without checking the actual cached-build environment, public download needs,
subprocess/session identity, failure propagation and real GUI coexistence.
GUI launch/input tasks must remain interactive. No credential or policy change
is authorized by this repair. Keep product progression paused until qualified.

The real wrapper fixture first rejected the old Interactive logon with the
new explicit non-interactive invariant (expected injected RED, not another
actual failed attempt). The S4U wrapper passed existing identity/Unicode,
named arguments, switch, duplicate-task refusal and failure-propagation checks.
`qualify-noninteractive-windows-build.ps1` additionally checks a real Session0
parent and native child, cached dependencies and an anonymous public HTTPS
request, then stays live for GUI coexistence qualification. It must actually
pass before adopting the mode; documentation alone is not runtime proof.

Existing Windows build completed05:35:49UTC, Task Scheduler Ready/result0;
it was not terminated or restarted. Re-registering the failed run's original
hash-verified helper tasks allowed exact-scope GUI hard-stop to pass after
that console exited. Both helper tasks were removed again. The original
failed status remains unchanged. No leftover test window is reused for a pass.

Real S4U probe started05:43:33UTC and reached probe-ready05:43:35: parent
PID22868/session0, native child session0, correct user/localAppData, Node24.18,
cached lock hash62f46a0a05cbf80ae3b9f49a634f96f78dd3b28ca2fdc03f477f95f0b68a5560.
The anonymous public HTTPS HEAD returned200 in this environment. This does
not prove authenticated network/EFS access, which remains outside this mode.
The job stays live through05:46:35 for real GUI coexistence qualification.
Fresh raw Windows automatic cursor r2 is starting; no GUI pass is claimed yet.

## Qualification completed — 05:57UTC

Probe r2 ran05:48:12.866–05:53:12.895UTC with Session0 parent27296 and a
Session0 native child, matching cached dependencies and anonymous HTTPS200.
Its scheduled task is terminal Ready/result0 with S4U logon. This entire
interval overlaps the independent fix Windows GUI run05:50:07–05:53:04,
including smoke, the unchanged cursor assertion, physical capture and cleanup.
Evidence: `evidence/cursor-background-qualification-20260909-r2/` and
`evidence/cursor-automatic-fix-windows-20260909-r1/`. No contemporaneous
foreground-observer snapshot was taken during r2; the earlier05:47:02 snapshot
was after probe r1 ended and must not be described as simultaneous evidence.

The fresh raw Windows r2 passed smoke and correctly reported the known product
RED44→36, then cleaned up05:47:51. Independent Windows fixbea1 passed44→44,
with smoke05:52:22 and final cleanup05:53:04. The original physical PNGs were
inspected: raw cursor lies inside the prompt, fixed cursor follows the complete
prompt. These runs exercise real native mouse/keyboard interaction. Expected
raw product RED is not a harness failure. Controller2474422/start39658581 and
its child are gone. The new automatic local cursor run also passed05:30:36.

Repair0535 is qualified for resuming the interrupted workflow. Use S4U for
future background build/copy tasks; keep GUI tasks interactive. The probe
qualifies this cache/subprocess/public-download boundary and GUI coexistence,
not every future full build or authenticated network/EFS access. The next
real integration build still requires its own terminal successful receipt.
Counts remain11 actual harness failed attempts and3 formal cycles today.

The subsequent real Windows integration build also completed under S4U:
`VSCodeRestoration-Build-e2db3a-20260909-r1`,06:18:39–06:35:59UTC, Ready/result0.
Its packaging Node22004 ran in Session0 and exited normally; canonical source,
completed package and unchanged compatibility-configuration payload hashes are
retained in `evidence/cursor-integration-windows-build-evidence-20260909/`.
This is actual full-package qualification, not only the small coexistence probe.
The later missing-extension preflight omission is separately counted/documented;
it does not recur from the repaired desktop ownership mechanism.
