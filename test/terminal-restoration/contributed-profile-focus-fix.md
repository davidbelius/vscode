# Vibe-coded bug fix for an apparent VS Code contributed-profile focus race

Independent branch: `fix/contributed-terminal-profile-focus-current`, directly
based on unmodified Insiders `1512d0c4bf14ee644cf3e8617930beae20999e00` plus this
issue's test/documentation commits. The diagnostic branch is retained separately;
its sequence instrumentation is not part of the fix. No Stable backport yet.

Initial fix commits: `e3b6d7ba608` and `b33242b55dd` (additional concurrency coverage).
These are implementation candidates, not accepted GUI-tested fixes.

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
acceptance. The raw-upstream source RED is documented separately; a packaged
raw-upstream GUI baseline has not yet been established for this issue.

## Gates still open

Independent source-fix checks, independent packaged GUI controls, integration
compilation and both enabled full Insiders matrices; then independent Stable
backport and corresponding matrices. The separate initial-hint/resize overlap
remains unresolved, including its upstream PR gate. Fresh Windows freestyle
and exact personal installer/launcher tests must pass before handoff. No personal
installation or accepted build was replaced.
