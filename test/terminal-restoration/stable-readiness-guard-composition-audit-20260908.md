# Stable readiness-guard composition audit — 2026-09-08

This is a release-provenance finding and a hypothesis for GUI verification,
not a newly confirmed product defect or an accepted fix. Do not silently add
another logical defect number from this source inspection alone.

## Observed candidate mismatch

Insiders `08c61b7872fd56d98df0270a41294b6c0eea22a4` retains the independently
tested incomplete-revival guard: defer layout publication when a live restored
instance has `attachPersistentProcess` but no persistent process ID.

Stable `5c2e8e2eb17082abeae7f45c689eb36ee9c9b8f1` additionally contains
`e4caf71bbcc`, `067ba1c8c08` and `dacc979dc17` from its other merge parent.
The final guard skips every layout save when any non-disposed, ordinary,
non-transient, non-custom-PTY terminal has no persistent ID **or** reports
`shouldPersist === false`. Those changes are not in the pinned Insiders
candidate. The preserved `stable/fix-pending-persistent-process-layout-current`
branch starts from integration history, not directly from unmodified Stable;
do not present it as an independent upstream-based accepted fix.

`fix/ordinary-terminal-persistence-current` is also a preserved experiment,
not an ancestor of the current Insiders candidate; it inherits the old
integration stack. Its existence is not proof that this release-line mismatch
has passed the required independent/Insiders-first workflow.

The current Stable unit fixture was changed, rather than supplemented, by
`2b957bb6e2f`, `e1e4a66365b` and `a73833f29dc`. It now asserts that an ordinary
terminal with ID41 and `shouldPersist: false` is merely pending startup.
Insiders retains the original restored-attachment fixture. Thus the two source
suite passes do not test the same readiness condition. Neither a green test
with that assumed fixture nor the historical 27-case Stable local pass resolves
this audit finding.

## Source facts to validate against real behavior

- `BasePty` constructs both `readonly id` and `readonly shouldPersist` together.
- `TerminalProcessManager.persistentProcessId` returns `_process?.id`;
  `shouldPersist` returns reconnection eligibility or `_process.shouldPersist`.
- The creation path computes persistence from feature/transient flags and
  `enablePersistentSessions`, and passes it into `backend.createProcess`.
- These relevant process-manager, BasePty, local-PTY and remote-PTY sections
  are unchanged between pinned upstream Stable `08d4889f9ec` and Insiders
  `1512d0c4bf1`.
- A terminal created while persistence is disabled can intentionally keep
  `shouldPersist: false` after the setting is enabled for subsequent terminals.
  Therefore false with an allocated ID must not be assumed to become true
  when startup finishes.

This suggests the extra Stable guard could indefinitely suppress otherwise
valid topology writes when an older deliberately non-persistent terminal
remains open. That visible consequence still needs an actual GUI probe.
Do not call it reproduced yet, and do not implement a new guard from another
made-up fixture.

## Next gates

Respect the shared GUI lock; do not run matrix/operator sessions concurrently.
Before accepting the current Stable candidate:

1. In fresh isolated native GUI profiles, exercise an ordinary shell created
   with persistence disabled, enable persistence through the native settings
   GUI, then create/rename persistent native tmux panel terminals. Verify their
   identities, use Reload Window and inspect visible names/count/layout and
   tmux clients. Also exercise normal close/reopen; do not use only that path.
   No Terminal Sessions is needed. Use both enabled environments.
2. Compare current Insiders as the control with current Stable. Preserve
   initial settings, actual process persistence flags, screenshots and logs.
   The test must discriminate legitimate non-persistence from a pending process.
3. If a Stable-only downstream failure is established, follow regression,
   upstream research, separate diagnosis, and second research gates. Do not
   manufacture an upstream/Insiders RED by inserting the offending Stable code
   into the control. If upstream/Insiders passes, document that fact.
4. Resolve the backport composition against the independently tested Insiders
   behavior. Keep experimental histories recoverable. Preserve the original
   restored-attachment regression and add, rather than replace it with, any
   legitimate non-persistent-neighbor coverage.
5. Re-run applicable source/GUI and full Stable gates on the exact resulting
   candidate, then the fresh Windows freestyle and complete personal handoff.

No production file, candidate manifest, package or personal installation was
changed during this audit. Both current full matrices remain useful evidence
for their exact candidates, not proof that this separate composition question
has been resolved.

## Insiders local GUI control — September8, completed08:31UTC

Candidate `f884968bbeeffc1c7bc850ff14c5b2d1a0393ce7` retains the Insiders
attachment-only guard and includes the new successful-attachment metadata fix.
Native operator run: `~/persistence-setting-control-insiders-local-20260908-r1`.
No Terminal Sessions, storage mutation or internal command API was used.
This controlled audit is not the final freestyle acceptance round.

Using the visible Settings UI, selected Workspace scope: the profile contains
a workspace override, so changing the User checkbox alone would not suffice.
Unchecked persistence (GUI screenshot and settings JSON false), closed Settings,
and created a normal default bash terminal. GUI printf recorded shellPID1377740
and TMUX=unset. Reopened Settings, searched the exact setting, selected Workspace
scope and enabled it (GUI checked and JSON true). Kept the old bash open.

Through native profile selection created Matrix native tmux1 and2, explicitly
renamed them `a` and `b`, and inspected each resulting terminal. Before restart
the panel showed exactly bash,a,b; the two named terminals had distinct sessions
with one client each. Normal OS-GUI close completed08:29:58; native reopen
completed08:30:01. Final screenshot
`operator-33ae1001fa694aecb9612adf029edd27-capture.png` shows exactly `a`,`b`,
with the non-persistent bash absent. The original tmux panes `%1611`/`%1612`,
shellPIDs1383176/1384991 and cwd are unchanged; one client each, replaced by
1386586/1386584 on reattachment. Before/after records are in operator/.

Result: PASS for this Insiders local control. It does not establish a Stable
failure or validate Windows behavior. Preserve both missing controls: repeat
on Windows→SSH and compare against the actual Stable candidate with its extra
guard, in both enabled settings. Do not modify the guard based on this pass.
Workspace evidence contains screenshots/receipts; full profile retained on Arch.

## Refined discriminator — source inspection at08:51UTC

The completed local control used full normal close/reopen, not Reload Window.
It is valid evidence for that path but might not discriminate this guard:
`_onBeforeShutdownAsync` can publish/persist the final layout directly on normal
close, bypassing `_saveStateNow`'s guard. Under `onExitAndWindowClose`, a reload
does not perform that buffer-persistence step. Thus an ordinary non-persistent
neighbor could suppress ongoing topology saves yet normal close could still
rescue them. No new GUI failure is claimed by this source inference.

The next controlled sequence must include Reload Window while the old bash
and both new named tmux terminals remain open. Inspect before/after topology
and exact tmux identities, then also normal close/reopen. Repeat the stronger
control on Insiders local as well as Windows, and on the actual Stable
candidate. A normal-close pass alone does not close the composition audit.
