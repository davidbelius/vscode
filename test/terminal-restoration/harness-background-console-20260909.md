# Background build-console interference — September9,2026

The PR334344 Windows native operator r1 failed before its cursor regression.
The GUI smoke reached remote-ready, then Windows refused SetForegroundWindow.
Its scoped cleanup failed at the same foreground prerequisite; controller and
worker finished, but the identity-checked test desktop remained. This is one
failed attempt with both input and cleanup symptoms, not three independent
failures and not a product RED. Evidence:
`evidence/native-cursor-tab-list-pr334344-windows-20260909-r1`.
First failure02:46:50UTC; final cleanup failure02:47:14UTC.
September9 total:5 actual failed harness attempts,1 repair-cycle activation.
This is below the rolling frequency trigger; no same-mechanism recurrence has
been established from the previous command-palette worker repair.

## Cause and retained observation

An input-free interactive pythonw observation at02:50:42UTC recorded both
thread and input desktop as Default. Foreground HWND67829820 belonged to
PID9828, the elevated PowerShell console for the separately started source
copy task. Its creation1788921957008ms matches task start02:45:57UTC;
Robocopy13104/creation1788921957713 is its child and continues advancing I/O.
Test desktop23440/creation1788921966204 was visible but not foreground.
The observation neither focused nor sent input to any window.
Receipt: VM Downloads `input-desktop-20260909-r1.json`.

The build-task wrapper starts an elevated interactive PowerShell process with
no console-hiding flag. That console can take foreground ownership from the
normal-privilege input worker. [Windows foreground restrictions](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-setforegroundwindow)
also allow foreground requests to be denied. This is a task/UI isolation
failure, not evidence about VS Code cursor rendering or Remote SSH connection.

## Repair and qualification

- Add `-WindowStyle Hidden` to the shared background build/copy task action.
  Preserve task identity, privilege, encoded named arguments, logging and exits.
  Do not change the active copy task or either frozen failed harness snapshot.
- Add a wrapper regression: the old wrapper gives the expected explicit RED;
  the corrected wrapper passes real Windows fixtures, including argument,
  Unicode/switch, duplicate-task refusal and failure-exit checks.
- Retain the read-only interactive desktop observer as a reusable diagnostic.
  It reports ownership/desktops only and never focuses or sends input.

Real qualification with a hidden background task plus Windows GUI input remains
pending. Keep the failed run as failed; clean its exact leftover desktop and
use a fresh operator. No product assertion or native mouse/keyboard requirement
is weakened. The source-copy task remains live and is not restarted.

Update02:57UTC: original copy completed normally02:54:19 (Ready/result0).
The subsequent source-staging task uses the new hidden action. Re-registering
the unchanged checksum-verified failed run's two helper tasks allowed its
identity-checked native GUI cleanup to complete, then both tasks were removed.
The original r1 failure status remains unchanged. Fresh r2 GUI qualification
is starting; no regression result is inferred from cleanup success.

Separate preflight failure02:54:44: base local r1 was refused because installing
the base server left951MiB free, below the1GiB evidence guard. No GUI started.
This is the sixth actual September9 failed harness attempt; the guard was
correct, scheduling failed to recheck post-install disk space. Two further
historical archives moved recoverably to Windows, restoring1.7GiB before any
new run. The two new failures are below the rolling three-in30 threshold;
September9 repair-cycle activations remain1. The prior memory/output repair
history is retained, not reset. Recheck actual free space after installations,
not a stale pre-install df sample.

Qualification03:03UTC: fresh Windows head r2 completed its own4-cycle GUI smoke
while base build task `VSCodeRestoration-Build-pr334344-base-20260909-r1` was
Running under the hidden wrapper. An input-free interactive snapshot at02:59:19
shows the VS Code window foreground and no visible elevated console. Actual
palette, mouse clicks, normal close/reopen and reload succeeded. The subsequent
native cursor regression executed fully and reproduced its known product RED;
that is not a harness failure. All100 runtime and11 input-helper checks pass.
Window cleanup is still checked separately before starting another GUI lane.

Head r2 finish03:04:33 and final cleanup03:04:45 succeeded; controller2400091
and operator2402785 are gone. The next local control started only afterward.
The original r1 failed attempt is not relabeled. This qualifies the isolated
background-console repair through the affected real input and cleanup paths;
future recurrence still reopens it under the workflow rule.
