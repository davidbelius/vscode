# Local panel-content observation — 2026-09-08

Status: **WITHDRAWN at16:25UTC: the original image was misread.** This is not
a product defect or an additional fix. The earlier observation is retained
below for accountability, not as an outstanding acceptance blocker.

The exact original full image was reopened with the image viewer at16:24UTC.
It visibly contains the complete `[vscode-patch-agent@archsurface workspace]$`
prompt in the panel as well as the editor, with both panel names shown. Local
and ArchSurface SHA256 still matchc34a8b6099ac79e0a3799dc8840c1f0e4b1a4ad49fe672c7ff4d45b9e133a19e;
the remote timestamp remains15:37:35.218299422+0200 and size65866bytes.
No image was replaced or taken later to dismiss the earlier claim. Thus the
premise of a blank first frame was false, not merely unexplained/transient.

The added5-second no-input captures remain useful supplementary evidence for
future runs, but no separate rendering diagnosis, fix or reproduction is
justified by this image. Do not count a new VS Code/Terminal Sessions issue,
claim a rendering fix, or keep requiring a probe to explain a nonexistent
blank area. This correction was explicitly reported to the user.

## Original mistaken observation (withdrawn)

The full local f884 matrix r2 passed its32 assertions at13:37:35 UTC. Its final
`native-editor-reload-close-initial-workspace` frame shows the named editor
and its full prompt, plus two restored panel entries, but no prompt/content
in the panel viewport. This frame was captured after the exact layout and
three tmux-client checks. Those checks do not assert initial canvas painting.

- Run: `~/launch-metadata-full-local-20260908-r2`.
- Frame: `matrix/native-editor-reload-close-initial-workspace-state/artifacts/rapid-close-after-reopen-ui.png`.
- Original timestamp: `2026-09-08 15:37:35.218299422 +0200`.
- SHA-256: `c34a8b6099ac79e0a3799dc8840c1f0e4b1a4ad49fe672c7ff4d45b9e133a19e`.
- Workspace and original ArchSurface hashes agree. Full image was viewed.
- The corresponding r1 frame (earlier31-case run) visibly has a panel prompt.

The r2 run has ended; this evidence alone cannot distinguish a transient
snapshot from a persistently blank live panel. It does not establish lost
processes, and it is not the earlier r2 missing-PTY editor allegation whose
original frames were misread and already showed the prompt.

Follow up in a fresh isolated native GUI control, retaining the same mixed
saved-workspace/reload/early-close sequence. Observe the first reopened frame
and a bounded later no-input frame, then inspect the panel using native input
only if needed. Preserve exact tmux identities and screenshots. Include this
check with the pending native readiness controls where applicable; do not
change production rendering or mark a new bug from this single image.
Final acceptance still requires explaining the observation.
