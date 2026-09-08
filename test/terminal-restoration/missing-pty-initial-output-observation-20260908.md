# Windows missing-PTY initial display — 2026-09-08

Status: UNRESOLVED OBSERVATION, not yet a classified VS Code defect or harness
failure. Do not accept the candidate while this anomaly remains unexplained.
No new production fix or logical defect count is established by this note.

## Exact GUI observation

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

However, the named editor's content area was blank in capture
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
- These captures use the existing CDP screenshot path. Distinguish actual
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

Strengthen the existing missing-PTY GUI regression using the demonstrated
native Settings sequence and causal attachment warning, keeping normal revival
coverage separate. Reproduce the initial-display observation in a fresh
Windows case and compare an OS-level window capture with the CDP capture before
sending any focus/input that could change it. Check whether initial terminal
content is present, not just its tab label. If this establishes a product
failure, create its isolated current-Insiders regression, then follow the
research/diagnosis/research/independent-fix workflow before Stable work.
