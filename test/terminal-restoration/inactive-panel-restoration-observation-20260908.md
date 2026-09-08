# Inactive panel observation — corrected inspection error

## Correction confirmed23:29UTC, qualified23:44UTC

The historical blank-panel descriptions below are FALSE. The unchanged
current966 screenshots contain the complete prompt. Reopening at original
resolution and measuring rectangle `(360,625,590,30)` confirms1545 foreground
pixels at contrast threshold32, bounds `(370,631)-(727,649)`, in BOTH the mixed
round3 and native no-input5s images. Their exact prompt-region RGB hash is
`2d0d9b44f32a89cb74a08910c36b08d8f24d45a73b98c930619550dca1f56ffc`.
The whole-image hashes below are unchanged. `body.innerText` omits canvas
content, so its lack of prompt text was not corroborating evidence.

A separate native GUI operator on966 created a plain bash terminal, closed
and reopened the GUI, and captured the physical display without corrective
focus/input. Its complete prompt remains visible with Chat focused; physical
image SHA256 `7d6d22935960dc50eda61a5375d494b4d428e423e61bc4992003aa4b45aa9dcc`.
The operator and its four-cycle smoke completed23:29:24 with cleanup verified.
This observation is resolved as an evidence-interpretation error, not a new
VS Code or Terminal Sessions defect. The full33-case local matrix passed its
unchanged assertions23:21:09. Windows/full/Stable/freestyle gates remain open.
The distinct hint/cursor-resize observation is NOT resolved by this correction.
See `harness-repair-cycle-20260908-2329.md` for repair/tests and exact receipts.

## Superseded historical observation (retained, not current findings)

Observed while inspecting local integration966 full-matrix evidence on
2026-09-08 at23:07–23:10UTC. Do not infer a missing process, a newly introduced
regression, or a product pass from this screenshot alone.

The third restart of `terminal-sessions-hard-evolving` has one named panel
terminal (`workspace#1`) and three editor terminals. The selected editor shows
a complete prompt. The panel toolbar retains its terminal name, but the panel
content area is blank in the retained frame. The topology and four original
tmux-session/client assertions passed; these assertions do not check inactive
panel output. The screenshot follows ten seconds of topology observations.

Main agent reopened both complete original images, not crops or a previous
prose interpretation:

- Current966: `evidence/contributed-profile-focus-integration-full-local-20260908-r1/matrix/terminal-sessions-hard-evolving-state/artifacts/round-3-after-restart-settled-topology.png`,
  SHA256 `255b2d33dfb849fcba07557473c0efcafd8f6ff651c6e3fa08b9529c53a80f33`.
- Earlier passing f884 control: `evidence/launch-metadata-full-local-20260908-r2/matrix/terminal-sessions-hard-evolving-state/artifacts/round-3-after-restart-settled-topology.png`,
  SHA256 `146ca37685e5bff6518bd638955efec1011fe54e1fd9ddf366ca4bc1e0e4bc03`.

Both show the same blank inactive panel. They differ in notification/status
details and are not byte-identical. This is not evidence that the new focus
fix caused it. No correction is made to the earlier, distinct first-frame
misreading documented in `local-panel-initial-paint-observation-20260908.md`.

Before final acceptance, directly inspect the same state through the GUI:
compare before/after native panel focus and editor selection, preserving the
initial frame and exact tmux identity. Determine whether output is intentionally
deferred, transient, or persistently absent despite a visible active panel.
If it is a genuine product failure, reduce it without Terminal Sessions where
possible and follow the isolated regression/research/diagnosis/research/fix
workflow. Do not add a production fix, defect number, or an automatic corrective
focus click to the existing assertion based only on these frames. The ongoing
matrix may finish its existing assertions, but final freestyle/handoff must not
silently discard this unresolved observation. No test input or code was changed
while the frozen matrix was active.

## Native panel-only frame —23:19–23:21UTC

The completed native `native-reload-close-during-startup` case also shows a
blank panel, with three retained labels and the Chat input focused. Its
five-second no-input image is SHA256
`2929ff3d27b9adbd067161eab978469dfcb5c5f2390c81a2b719b3dc2b4b9211` at
`evidence/contributed-profile-focus-integration-full-local-20260908-r1/matrix/native-reload-close-during-startup-state/artifacts/rapid-close-after-reopen-no-input-5s-ui.png`.
The matching text capture has rapid-close-a/b/c and no prompt text; the tmux
client oracle reports PASS with no mismatches. Those facts do not distinguish
an absent rendered surface from an inactive/capture-only effect.

The earlierf884 first frame was also reopened and is blank:
`evidence/launch-metadata-full-local-20260908-r2/matrix/native-reload-close-during-startup-state/artifacts/rapid-close-after-reopen-ui.png`,
SHA256 `c13d176f8e9f3a2e405fd05970d4ddb615d2196ca5bb4934b8de7adbbd239c40`.
That earlier run has no separately named no-input5s image; do not invent one or
equate its first-frame timing with the current later sample. This broadens the
live-GUI check beyond Terminal Sessions or mixed editor/panel placement, but
still establishes neither a new source defect nor the cause of a blank frame.
An independently captured physical-screen image, where available, would help
distinguish a CDP capture/render issue from a visible product failure.
