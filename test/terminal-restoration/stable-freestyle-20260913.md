# Combined Stable freestyle — September 13, 2026

Status: ENDED FOR HARNESS QUALIFICATION, not accepted. Parent-owned Windows →
ArchSurface native GUI exploration.
Not a freestyle pass or personal handoff. Linux → Remote SSH remains user-disabled.
Run: `/home/vscode-patch-agent/stable-disposal-freestyle-windows-20260913-r1`.
Runtime63bb58a8cd6ee2fe607d3b282a523fb296f7390d, matching server, TS0.22.2;
manifest e6173c37adf9d64ea36bb31d647fd021bd86e2d18f4d865a5dac255940c953dd.
Both enabled expanded Stable matrices passed before this fresh exploration.

## Observations (UTC)

- 19:35–19:39: own preflight/smoke/operator ready; opened terminal panel with
  ordinary bash, then native Launch Profile dropdown. Initial screenshots and
  receipts retained. No persistent session yet.
- 19:45: same controller71812 and actor74825 live after boot-order verification;
  resumed without restarting the operator. Resource checks remained above floor.
- 19:46: selected Persistent Session by OS mouse at observed menu geometry
  (request0ae06d315e6345db9246f40f76f63dd1). Original image69af70f9 shows two
  panel terminals and a complete prompt; exact observer labels bash/workspace#1.
- 19:46–19:47: native Terminal: Rename, focused input verified before typing `a`.
  Original image698bd95b shows panel label `a`. Native Move Terminal into Editor
  Area (797017be) places it only in the editor; original imagef13fe2b7 confirms
  label and complete prompt, with ordinary bash remaining in the panel.
- 19:48: focused editor terminal verified before typing tmux display-message.
  Original image341e3859 shows session handofftest-65caf907-1, pane%2303,
  shellPID79440, clients1. No inference from the cube icon.
- 19:49: native Developer: Reload Window (70e422a7), then readiness observation.
  Original imagefa19aefc confirms editor `a`, ordinary bash panel, complete prompts.
  Read-only live observer reports editor `a` and single `bash - workspace`;
  tmux still handofftest-65caf907-1/pane%2303/PID79440/clients1.
- 19:50–19:51: native panel dropdown creates workspace#2 (62a0cadc), complete
  prompt in original imagef4eeaabb. Native Rename with focused input changes it
  to `b - panel`; exact observer shows editor a plus panel bash/b - panel.
- 19:51:45–19:51:50: unexpected input mismatch, NOT a restoration pass/failure.
  Type request8cfaabbd0f10420cad03de14f26b63ba contains `tmux display-message…`,
  but original image5ff685d68626486f8e0689b91148d636 and tmux capture-pane both
  show `mux display-message…` and bash command-not-found. Terminal8 textarea
  focus was verified before typing. Its actual session is handofftest-65caf907-2,
  pane%2304/PID82159/clients1. No session was killed or recreated.
- 19:53: focused Terminal8/document.hasFocus true, no notifications. Separate
  single-character `t` probe d839cd0521e14e6cbf31c27919eabc85 succeeds, confirmed
  by original image42b146d9e9b04c8fbc577affb2bebfa4 and tmux capture. A subsequent
  suffix `mux display-message…` request ed94935f38024719a37ab8444cba70a7 also
  arrives intact, yielding `tmux…` on the command line. These are diagnostic
  probes, not a silent successful rerun that erases the original mismatch.
- 19:55: full native close ae9f1c5c049842c88edce00d54df3f63 completed;
  both tmux sessions remained alive, clients0. Reopen c64382b839614ebbb3da64207f0aff27
  completed; original imagec1ff4577684e45f9b7288921bb30b1b7 shows editor a and
  panel b - panel with complete original output and retained names. Both exact
  tmux pane/PID identities survive with clients1. However, ordinary bash has
  disappeared: two terminals total instead of the original three. Windows
  profile settings read directly show enablePersistentSessions=true and
  persistentSessionReviveProcess=onExitAndWindowClose. This new observation
  needs classification; do not call the round passed.
- 19:57–19:58: original Windows logs copied to observation-1955/windows-logs.
  Crucially, terminal.log at local21:51:44.265 records sending data "t", then
  m/u/x. This weakens the preliminary OS-injector-loss explanation: the first
  character reached VS Code's terminal send path. Loss downstream remains
  unresolved, rather than a proven repaired harness failure.

## Input anomaly under investigation

The intended command did not reach the shell intact, despite a successful
transport receipt. Preliminary chat called it a harness-input failure; the
exact loss boundary (OS injection, renderer input handling or terminal path)
is not yet proven. Do not call it a new VS Code defect or a repaired harness
mechanism without evidence. Historical unfocused-BODY input misses differ:
this attempt had the terminal textarea focused. The helper loops over Unicode
SendInput calls and verifies queued-event counts, but records neither actual
DOM key delivery nor full per-action OS request receipts on Arch. No code has
been changed and no repair has been claimed. Retain this original19:51:45
timestamp for failure accounting once classified; it is the first observed
unexpected input failure of this round, not three failures in30minutes.
Freestyle acceptance and handoff remain unproven while these observations are open.

20:00–20:01 evidence narrows both explanations:

- Input: terminal.log1059 records a bare ESC at21:50:58.506, before the Rename
  palette. `gui-command-palette.sh` unconditionally sends Escape before Ctrl+Shift+P.
  At21:51:44.265 the client sends t, then mux; at21:51:44.423 it receives BEL+mux.
  This matches Bash Readline Escape-t (transpose-words) consuming t at an empty
  prompt and ringing the bell. Verify with a controlled PTY/GUI check before
  claiming root cause proven. Do not blame the Windows Unicode injector.
- Ordinary shell: backend707 exits during Reload with detach(false), and a new
  ordinary bash713 is created at21:49:07.810. At full close the serializer request
  includes708/713/714, but the response contains only708/714. Source
  PtyService.serializeTerminalState explicitly requires hasWrittenData; the
  untouched ordinary shell had no input. Thus the disappearance matches the
  explicit idle-shell serialization policy, not evidence of another restoration
  regression. Add an interacted ordinary-shell control if further testing it.

Current operator remains open with a(editor)/b - panel(panel), each one client.
Do not update its frozen harness. Next: qualify the Escape/Readline explanation,
repair command opening without sending spurious input into terminals, and use a
fresh run for any changed-harness acceptance. No automatic three-in30min trigger
has fired; classification/recurrence review still applies.

20:05 checkpoint supersedes the live-window note: snapshot copied with the
frozen Windows workspace-state helper, then operator finish c82d31d011944fa8a0b5696758e468b5.
Actor exited; controller reported operator completion/acceptance_passed=false.
Complete run copied to evidence/stable-disposal-freestyle-windows-20260913-r1/run-tree/.
TERRA065 single run:5tests/one expected failure on spurious Escape. TERRA066:
same5tests all pass and bash syntax passes after helper ec5d6fa4652dd28d72ecf26c011e7058545b6e9566043ad641bdd552273bb963.
This does not substitute for fresh native GUI controls in both enabled lanes.

Original PNGs were inspected at native2734×1728 resolution. Request receipts,
logs and capture text remain in the live run and copied evidence directory
`evidence/stable-disposal-freestyle-windows-20260913-r1/`.
Resource budget2GiB per host plus10GiB margin; Arch100GB floor. Latest observed
19:48 Arch209.55GB available, cgroup4.56/10.74GB, Windows35.90GB available.
No product or GUI-input failure observed in these actions. More varied actions,
full native close/reopen and session/client checks remain required.
