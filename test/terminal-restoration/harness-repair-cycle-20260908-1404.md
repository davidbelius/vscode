# Reopened label-observer repair — 2026-09-08 14:04 UTC

Trigger: recurrence of the previously repaired label-whitespace mechanism,
not three new failures. The 13:56 helper-return-value invocation failure is
also retained; passing it later did not erase it.

In native local operator `~/persistence-reload-control-insiders-local-20260908-r1`,
an ad-hoc read of each panel row's `innerText` returned `[' bash', ' a', ' b']`.
The supplementary assertion compared that against `['bash', 'a', 'b']` and
failed before sending Reload Window. The screenshot agrees with the intended
three visible labels. This is a harness observation failure, not evidence of
terminal loss. The failure occurred approximately 14:04 UTC; its tool output
contains the exact returned list and AssertionError. Do not invent a precise
second from the later cleanup receipt.

The previous 04:20 cycle qualified a shared label observer for the different
single-toolbar/list/editor renderers. This attempt bypassed that observer and
reintroduced a raw-row whitespace assumption. Its qualification did not prevent
an ad-hoc caller from independently reimplementing the incorrect contract.
Under the recurrence rule, reopen immediately. The operator was finished at
14:04:42 and cleanup passed14:04:43, with controller1758421 and child1760784
gone. Its operator status is passed/acceptance false because operator shutdown
succeeded; the separate failed supplementary check is explicitly NOT a pass.
All artifacts remain under the original run and its workspace evidence copy.

## Repair

- `operator_terminal_observation.py` observes a live operator using the frozen
  `gui_menu_observation.mjs::visibleTerminalLabels` implementation. It respects
  the existing command helper's string return contract and validates the CDP
  envelope. It preserves wrong, blank and duplicate visible labels.
- Added the actual icon-leading-space panel fixture to the shared DOM tests:
  the discarded raw-row expression fails the expected-label comparison, while
  the qualified label-only observer succeeds without changing product names.
- `persistence-neighbor-control.py` uses these shared observations and the
  existing native operator/settings/lifecycle requests for the same control in
  both environments. It refuses a reused control directory, stops on any failed
  receipt, does not replay GUI actions, and retains observations/captures before
  reporting an assertion failure. It leaves the window available for inspection.
- This control checks a persistence-disabled ordinary bash neighbor, enables
  persistence in Workspace Settings, creates/renames native tmux panels a/b,
  then checks Reload and full normal close/reopen. It also checks the original
  tmux pane/shell/cwd and exact client counts. It is not a final freestyle pass.

## Qualification

Four operator-observer tests, three control tests (including both platform
paths and eight success/failure variants), and sixteen shared DOM cases pass
in the workspace and on ArchSurface. These deliberate failure fixtures are
not additional real failed workflow attempts. Full runtime checks and live
local/Windows native controls remain qualification gates.

Fresh local operatorr2 is starting with frozen repaired scripts; after it
qualifies, qualify Windows sequentially. Keep this repair open until both
affected GUI paths qualify. Then resume the Stable-composition audit and all
remaining master gates automatically. No VS Code/extension source, package,
personal profile, or installer was changed.
