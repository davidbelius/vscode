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

## Focused diagnosis and candidate qualification

The focused diagnostic `profile-menu-local-diagnosis-20260913-r1` reproduced
the same failure at11:49:28 UTC; controller3737458/start76362173 was absent
at11:49:41. Its original evidence is retained under the matching evidence
directory. Only one CDP page was present, focused and visible, with screen
origin240,90, viewport1440×900 and DPR1. Selected/active X11 window12582915
remained unchanged through every click. Thus multiple-page selection is not
supported by this attempt. A transient menu can still be dismissed without
changing the active window ID; this remains a hypothesis.

The isolated mock control on the unchanged helper failed exactly the active
window case: one unnecessary activation request instead of zero. The inactive
window activation control passed. See
`evidence/x11-active-focus-red-20260913-r1.txt`. This demonstrates an input
boundary property, not yet the cause of the real GUI failure.

Candidate change skips the activation request only when the chosen client is
already active. Terra029 is qualifying the mock/runtime controls and then one
fresh focused GUI attempt. No production changes or weakened assertions are
included. The two actual failed GUI attempts remain counted at11:40:04 and
11:49:28; a third within30minutes triggers the formal repair audit.

Qualification completed11:59:48 UTC; controller3742144 was absent12:00:01.
Both mock controls, runtime107 and menu/profile controls passed. The fresh
focused local GUI passed two consecutive profile creations with exact counts,
new labels, selected rows and keyboard focus. Parent reviewed original
`contributed-profile-created-2.png` SHA256
`99a7e87bc3ea0c13f962e26ae0f2844064c26d0836edd2b86f1d23e18f61de27`
and its selection JSON under
`evidence/profile-menu-local-focus-candidate-20260913-r1/`.

This supports redundant activation as the input mechanism and qualifies the
guard for full-matrix rerun; it is not a completed integration pass or proof
that every popup interaction is robust. Test branch
`test/harness-x11-active-focus-20260913` retains011ff9186ca; diagnosis branch
retainsce3b65b4d65; candidate fix branch
`fix/harness-x11-active-focus-20260913` retainsa97ac93928e. No VS Code fix added.
Two failed attempts did not cross the three-in30 trigger; this is an isolated
harness correction, not an extra formal REPAIR or comprehensive IMPROVE.
