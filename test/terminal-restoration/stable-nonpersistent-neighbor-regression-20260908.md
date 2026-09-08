# Vibe coded regression for an apparent Stable backport/integration bug

This is not currently classified as another upstream VS Code bug. It is
Terminal Sessions-independent. The initial reproduction below is historical;
the corrected Stable50fa composition retains already-validated Insiders
behavior. Its local native GUI rerun passed on September8 (update below).

## Native GUI reproduction

Actual Stable5c2e8e2eb17082abeae7f45c689eb36ee9c9b8f1, local native operator
`~/persistence-reload-control-stable-local-20260908-r1`:

1. Disable persistent sessions through native Workspace Settings.
2. Create ordinary bash. Its backend creation flag is shouldPersist=false.
3. Re-enable persistence in Workspace Settings, keeping that bash open.
4. Use the native profile picker to create two tmux terminals, rename a and b.
   Both backend creation flags are true; original sessions have one client each.
5. Reload Window. Do not create/rename/move another terminal afterward.

Before-reload captured02072faf3054639a865a6b48ed6be3e shows bash,a,b.
The after-reload labelling check fails after its bounded observation window;
capturef8c5b2a4466f4858b8a0c999f7e67820 at14:27:18UTC shows only ordinary bash.
Both original tmux sessions have zero clients, while panes%1779/%1780 and
shells1783409/1783774 survive with unchanged cwd. No normal-close continuation
was performed after that failure. Original images were visually inspected.

Evidence: `evidence/persistence-reload-control-stable-local-20260908-r1/`,
including all native input receipts, settings/captures, exact original-session
snapshots, the failed control result, creation-policy records and a read-only
SQLite backup. The complete original profile remains on ArchSurface. Scoped
operator cleanup finished14:29:58; its clean operator exit is not a product pass.

The identical checked GUI control PASSED on Insidersf884 in both local and
Windows→SSH, including Reload and full normal close/reopen. See
`stable-readiness-guard-composition-audit-20260908.md`. The actual Stable
Windows control also fails after Reload. Linux→SSH remains user-disabled.

### Windows → SSH result

`~/persistence-reload-control-stable-windows-20260908-r1` used the identical
native control and Stable5c2 client/server. Before capture
9a0568fa25d542f2bf8d61c9229959db shows bash,a,b; after capture
ce7bb7da37974557b97bb941eb3920cc shows only bash, after the bounded label
observation expired. Both original images were inspected. Unlike the local
run, remote tmux clients1792413/1793023 still existed at14:45:44, attached to
the unchanged original panes%1781/%1782 and shells1792415/1793025. Visible
terminal loss must not be conflated with shell/client termination.

The allowlisted creation-policy receipt confirms false for original bash and
true for each tmux terminal; the post-Reload default bash also has true.
Original workspace ID dcc3b3e54b025b43efd251eec868c42d. Evidence is in the
same-named workspace evidence directory; original isolated profile/logs remain
on their hosts. Scoped operator finish14:47:25 and cleanup14:47:32 were clean,
not product passes. No normal-close continuation was performed after the RED.

## Isolated regression branch

Canonical branch `test/stable-nonpersistent-neighbor-current`, worktree
`/home/dev/vscode-stable-nonpersistent-neighbor-test`, direct base the actual
affected Stable integration5c2. This is a test-only branch for a downstream
composition defect, not an independent upstream fix branch or an upstream RED.

The branch retains the native GUI control and adds one source assertion:
an ordinary, fully allocated, intentionally non-persistent terminal must not
prevent a different persistent terminal's valid layout from being published.
It supplements rather than replaces the pending-restoration regression.
Source execution is starting at467e0fabb6ebb37e5f4041d45e5bdfdb38917b3a.
This retains regression6cf196 and separately cherry-picks the existing test-only
Stable fixture compatibility ce33698 as467e0fa; production remains exactly5c2.
Do not claim source RED from inspection alone. The paired-snapshot fixture
semantics remain separately audited rather than accepted by this preparation.

Source RED confirmed14:59:19 in source-stable-nonpersistent-neighbor-red-20260908-r3:
compilation/layers/transpilation PASS,1213 Electron tests PASS/15pending,
exactly the new assertion fails with actual[] versus expected[[42]]. No other
test or cleanup failure. R1/r2 did not compile and remain resource-preflight
failures, not product evidence. The separate diagnosis branch is
diagnose/stable-nonpersistent-neighbor-current at a1beeaa3afb3120c1fb7316bbb27502d11477870;
its execution is pending. Upstream Insiders test-only control203a2600e6c221ae6564d4a94878d605430b4b44
is created directly on1512 with no production modifications; execution pending.

First upstream research is recorded in the accompanying upstream-research note.
Required next gates: source RED on the
affected candidate and upstream/Insiders controls without inserting our faulty
guard; first upstream research; separate diagnosis; second research; correction
of the independent Stable backport composition from verified Insiders behavior;
focused/full enabled Stable gates and final Windows freestyle/handoff. Preserve
the separate paired-snapshot backport audit and local panel-paint observation.

## Corrected Stable local GUI — September8 17:14UTC

Packaged50fa, native operator
`~/stable-verified-backports-neighbor-local-20260908-r2`, passed the complete
same control: Settings persistence off, ordinary bash, persistence on, native
tmux profiles1/2 renamed a/b, Reload, normal close/reopen. Both final topology
observations are exactly panel a,b; one client each and original panes%1795/
%1796, shell PIDs1886749/1887056 and cwd survive unchanged. Final screenshot
`operator-b430061f36fc49a1bdfc011805629caa-capture.png` was inspected.
Finish request4cba25612ccf4f049038f139cc60458a succeeded17:14:08; controller
1883472/start35102503 and child1885705/start35109749 were gone17:14:09.
Full evidence is copied under the matching workspace evidence directory.
The Windows mirror run is still required, as are full Stable/freestyle gates.
The original panel-paint allegation mentioned above was withdrawn after exact
original screenshot inspection; it is not a remaining product defect.

## Corrected Stable Windows GUI — September8 17:20UTC

The same control also PASSED with50fa Windows→SSH in
`~/stable-verified-backports-neighbor-windows-20260908-r1`. After both Reload
and normal close/reopen the visible topology is exactly panel a,b, with one
client for each original session. Panes%1797/%1798, shell PIDs1891680/1892244
and cwd remain unchanged. Final CDP capturec158535620ab48ba8084c179f73fca20
and native Windows capture0b874337b72642f5943606b4caa59415 were both visually
inspected; they agree and show complete prompts without an error dialog.
Finishaa877c616e764207986503547316413b succeeded17:20:34, cleanup finished
17:20:41. Controller1888135/start35124716 and child1890475/start35138125
are gone. Full evidence is copied to the same-named workspace directory.
The native neighbor focused gate now passes in both enabled lanes on the
corrected Stable package. This does not replace the remaining full matrices,
fresh Windows freestyle and exact personal-installation acceptance gates.
