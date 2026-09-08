# Local panel-content observation — 2026-09-08

Status: a retained screenshot observation, **not a diagnosed product defect**
or an additional accepted fix. Check the live GUI before classifying it.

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
