# Native one-terminal observer repair

At 2026-09-08T04:13:20Z, the first automated native round-trip run
`native-panel-roundtrip-automated-windows-20260908-r1` stopped immediately
after creating/renaming the panel terminal. Its screenshot and GUI text show
`a - workspace`, with the correct original tmux client. The assertion instead
read `[null]`: it assumed every terminal label has a `.label-name` child.
VS Code's single-terminal toolbar renders text/icon nodes directly, unlike
the panel list and terminal editors. This is a harness oracle failure, not
a product RED. Preserve the run's original unresolved result and this explicit
classification; do not rewrite it as a pass.

It counts once at its original timestamp. The earlier 03:47:31 input-focus
miss also remained within the rolling window when this failed; these two
attempts do not cross the third-failure trigger. Older history remains in the
command-palette repair note. No failed attempt was erased by the correction.

`visibleTerminalLabels` now distinguishes the single-toolbar, list and editor
renderers. The scenario still requires exactly `a - workspace` in its single
panel fixture and exactly `a` in the terminal editor; it never accepts a
substring such as `a` in `bash`. Five focused DOM fixtures cover all three
renderers, hidden/nonterminal tabs, blank names and wrong names. All fourteen
menu/label observer cases pass. The screenshot also confirms the earlier
stale local extension badge is absent in this fresh Windows workbench.

The repaired harness requires a fresh frozen Windows run and local control.
Their live qualification and product results are pending, not implied by unit
coverage. The previously observed manual native product RED is unaffected.

The new `remote-revived-id-workspace-source-fix.json` manifest is separately
for source checks only. It pins independent RPC fix dae0b2f2f8f, not the GUI
candidate08c61; its local paths only supply the source-test display. Never use
that manifest to claim a matching GUI package exists or passes.

## Third-failure trigger and second correction

The fresh Windows r2 failed at04:20:17 UTC: the single-toolbar observer now
found the element but returned raw `a  -  workspace`, while its screenshot and
rendered GUI text show `a - workspace`. VS Code renders collapsed whitespace;
the observer incorrectly compared raw textContent with the rendered label.
This is another actual harness attempt failure, retained separately from r1.

Together with04:13:20 (label structure) and04:17:58 (missing generated Electron
types), this crosses the rolling threshold. On detecting it, enter the outer
repair loop, preserve both GUI attempts, and request scoped termination of
source-check r2. The source run already passed typechecking with the corrected
declarations; an interruption is not full source acceptance. No active personal
VS Code or unrelated tmux session is stopped.

A new focused fixture reproduces the double-space mismatch and failed before
the correction. The observer now reads the toolbar's rendered innerText, not
raw textContent; exact-name, count and tmux assertions are unchanged. All15
observer cases pass after correction. Both enabled GUI environments must
qualify this observer on fresh smoke + focused runs before leaving repair.
Preserve the failure history and rerun the interrupted source gate afterward.

Local r1's qualification at04:27:16 found a further expectation error: its
visible single-terminal label is exactly `a`, not the remote fixture's
`a - workspace`. The rendered-text observer now reads that correctly, but
the scenario had assumed the remote description on both platforms. Count this
actual failed qualification attempt and remain in the same repair cycle.
The scenario now expects the exact platform/remote-context label observed in
the real GUI. Ten oracle fixtures exercise local, remote and editor forms,
and reject wrong, blank, null, duplicate or absent labels. The local fixture
was RED before this correction and all ten are GREEN afterward. Fresh live
qualification is still required; none of these failures is a product RED.

Final live qualification: local r2 passed smoke and the full focused round trip
at04:31:42; Windows r3 passed smoke and all label/lifecycle checks, then exposed
the intended zero-tmux-client product RED at04:36:50. Both final screenshots
were visually inspected. The observer repair qualifies in both enabled lanes;
this is not acceptance of the unfixed Windows product. See the consolidated
`harness-repair-cycle-20260908-0420.md` checkpoint for resume/history semantics.
