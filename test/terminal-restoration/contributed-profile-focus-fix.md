# Vibe-coded bug fix for an apparent VS Code contributed-profile focus race

September9 11:50UTC fixture qualification update: independent branch head
`d466f45ec69a9e7c3a168bf3d4037a6033e78413` changes only test teardown from the
previously GUI-tested8241 runtime. The exact same test file on raw Insiders
4a28591e50a1e05dfeab35cd4a41243d1118a67e has three intended acknowledgement/
identity REDs and no teardown leaks. On d466 all source gates passed11:50:21:
1200 broad Electron+15upstream pending,10storage and6API/registry checks,
typechecking, layers and transpilation. Parent reviewed TERRA-004's actual
source/status/API receipts. The one-shot fixture events and process-open/data/
close sequence occur only in teardown, after unchanged race assertions.
This isolates acknowledgement coverage from the independent older Stable
disposal bug without suppressing leak checks or importing that fix. Adapt this
fixture to Stable only after this Insiders qualification. Prior GUI receipts
remain pinned to8241; no new d466 package or full GUI acceptance is claimed.

Independent branch: `fix/contributed-terminal-profile-focus-current`, directly
based on unmodified Insiders `1512d0c4bf14ee644cf3e8617930beae20999e00` plus this
issue's test/documentation commits. The diagnostic branch is retained separately;
its sequence instrumentation is not part of the fix. No Stable backport yet.

Initial fix commits: `e3b6d7ba608` and `b33242b55dd` (additional concurrency coverage).
Current source-tested fix: `8241f4027d6d00e2f5b7886b8276c24d9fe9160d`.
Independent source and both enabled packaged GUI checks now pass. Integration,
Stable and outer freestyle acceptance are separate gates.

Source run `source-contributed-profile-focus-fix-20260908-r3` passed at21:28:26UTC:
compilation, layers, transpilation,1,200 Electron tests+15existing pending,
10 storage tests and6 terminal API tests. Controller2123953 and final child
2124831 were verified gone. Both ordinary-shell and custom-PTY acknowledgement
checks, reverse-order concurrent identities and the target-selection/cancellation
tests passed. R1's explicit-return compile error and R2's custom-PTY fixture
cleanup failure are retained; they are not silently counted as successful runs.

## Boundary and implementation

The public extension API still creates and returns a Terminal synchronously.
Internally, the extension host retains the asynchronous creation promise for
both shell-backed and custom-PTY terminals. The contributed-profile RPC joins
that promise and returns the main thread's numeric instance ID only after
creation is acknowledged. The existing main-thread forwarding layer carries
that ID without guessing from an array or subscribing to global open events.

TerminalService looks up and focuses that exact instance through its proper
panel/editor host. The default-profile and no-process-support fallback paths
also return that exact instance. They no longer infer identity from the last
element or the old array length. Internal Agent Host profile providers return
their created instance ID too. Cancellation returns no terminal and does not
select the previous terminal. This is one creation-acknowledgement/ownership
change, not a new persistence implementation or a Terminal Sessions workaround.

Source coverage includes the original delayed-creation regression, custom PTYs,
reversed completion of concurrent creations, panel/editor identity selection,
and cancellation. Compilation and actual execution remain required; a mock
test does not establish every GUI or concurrency behavior.

## GUI regression evidence before this fix

Both runs used unchanged Insiders integration `f884968bbeeffc1c7bc850ff14c5b2d1a0393ce7`,
matching server where applicable, and the pinned minimal fixture. Neither
activated Terminal Sessions or invoked its tmux profile.

- `contributed-profile-focus-automated-local-20260908-r1`: PASS at 21:10:22 UTC;
  both dropdown creations selected the new terminal with keyboard focus.
- `contributed-profile-focus-automated-windows-20260908-r1`: RED at 21:14:07 UTC;
  the first contributed terminal was present but inactive, while bash remained
  active and keyboard-focused. The failure persisted throughout read-only
  observation, with no corrective row click or terminal typing.

Each run passed its own four-cycle GUI smoke. Controllers and children exited,
and fixture uninstallation succeeded. Complete scoped evidence is copied under
the workspace evidence directory with those run names. Screenshots were
visually inspected. This local/remote difference is the manifestation of the
diagnosed race, not evidence that a source assertion can substitute for GUI
acceptance. The raw-upstream source RED is documented separately. The raw-upstream local
GUI control f7de0d02fdf passed at21:41:24UTC with both new terminals correctly
selected. The matching raw Windows GUI control is RED at22:22:46UTC, showing
the same wrong-terminal selection throughout30seconds. That run removes the
earlier native setup-only TS dependency as well as avoiding TS activation.
See contributed-profile-focus-package-controls-20260908.md.

Independent8241 local GUI r2 PASS22:26:15 with no TS setup requirement; its
full final image was reopened and the selected new row/complete prompt verified.
The independent Windows package passed22:56:55; explicit Insiders package
configuration passed22:57:57 and its native client/server/signing preflight
passed. Independent Windows native-focused GUI r1 PASS23:48:41UTC, elapsed
186.8seconds including its own four-cycle smoke and cleanup. Controller2264828/
start37471344 and final child2267507 verified gone. Preflight records no TS
setup requirement/extension, and the minimal fixture uninstalled afterward.
Both dropdown creations selected/focused exactly the new terminal, with no
corrective row click. The final original-resolution image is SHA256
`c518ac955e4d21e2c527d414a9915b0d8718f63708d09ca7de6279c71bfafc25`;
it shows three rows, the new third row selected and its full prompt/cursor.
Evidence: `evidence/contributed-profile-focus-independent-windows-20260908-r1`.

Integration branch `integration/terminal-restoration-contributed-profile-focus-current`
now combines the previous f884 integration and independent8241 fix at
`966d68056426fd743750419c9b876f13e4422486`. Only overlapping test imports needed
manual merge resolution; both existing and new test cases were preserved.
Source gates PASS22:14:59 (1259Electron+15existing pending,11storage,6API).
Matching Linux desktop/server packaging PASS22:32:13/22:40:57, and local
focused GUI r2 PASS22:44:34 (both creations plus its own four-cycle smoke).
Full local33-case matrix PASS23:21:09; controller2178554/start37110334 and child
gone. Windows966 package PASS23:26:21; exact compatibility configuration
PASS23:45:23, productSHA6164ab25d2802b833bc073e12c7fe9a663ed3c3020a6d81630c02e5fcbd5fde5.
Receipts/log in `evidence/contributed-profile-focus-integration-windows-build-evidence-20260908`.
Windows integration focused GUI r1 PASS23:52:18 including its own4smoke and
cleanup; both exact newly created rows selected with keyboard focus. Final
original-resolution image SHA256
`df73d51bc44e1be8a81b1eab3d7783d26e5284aef6c19ca55eb909895ba25f38`.
Full33 Windows r1 PASS September9 01:13:15UTC,4776.6seconds, including own
smoke, frozen-input verification and scoped cleanup. Controller2272167/
start37519685 and child2274707/start37538277 verified gone. All33 explicit
case passes and no command-log harness-failure markers; evidence copied under
`evidence/contributed-profile-focus-integration-full-windows-20260908-r1`.
The profile-dropdown close/reopen original screenshot was inspected: three
panel rows and a complete prompt, SHA256
`8741f00c1e61736417381f216cb249a93cf4730caa81941a6c10daa86e156a36`.
Full exact-name/session assertions passed separately from the visibly truncated
row labels. The independent branch remains based directly on raw1512.

## Gates still open

September9 update: the separate cursor observation has completed its raw GUI,
upstream PR head/base, diagnosis and independent fix gates. It is a Readline
defect triggered by VS Code's transient equal-split resize; the independent
VS Code change removes that unnecessary resize. See
`terminal-tab-list-transient-resize-fix.md` and its referenced upstream evidence.
The27-fix Insiders combinatione2db3a2bc771 passed all34 local checks and both
Windows focused checks; full34 Windows passed September9,08:33:33UTC with
final cleanup. Both original controller/dispatcher processes are gone. Neither
pending fix has been backported to Stable yet. Those independent backports,
matching Stable matrices, fresh Windows freestyle and exact personal installer/
launcher tests must pass before handoff. No personal installation was replaced.
