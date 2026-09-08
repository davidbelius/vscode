# Inactive panel rendering observation — not an established new defect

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
