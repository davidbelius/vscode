# Vibe coded regression test for an apparent terminal restoration bug

Branch: `test/terminal-hidden-tmux-client` in `/workspace/vscode_repo`.
Worktree: `/home/dev/vscode-test-hidden-tmux-client`.
Base: unmodified Insiders source `de8cc55dae905582f191fdcfb6dff8c811a743c4`.
No production changes and no diagnosis/fix branch have been made for this issue.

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

The exact-count detector is validated against the observed failure. Reliable
fresh reproduction, source/binary provenance and the three-environment red
matrix remain pending. No fix, backport or release gate is claimed passed.
The upstream research gate follows a demonstrated red current-Insiders
regression; do not classify similar reports as the same bug before that.
