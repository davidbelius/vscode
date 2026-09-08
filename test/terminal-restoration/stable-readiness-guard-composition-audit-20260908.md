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

## Stronger Insiders local control — completed14:14UTC

`~/persistence-reload-control-insiders-local-20260908-r2` passed the exact
Settings→ordinary bash→enable persistence→native tmux a/b→Reload→normal-close
sequence onf884. Native creation logs show persistence flags false,true,true.
Before-reload capture59c4e8735c964dd48bfa9383b16fecc8 shows bash,a,b; capture
0827b1fde5f54a6190e35a098528a50d after Reload and
b655b9c1b4a2487a8e61bdde82fc79d3 after full close/reopen show exactly a,b and
a complete prompt. All three original images were inspected.

The two original tmux panes%1775/%1776, shells1772077/1772397 and cwd persist;
one client each throughout checked boundaries. Final clients1773111/1773109
replace pre-close1772075/1772395. Cleanup completed14:14:34, controller and
child gone. Evidence is copied to the corresponding workspace evidence root.
This passes the stronger local discriminator, not the Stable or Windows gates.
The shared control also qualifies the reopened label-observer repair locally;
Windows qualification is in progress. The earlier r1 ad-hoc label failure
stopped before Reload and remains harness evidence, not a product RED.

## Stronger Insiders Windows control — completed14:19:55UTC

`~/persistence-reload-control-insiders-windows-20260908-r1` passed the same
checked control onf884. Initial native process creation flags are false,true,true
for bash,tmux,tmux. Capturesb6572e51f0d74b0b9ce578193bbc0b7e (bash,a,b),
205103f7872e4e9d854364109bcfd954 (after Reload14:19:40), and
db78fee9f40841d1adba24264054d3ed (after normal close/reopen14:19:55) show the
expected names/count and full prompt. Original screenshots were inspected.
Original shells1777154/1777740 remain the only bash processes in this workspace;
tmux pane/cwd/client checks passed. Controller/child cleanup completed14:23:16.
Evidence is in the corresponding workspace evidence root.

A supplementary remote-log observation allocated a revival object for the old
non-persistent bash, ID1064, but did not start it: no start/attach/process-ready
event follows for that ID, the source explicitly defers process startup, and
the live workspace shell inventory matches the two tmux shells exactly.
No additional active process or visible terminal defect is established by that
allocation log. Do not confuse object creation with OS process creation.

The stronger Insiders control now passes both enabled environments. Run the
actual Stable5c2 controls next; no Stable failure is established yet. The
separate paired-snapshot API adaptation finding is documented in
`stable-paired-snapshot-backport-audit-20260908.md` and also requires resolution.
