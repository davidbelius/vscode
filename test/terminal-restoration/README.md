# Vibe coded regression test for an apparent terminal restoration bug

For new harness runs use [HARNESS.md](HARNESS.md) and
`run-restoration-matrix.py`. This tooling branch consolidates the shared
runner; it does not change VS Code production code or establish acceptance of
an untested product candidate. The issue-specific history below is preserved.

Branch: `test/terminal-hidden-tmux-client` in `/workspace/vscode_repo`.
Worktree: `/home/dev/vscode-test-hidden-tmux-client`.
Base: unmodified Insiders source `de8cc55dae905582f191fdcfb6dff8c811a743c4`.
No production changes and no diagnosis/fix branch have been made for this issue.

Current-Insiders continuation branch: `test/terminal-hidden-tmux-client-current`,
worktree `/home/dev/vscode-test-hidden-tmux-client-current`, based directly on
`1512d0c4bf14ee644cf3e8617930beae20999e00`. The original branch is retained.

## Invariant and scope

One visible test terminal must correspond to exactly one attached tmux client,
not merely at least one. Intentional multiple terminals attached to one session
remain valid when the expected count reflects that GUI topology. Do not apply
the one-client expectation to arbitrary personal sessions or other windows.

`scripts/hidden-tmux-client-regression.sh` adds a mode to the existing native
GUI harness. It creates and renames one terminal through the GUI, moves it to
the editor and back, then performs three cycles of Reload Window and visible
File: Close Window/reopen. It checks rendered topology and exact client counts
for 25 samples after startup and each transition. It uses only stock tmux;
Terminal Sessions is disabled and neither its commands nor index are used.
Existing harness OS input and remote-launch adapters support the three settings.

Run with an isolated test binary and the normal environment-specific adapters:

```bash
VSCODE_TEST_MODE=hidden-tmux-client \
VSCODE_NATIVE_HANDOFF_BASE="$HOME/vscode-hidden-client-unique-run" \
bash native-tmux-bidirectional-restart.sh 19812
```

Do not point this harness at a personal running installation: its existing
cleanup targets the supplied test binary and dedicated debug port.

## Validation so far

- Shell syntax checks passed; six count-oracle self-tests passed.
- The read-only oracle rejects the actual saved freestyle capture
  `vscode-freestyle-windows-remote-20260906T072802Z/artifacts/31-final-clients.txt`:
  session `handofftest-b64c93ce-1` has two clients for one GUI terminal.
- This evidence replay is **not** a red regression on unmodified Insiders.
- Initial local reduction run `vscode-hidden-client-native-red-20260906-r1`
  stopped on saved panel/editor topology mismatch before the target assertion.
  The new mode now uses GUI topology for local checks too.
- The available exploratory Linux package reports commit
  `633604d36b75490c2239eae3268c92a1f54e82d6`, whose relationship to the intended
  source base is unverified. Its runs cannot satisfy the current-Insiders gate.
- Exploratory run `vscode-hidden-client-native-red-20260906-r2` passed the
  initial and first post-reload exact-count observations. Close/reopen was
  blocked by the palette displaying `Close Window`, not `File: Close Window`;
  the run was stopped and that query corrected. The corrected close path and
  remaining cycles have not yet been verified.

## Master-workflow continuation (2026-09-06)

- Windows → Remote SSH reduction `vscode-hidden-client-windows-20260906-r1`
  reproduced the extra-client symptom with stock tmux and Terminal Sessions
  disabled: after its first Reload Window, one rendered panel terminal had
  two attached clients. This used the accepted Stable integration and is not
  evidence of a red unmodified-Insiders gate.
- Added a 30-second follow-up capture after an extra-client observation to
  distinguish transient reconnect overlap from a persistent duplicate; rerun
  `vscode-hidden-client-windows-20260906-r2` also failed. Both clients persisted
  through all 30 follow-up samples. Their PIDs were 2364801 and 2366627, under
  the same PTY host 2361059. The screenshot shows exactly one panel terminal.
  Selected evidence is copied to `evidence/hidden-client-windows-r2` in the
  workspace; full artifacts remain on ArchSurface. This establishes a native
  reproduction on Stable integration, not yet unmodified Insiders.
- Native Windows launch now disables both Terminal Sessions extension IDs.
- Local run r3 exposed another harness close failure. The case now sends the
  native Ctrl+Shift+W shortcut and requires the client to exit. Local r4 passed
  all three reload and real close/reopen cycles. Its package provenance caveat
  above still applies; this is exploratory evidence, not the current base gate.
- Upstream main was checked via `git ls-remote` on 2026-09-06 and now points
  to `1512d0c4bf14ee644cf3e8617930beae20999e00`; the next current-Insiders
  regression gate must account for this newer base rather than assuming the
  previously used September 4 base is still current.

The exact-count detector is validated against the observed failure. Reliable
fresh reproduction, source/binary provenance and the three-environment red
matrix remain pending. No fix, backport or release gate is claimed passed.
The upstream research gate follows a demonstrated red current-Insiders
regression; do not classify similar reports as the same bug before that.
