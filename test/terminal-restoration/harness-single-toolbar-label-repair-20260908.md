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
