# Windows missing-PTY initial display — 2026-09-08

Status: RESOLVED AS A MISTAKEN SCREENSHOT INTERPRETATION, 11:21UTC. The original
retained r2 screenshots show the complete prompt. The prior blank-surface
description below was wrong; no blank-output product defect is established.
This correction does not waive the remaining candidate validation gates.

## Correction from the original evidence

The first post-reopen capture50b85896744a4156a30431f8dc756887 and later
5bbaada1418946018d6ce1793c10e0d2 have the same SHA256:
`b71102d4637c4c18ab156002fd7e8a7c569a0e8a38ac7bb21da9407d4c6e655b`.
Re-opening the actual images shows the complete
`[vscode-patch-agent@archsurface workspace]$` prompt and outline cursor in
the correctly named editor. Neither image is blank. The pre-close capture
d3577afd12b44334af0b0f123d5ae02b also shows that prompt.

The post-click capture5cb94aa307ef4e6584d139c533325c7c and post-Enter capture
59fc5f9a504c4d4682348b8d8bfb91f9 are byte-identical too, SHA256
`ff549c32d77da2b539b399a619eb096f914332de6222879f32b3055391c4debd`.
They show the complete prompt with a filled cursor, not only its end.
All four workspace hashes were checked against the original retained
ArchSurface files and match. There is no evidence that Enter restored missing
content. The earlier prose interpretation, not the captured image, was faulty.

Original error timestamp10:13:26, reclassified11:21UTC as an agent/evidence-
interpretation failure, not a new product defect or screenshot transport bug.
Retain that original timestamp in harness history; do not count the two
unchanged frames as separate attempts. Reassessing the original30minute window
includes the09:47/09:48/09:50 failures and would have triggered a repair then.
The retrospective repair is to verify and correct the primary evidence before
continuing, not modify VS Code rendering. The new OS capture was qualified and
remains useful, but does not justify the original misreading.

Future visual findings must name the exact frame/hash and be checked against
the retained full image before treating a summary's visual description as
evidence. An alternate capture can corroborate a finding, but reread the
original first. The r3/r4 successes are corroboration, not the reason for
withdrawing the original claim.

## Recorded sequence and original interpretation (withdrawn where noted)

Native, Terminal Sessions-free operator
`~/missing-pty-setting-windows-20260908-r2`, Insiders integration
f884968bbeeffc1c7bc850ff14c5b2d1a0393ce7, matching ArchSurface server.
Ordinary bash default; selected explicit Matrix native tmux1, renamed it
`fallback-a`, moved it into an editor, then disabled persistence through native
Workspace Settings. Settings closed with native Escape. No database mutation,
internal command invocation, tmux detach, or process kill was used as input.

Pre-close10:12:13: editor ID192/PID1508721, original tmux launch arguments and
static title were serialized. Session
`native-handoff-19527-fd1c20e55b7d62bc39fe46e5-1` had one client1508721
(start32565139), pane%1666, shell1508723, unchanged workspace cwd.
Normal close0714fe3592074cd7b42cd20311022d39 completed10:12:37.
Closed-state10:13:01: client gone, no attached clients, same original shell,
saved editor still ID192 with title and original executable/args.

Reopene17dc7cc82734f1dbbf8ae9890fe5481 completed10:13:25.
Windows terminal.log20260908T121318 explicitly records failed attachment to
ID192/PID1508721 at12:13:23.549 Windows local time. One replacement client
1511752 attaches to the unchanged pane/shell/cwd. The repaired collector
retained that actual warning correctly.

The original interpretation incorrectly said the editor was blank in capture
50b85896744a4156a30431f8dc756887 at10:13:26 and again in
5bbaada1418946018d6ce1793c10e0d2 at10:14:15. It was not merely a sampled
startup frame. The xterm screen had nonzero dimensions683×748 CSS pixels;
activeElement was BODY. Read-only DOM receipt: `operator/blank-editor-dom.json`.

Native clickf3557616f1b548c4b02b2b86f1f70b7a at10:15:30 targeted the observed
terminal client rectangle. It focused `.xterm-helper-textarea`, but inspected
capture5cb94aa307ef4e6584d139c533325c7c showed only the prompt-end/cursor area.
Native Enterb008e5d98f2e499e9d12a1bf5cacf006 at10:16:22 was followed by a normal
prompt in inspected capture59fc5f9a504c4d4682348b8d8bfb91f9. No additional
terminal or tmux client was created. The name/location/session checks passed,
but the initial-display anomaly is not resolved by the later prompt.

## What this does and does not establish

- Actual unavailable-PTY fallback is now demonstrated in both enabled GUIs.
  The older title-only case could instead pass through ordinary buffer revival.
- The Windows observation is a controlled coverage probe, not the final
  freestyle acceptance round and not the exact personal-installation handoff.
- These captures use the existing CDP screenshot path. The later primary-image
  audit above withdraws the blank-output claim. In general, distinguish actual
  initial-output/rendering behavior from screenshot/canvas-readback behavior
  before classifying a new product defect. Do not infer the cause solely from
  a surviving tmux shell or a prompt appearing after input.
- Keep the initial blank frames and later changed frames separate; do not
  overwrite the initial evidence or silently add an Enter to make the test pass.
- A replacement process created with persistence disabled is intentionally
  non-persistent. A subsequent absent saved-editor record is not by itself a
  product regression. Assert the saved-editor precondition before reopening,
  and live GUI/title/session identity afterward.

## Next checks

### Fresh marked control, 10:55 UTC

Windows native operator `~/missing-pty-setting-windows-20260908-r3`, samef884
client/server, passed the causal fallback and initial-display checks. Before
closing, ordinary GUI terminal input printed `OS-CAPTURE-MARKER`; OS capture
c5bb96f754c74d5d9b27f0ecbbf24906 and CDP4825ea386a18470da59c2eb85c9b48a4
both showed it. The OS observer was also qualified on the empty workbench.

The named editor retained tmux session
`native-handoff-19527-038023d0728bf66d824ce9fc-1`, old client1520322
(start32725019), pane%1667/shell1520324. Workspace persistence was disabled
through Settings, acknowledged a37bd95d8d5f46aaae45e3324e38c2da10:53:06.
Native Escape closed Settings. Before-close snapshot10:54:05 retained editor
ID250/PID1520322/title`fallback-a` and the original executable/arguments.
OS captureceb0dae3ebc945d9801d7efeaf226ffc showed marker and editor correctly.

Normal GUI closebe3f6bcad5a44c308ef024671d594c02 finished10:54:19;
closed-state10:54:47 proved the client gone, zero attached clients, same
pane/shell/cwd, and unchanged saved editor. Reopen28a7806c12ee44269e40dee4d4b602cc
finished10:54:57. Before any further operator focus/input, OS capture
75f45ca07653480e828ff45a48f71f5910:55:01 and CDP223e317818d049b09f7c28668d404a93
both showed the complete marker/prompt in the single correctly named editor.
The actual Windows terminal warning12:54:55.827 explicitly ties failed
attachment to oldID250/PID1520322. Replacement client1529060/start32847477
is the only client; original pane/shell/cwd survived. Read-only capture-pane
also contains the marker. Receipts, snapshots, logs and screenshots retained.

This is a positive control, not an explanation of r2. Repeat the earlier
unmarked sequence with OS capture before classifying the initial blank as
either product failure or screenshot behavior. No production change has been
made and no candidate acceptance is claimed.

Input-boundary clarification: the shared `launch()` function sends native
Escape after workbench readiness on every launch, including r2 and r3. These
are captures before subsequent operator input, not before all startup input.
The OS capture itself performs no focus, redraw, resize or input action. The
unmarked repeat retains the same launcher behavior as the original observation.

### Unmarked repeat, 11:04 UTC

Windows native operatorr4 (`~/missing-pty-setting-windows-20260908-r4`) also
passed causal fallback and initial-display checks. It followed the unmarked
r2 sequence: create explicit tmux1, GUI rename`fallback-a`, move into editor,
disable Workspace persistence, Escape, normal close/reopen. OS capture
ff3dd7ab37ac46ee80bfdf66e2d3ad7011:02:36 showed the prompt before closing.
Before snapshot11:03:07 retained editorID307/PID1532915/start32876259,
session`native-handoff-19527-d92130b89915f2a125fb0517-1`, pane%1668/shell1532917.
Closef68b9f1d144f4e3f87b54dca6a1f6b4011:03:43; closed snapshot11:03:46 proves
old client gone, unchanged editor data and original shell. Reopen
dc839eac40054d1f82f41f66cba9a8fe11:03:57; OS32a9772c6d7a420ea546e2a7854b13e1
11:04:01 and CDP75302a20f1184422a977b189144dac9d11:04:02 both show the complete
prompt in the one correctly named editor. Log13:03:54.980 explicitly records
failed attachment toID307/PID1532915. One replacement client1535332/start32901393,
same shell/pane/cwd, and read-only capture-pane contains the prompt.

Operator finished11:05:14; controller1529879 and child1532323 confirmed gone
11:05:22. Evidence copied into the workspace; original profiles retained.
At this point the two fresh successes did not explain the purported r2 blank
observation. The subsequent primary-image audit above resolves it as a mistaken
description, not an intermittent product failure.

The existing missing-PTY GUI regression has now been strengthened with native
Settings and causal attachment evidence, keeping ordinary revival separate.
Fresh local automated qualification passed11:19:45; Windows qualification is
next. Inspect initial terminal content as well as identity/title. The original
blank-output claim has been withdrawn based on its own retained images, so no
rendering diagnosis/fix is authorized by that mistaken observation.
