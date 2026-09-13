# Local integration profile-menu observation

Run integration-disposal-insiders-local-20260913-r1 ended unresolved_failure
11:40:04 UTC; controller3730697/start76296242 absent11:40:17. Disposal GUI and
packaged-server checks passed first. Windows was not dispatched. Preserve this
full attempt; it is not a completed integration pass.

The first profile-creation assertion expected two visible terminal rows with
regression-bash-1 selected, but every late observation had tabs=[] and input
not focused. Parent inspected both original PNGs: only the original bash
terminal is visible, as a single toolbar tab. The failed image has chat input
focused. No new terminal is shown. This does not yet demonstrate a created
terminal losing its selection.

The menu JSON reports Regression Bash Profile at1145.71875,378.5. The same
step's workbench screenshot contains no visible popup. Native X11 helper sends
_NET_ACTIVE_WINDOW before every click, even when the window is already active;
this might dismiss the menu. Another possibility is a different CDP page/menu
coordinate space: the driver selects among all page targets independently for
each read. These are hypotheses, not accepted causes or a new VS Code defect.

Diagnosis adds read-only per-target CDP geometry and before/after X11 activation
traces; no pointer logic, timing, product code or assertion is changed. Qualify
helper syntax/unit controls before a fresh focused diagnostic attempt. Retain
failed profile, extension and client logs under
`evidence/integration-disposal-insiders-local-20260913-r1/`.
Classify and evaluate recurrence/failure accounting after the mechanism is
established. Do not silently retry the full matrix or waive this gate.
