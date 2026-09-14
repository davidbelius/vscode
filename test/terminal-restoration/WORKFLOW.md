# VS Code terminal-restoration development workflow

This file records the working rules and conventions for the VS Code terminal-restoration patches and the modified Terminal Sessions extension. Follow these rules in future work unless the user explicitly changes them.

## Scope and locations

- The canonical local VS Code repository is `/workspace/vscode_repo`. All
  diagnosis, regression-test, independent-fix, integration, and backport
  branches for this issue must be created and retained in this repository.
- Worktrees may live under `/home/dev` for performance, but they must be created
  with `git -C /workspace/vscode_repo worktree add ...` so their branches remain
  owned by the canonical workspace repository. Do not create a separate VS Code
  clone for future branches.
- ArchSurface's `~/src/vscode-terminal-editor-fix` is a build/test mirror, not
  the canonical source of branch history. Push branches to it from
  `/workspace/vscode_repo` or one of that repository's linked worktrees.
- Perform VS Code builds and GUI tests on ArchSurface as the `vscode-patch-agent` user.
- The ArchSurface `vscode-patch-agent` account has a hard 10 GB memory limit.
  Never raise a build heap above 8 GB, never overlap memory-heavy builds, and
  check cgroup memory before and during each build. A prior unconstrained build
  exhausted the machine and crashed it.
- The ArchSurface VS Code repository is `~/src/vscode-terminal-editor-fix`.
- Keep issue documentation, regression harnesses, and reusable scripts in `/workspace/vscode-terminal-editor-restoration-issue` as well as copying runnable versions to ArchSurface when needed.
- The modified extension source is `/workspace/terminal-sessions_repo`.
- Treat VS Code behavior and Terminal Sessions behavior as separate layers. Diagnose the VS Code layer without the extension whenever possible.

## Host disk-space floor

Latest user override, September 9, 2026: **if ArchSurface's free disk space
falls below 100 GB (100,000,000,000 bytes), stop workflow jobs and try to free
space autonomously. If cleanup does not restore at least 100 GB, wait and poll
until it does.** This replaces the earlier absolute-floor instruction and its
conservative 100 GiB interpretation; it does not authorize unsafe deletion.

- Measure filesystem space available to the unprivileged account, not space
  including root's reserved blocks. Use `df -B1` on the actual source, build,
  package, cache and evidence destinations. Count a shared filesystem only
  once; the container's `/workspace` and ArchSurface's home directory currently
  use the same host filesystem. This is host filesystem availability, not a
  per-container allocation or the sum of unrelated/unmounted disks.
- Before downloads, archive extraction, dependency installation, worktree or
  package copies, builds and tests, budget their peak additional disk usage,
  including temporary files, retained evidence and rollback copies. Require
  at least the floor plus that budget plus a 10 GiB safety margin. If the peak
  is unknown, establish a conservative budget before starting. Never treat
  a helper's older, smaller minimum-space check as satisfying this rule.
- The assigned runner must check free space at least every 60 seconds while
  a space-growing job runs, and before each phase and after copies/installs.
  Include the disk budget and this monitoring requirement in Terra handoffs;
  report measured available bytes with resource checkpoints.
- Warn at 120 GB. If the next job's complete budget is unsafe, do not dispatch
  it. If measured free space falls below 100 GB during work, safely stop only
  scoped workflow jobs, preserve their evidence, and start an autonomous space
  recovery cycle. The parent owns cleanup; Terra reports the threshold breach
  and its stopped job identities instead of improvising deletions.
- Identify unused workflow build outputs, caches and redundant artifacts with
  read-only checks; reclaim or offload verified candidates without routine
  confirmation. Preserve unique source/history, active dependencies, profiles
  and the only evidence/rollback copy. Validate exact targets and prove archives
  recoverable before deletion. Log the recovery cycle, what was removed and
  measured space recovered. Existing destructive-action safeguards still apply.
- If safe recovery still leaves less than 100 GB available, enter a disk-space
  wait: poll actual free space every 60 seconds, report brief status periodically,
  and resume automatically when at least 100 GB is available and the next job's
  budget fits. Do not ask for routine confirmation, restart jobs while below
  the threshold, or call expected low-space waiting a product/harness pass or
  a permanent blocker. Preserve interrupted attempts and use fresh run evidence.
- Report external consumption or unavailable measurements. Other host
  users/processes can consume space independently, so do not claim that these
  workflow checks reserve capacity or control every host writer.

## Model routing and test-runner ownership

Standing user instruction, September9,2026: use **GPT-5.6 Terra at medium
reasoning** for prescribed test runs from now on. This supersedes the initial
one-run trial limitation. The parent remains **GPT-6 Astra at xhigh**, as
requested by the user; spawning a worker does not change the parent model.

- The parent owns the master/outer loops, regression design, diagnosis,
  upstream research and PR selection, product and harness fixes, freestyle
  exploration, final evidence review and acceptance decisions.
- Delegate prescribed source checks, focused regressions, GUI smokes and
  comprehensive stress runs to a `gpt-5.6-terra` worker with explicit `medium`
  reasoning. Give it a concise handoff with exact candidate, manifest/helper
  pins, commands, environment, fresh evidence paths and expected outcomes.
- The assigned worker owns launch, authoritative task/process monitoring,
  prescribed cleanup and evidence collection. Do not duplicate its controller
  or routine polling. An already-running job may be handed over by its exact
  identity; never restart it merely to change agent ownership.
- Do not end a worker turn with an assigned job still live unless another
  agent has explicitly accepted ownership. Keep observing the same task through
  quiet output or observation timeouts. For archive-based build caches, use the
  prescribed canonical source-file validator, not synthetic Git HEAD metadata;
  do not invent extra identity or resource gates from guessed schemas/paths.
- On an unexpected failure, changed input, unclear result or resource guard,
  the worker preserves evidence and reports promptly to the parent. It must
  not edit source/harness/manifests, weaken assertions, improvise repairs or
  repeat a failed attempt without an explicit new parent instruction.
- Prescribed maintenance handoffs must supply runnable absolute commands or
  pinned data requests, not require the worker to reconstruct nested shell,
  Python or PowerShell source. Use `invoke-windows-helper.py` with the candidate
  manifest, an absolute JSON request and its SHA256 for standalone Windows
  helpers. Do not add `cd $HOME`, heredocs, timing wrappers or unrequested tools.
  Preserve actual stdout/stderr and timestamps alongside summaries; a rewritten
  receipt is not a substitute for the original command output.
- Route new container-originated maintenance handoffs through the pinned
  `archsurface-maintenance.py` entry point; never ask workers to reconstruct
  SSH or choose the execution host. Detached Windows maintenance jobs require
  an actual `watch-windows-task.py` observer bound to the observed task name
  and LastRunTime, with its process identity retained. The observer is read-only;
  runners still own resource intervention and cgroup checks. GUI runs retain
  their existing authoritative matrix controller. Unknown observation state
  is neither job completion nor permission to launch another invocation.
- Include the collection phase in each pinned maintenance handoff, not only
  its primary build/configuration action. Use `inspect-windows-test-package.ps1`
  through the JSON dispatcher for original package receipts and hashes, with
  the executable explicitly taken from the candidate manifest. Compatibility
  product names need not match the executable filename. Supply exact flat Arch
  helper paths; workers must not reconstruct workspace-relative `scripts/`
  paths or invent supplemental nested PowerShell listings/loops. The collector
  is read-only and must be Windows-fixture-qualified before use for acceptance.
- The parent diagnoses and repairs, updates failure accounting, then assigns
  the affected checks again with fresh evidence. Delegation does not relax
  Insiders-first, branch independence, GUI-input, memory/disk, profile-safety,
  sequential-matrix or harness-repair requirements.
- Each report includes exact revisions/hashes, run and process identities,
  timestamps, test counts/named assertions, skips, cleanup, artifact locations
  and scope limitations. Parent independently reviews decisive evidence before
  proceeding; a worker's summary or task exit0 alone is not acceptance.
- Reuse an appropriate Terra worker when useful. If the requested model is
  unavailable, report that fact rather than silently substituting another one.
  Do not claim usage savings without measurement or change global model
  settings merely to implement this project workflow.

## Permanent personal test command

- The command the user runs is always:

  ```bash
  code-stable-terminal-fix
  ```

- Never add generation, diagnosis, implementation, or fix-stage suffixes such as `-atomic`, `-overlap`, `-v2`, or `-latest` to the user-facing command.
- Replace the build behind that command when a new generation passes all gates. The command name, profile location, and normal usage must remain stable.
- The launcher is `~/.local/bin/code-stable-terminal-fix`.
- The installation target is `~/.local/opt/vscode-stable-terminal-fix-1.135.0` while the maintained Stable base remains 1.135.0.
- The persistent test profile is `~/vscode-stable-terminal-fix-test`.
- Preserve that profile across build replacements unless a test explicitly requires a fresh isolated profile.
- Before replacing an installation, move the old installation to a timestamped `.previous-*` backup so rollback remains possible.
- Do not keep or advertise stage-specific launchers. Old experimental launchers are not the canonical test command.

## Test-instance conventions

- The personal test instance must always use a dark theme and set `workbench.editor.titleScrollbarSizing` to `large`.
- Use the dedicated profile and extension directory supplied by `code-stable-terminal-fix`; do not accidentally launch the system/default VS Code profile.
- Install the modified native-first Terminal Sessions extension in this profile.
- Launch the same test command and profile after every accepted Stable build.
- Development and automated test instances must use isolated fresh profiles so they cannot corrupt the user's persistent test profile.

## Patch and branch model

- Develop and validate every VS Code patch on the current Insiders line first. Only after the Insiders independent fix and Insiders integration branch pass their required tests may the patch be backported to Stable.
- Never implement or fix Stable first. Stable branches are backports of already diagnosed, implemented, and validated Insiders fixes, with only the changes needed for release-line compatibility.
- Each logical VS Code fix must have an independent branch whose direct base is the unmodified upstream base for that release line.
- An independent fix branch must not contain another terminal-restoration fix merely because its implementation depends on nearby code. Include only the minimum supporting infrastructure required for that fix to compile and operate.
- Maintain a separate integration branch combining all accepted fixes.
- Maintain the same topology for Insiders and Stable.
- Do not develop a new fix directly on the combined Stable branch.
- Preserve diagnosis branches as evidence, but do not merge diagnosis logging into fix or integration branches.

### Current acceptance checkpoint (2026-09-09)

The twenty-fix inventory below records the September 6 accepted baseline;
it is historical, not the complete current candidate inventory. Consult
`vscode-terminal-editor-restoration-issue/current-candidate-release-checklist-20260908.md`
and `master-workflow-progress.md` for pinned candidate/evidence updates.

- Latest complete 32-case inner matrices: Insiders
  `integration/terminal-restoration-fixes-launch-metadata-current` (`f884968bbeeffc1c7bc850ff14c5b2d1a0393ce7`)
  and Stable `stable/integration-terminal-restoration-verified-backports-current`
  (`50faeb0d141850041688e5fc8f8f97bc05938517`), each with 25 logical fixes.
  Neither is a final freestyle/personal-handoff acceptance.
- New independent candidate: `fix/contributed-terminal-profile-focus-current`
  (`8241f4027d6d00e2f5b7886b8276c24d9fe9160d`), based directly on raw Insiders.
  Its test and diagnosis branches are retained separately. Raw Windows GUI RED
  is established without Terminal Sessions; source and both enabled focused
  GUI fix checks pass.
- Pending 26-fix combination:
  `integration/terminal-restoration-contributed-profile-focus-current`
  (`966d68056426fd743750419c9b876f13e4422486`). Source/package/local focused
  checks pass, including full33-case local (September8 23:21UTC) and Windows
  RemoteSSH (September9 01:13:15UTC) matrices with final cleanup. The separate
  retained hint/cursor observation remains unresolved before release progression.
  No Stable backport of this new fix is accepted or authorized to skip gates.
- Linux → Remote SSH remains SKIPPED (user-disabled). Both currently enabled
  lanes, the fresh Windows freestyle round, and exact personal handoff remain
  mandatory; historical passes do not validate a changed candidate.

September9 06:10UTC update: the cursor/list issue has an independent raw-based
fix, runtime `bea1e03ff38b1e09c1869432e83aac9bdc0a88b2` (documentation head
`92948f96054d1deb6dcbc1cdd679f5971b7f3ce2`). Source and both packaged native GUI
controls pass using system Readline. New canonical branch
`integration/terminal-restoration-tab-list-resize-current`, commit
`e2db3a2bc771fab9264e42e8dac669369c65b6fb`, combines it with966 (27 logical fixes).
Its source validation/builds are in progress, not accepted. Full runs now
require the unchanged native cursor stage plus all33 prior dispatcher cases.
Both enabled Insiders integration lanes must pass before either pending fix
(contributed-profile focus or cursor resize) is backported to Stable.

September9 08:42UTC verified update: runtimee2db passed all34 full checks in
both enabled lanes (local07:02:06; Windows RemoteSSH08:33:33), including own
smoke and final cleanup. The two independent Stable backports may now proceed.
Their source/package/focused/full gates, fresh Windows freestyle and exact
personal handoff remain mandatory; no personal installation is accepted yet.

Historical September 6 Insiders independent branches:

- `fix/terminal-editor-to-panel-independent`
- `fix/terminal-panel-to-editor-independent`
- `fix/terminal-process-state-atomicity-independent`
- `fix/overlapping-terminal-revival-claims`
- `fix/terminal-editor-missing-pty-fallback`
- `fix/terminal-title-hard-restart`
- `fix/terminal-editor-fallback-title`
- `fix/terminal-panel-missing-pty-profile-identity`
- `fix/terminal-remote-revived-id`
- `fix/terminal-editor-static-title-revival`
- `fix/terminal-static-title-process-source`
- `fix/terminal-dnd-panel-handoff`
- `fix/terminal-topology-immediate-persistence`
- `fix/remote-save-workspace-reconnect`
- `fix/save-workspace-terminal-topology`
- `fix/terminal-dnd-editor-open-persistence`
- `fix/workspace-storage-preserve-data-independent`
- `fix/overlapping-terminal-revival-claims-current`
- `fix/terminal-shutdown-layout-race-current`
- `fix/terminal-remote-revived-layout-rewrite`

Historical September 6 accepted Insiders combination branch:

- `integration/terminal-restoration-fixes-remote-layout-rewrite` (`84c146ee9630700601b2601f93623dac092172a5`)

Historical September 6 Stable independent branches:

- `stable/fix-terminal-editor-to-panel-independent`
- `stable/fix-terminal-panel-to-editor-independent`
- `stable/fix-terminal-process-state-atomicity-independent`
- `stable/fix-overlapping-terminal-revival-claims`
- `stable/fix-terminal-editor-missing-pty-fallback`
- `stable/fix-terminal-title-hard-restart`
- `stable/fix-terminal-editor-fallback-title`
- `stable/fix-terminal-panel-missing-pty-profile-identity`
- `stable/fix-terminal-remote-revived-id`
- `stable/fix-terminal-editor-static-title-revival`
- `stable/fix-terminal-static-title-process-source`
- `stable/fix-terminal-dnd-panel-handoff`
- `stable/fix-terminal-topology-immediate-persistence`
- `stable/fix-remote-save-workspace-reconnect`
- `stable/fix-save-workspace-terminal-topology`
- `stable/fix-terminal-dnd-editor-open-persistence`
- `stable/fix-workspace-storage-preserve-data-independent`
- `stable/fix-overlapping-terminal-revival-claims-current`
- `stable/fix-terminal-shutdown-layout-race-current`
- `stable/fix-terminal-remote-revived-layout-rewrite`

Historical September 6 accepted Stable combination branch:

- `stable/integration-terminal-restoration-fixes-remote-layout-rewrite` (`6129346e66b019488298d302166b9c32ed292259`)

Those September 6 Insiders and Stable integration branches contain twenty logical
fixes. That integration completed both three-environment matrices
on 2026-09-06:

1. Editor-to-panel persistence handoff.
2. Panel-to-editor persistence handoff.
3. Atomic persistence of process revival state and terminal topology.
4. Arbitration of overlapping panel/editor revival claims.
5. Relaunch of a terminal editor's original command when its revived pty is missing.
6. Immediate durable persistence of explicit/API terminal-title changes before a hard restart, without allowing another terminal's globally debounced title event to cancel the rename.
7. Preservation of an explicitly renamed terminal editor when missing-pty recovery relaunches its original command.
8. Preservation of a restored panel terminal's resolved launch configuration when its advertised persistent PTY disappears before attachment.
9. Resolution of revived terminal IDs through a remote terminal backend, so
   remotely restored terminals retain the correct process/profile identity.
10. Reapplication and retention of a restored terminal editor's static title
    in its launch configuration, including process revival and fallback paths.
11. Preservation of that static title when later process-title events arrive.
12. Durable native drag-and-drop handoff from a terminal editor into the panel.
13. Immediate persistence of terminal topology changes, removing the debounce
    window in which a hard restart could lose newly created or moved terminals.
14. Retention and retry of the remote resolver while Save Workspace As reloads
    a Remote-SSH workbench.
15. Transfer of terminal topology to the new workspace identity created by
    Save Workspace As.
16. Ordered, durable publication of a terminal editor opened by native drag and
    drop before a restart can snapshot the layout.
17. Preservation of workspace storage data while switching workspace identity,
    including awaiting the storage IPC update before continuing the reload.
18. Disambiguation of revived terminal identities across independent pty hosts,
    preventing an identically numbered remote pty from claiming the wrong tab.
19. Preservation of the final terminal layout while asynchronous shutdown work
    and topology persistence overlap.
20. Rewriting remote terminal layout references after revival assigns the
    authoritative remote terminal IDs.

Accepted Stable evidence is stored on ArchSurface under:

- `~/vscode-matrix-stable-local-remote-layout-rewrite-r1` (local GUI matrix,
  all gates passed).
- `~/vscode-matrix-stable-linux-remote-layout-rewrite-r2` (Linux GUI to
  Remote-SSH matrix, all 17 cases passed).
- `~/vscode-matrix-stable-windows-remote-layout-rewrite-r6` (Windows 11 GUI to
  Remote-SSH matrix, all 17 cases passed, including the exact user workflow).

Fix 8 spans the desktop and remote-server boundary: the desktop consumes the
preserved launch configuration, while the remote `ptyService` emits it. A
Windows-to-Remote-SSH test is not running fix 8 unless the matching patched
server backend is installed on the remote host as well as the patched Windows
workbench. Verify both sides explicitly before classifying a recurrence.

## Required implementation sequence

For each newly observed VS Code failure:

1. Preserve evidence from the failing profile and logs before changing code.
2. Find or create a reliable regression reproducer.
3. Make the reproducer independent of Terminal Sessions whenever technically possible.
4. Verify that the reproducer is red on an unfixed current Insiders build.
5. Research upstream GitHub issues and pull requests after the red regression is
   established. Search narrowly for the demonstrated symptom and invariant,
   record strong matches, and avoid collecting many merely topical reports.
6. If an upstream pull request claims to fix the demonstrated failure, test its
   exact head with our regression before designing our own fix. Record its head
   commit, test result, and whether it fully satisfies the invariant. Do not
   implement a competing fix until this check is complete.
7. Create a dedicated diagnosis branch from the current Insiders integration point and determine the actual cause. Diagnosis is not the fix.
8. Repeat the upstream issue/PR research using the diagnosed mechanism and code
   paths. Update the documentation, and test any newly discovered candidate PR
   before implementing our own fix.
9. Create or update an independent Insiders fix branch based directly on the unmodified Insiders base.
10. Combine it on the Insiders integration branch.
11. Compile, run layer checks, run focused regressions, and run the comprehensive Insiders stress suite.
12. Backport the independent fix to an independent Stable branch based directly on the unmodified Stable base.
13. Combine it on the Stable integration branch.
14. Reinstall dependencies appropriate to the Stable branch when switching release lines, then compile and run layer checks.
15. Run focused regressions and the comprehensive Stable stress suite.
16. After the inner gates pass, package the tested Stable candidate for the outer freestyle gate below. Only after that gate passes may it replace the installation behind `code-stable-terminal-fix`; preserve the profile, enforce the dark theme and large editor-title scrollbar, and launch it for user testing.

Never fix Stable first. Diagnose and fix on current Insiders, then backport.

## Master workflow outer loop: freestyle acceptance

The regression-first implementation sequence and its complete test matrices
form the **inner master workflow**. Passing them is necessary but does not
finish the overall workflow.

1. Complete the inner workflow: the current integration must pass all focused
   regressions and comprehensive stress tests in all currently enabled settings
   in the mandatory matrix below (local and Windows 11 → Remote SSH while the
   temporary Linux → Remote SSH suspension is active). Preserve the Insiders-first and Stable
   backport gates for VS Code changes; extension changes follow their own
   regression-first workflow without a release-line backport phase.
2. Then run a fresh **freestyle GUI test on Windows 11 → Remote SSH on
   ArchSurface**, using the tested integration client, matching server, and
   modified Terminal Sessions extension in an isolated test profile. Verify
   the exact build and extension identities before starting.
3. Explore interactively rather than replaying only existing regressions or
   writing the next regression in advance. Each round must deliberately try
   varied actions, combinations, ordering, and timing that may fall outside
   existing coverage. Include both Reload Window and full GUI close/reopen.
   Use real Windows mouse and keyboard input, and carefully inspect the GUI
   after every action. Check names, counts, layout, placement, process/session
   identity, and unexpected extra tmux clients as well as missing terminals.
   DevTools remains read-only for inspection and locating controls.
4. If a new issue appears, preserve screenshots, the action sequence, logs,
   profile state, tmux state, and build identities. Distinguish product defects
   from input/harness failures. Do not declare a pass while an observed anomaly
   remains unexplained. Report the finding, then return to the inner workflow:
   isolated red regression branch, upstream issue/PR research, separate
   diagnosis branch, second research/PR gate, independent fix branch,
   integration, and all applicable release-line and enabled-setting test gates.
   Keep VS Code regressions independent of Terminal Sessions where possible.
5. After that updated integration passes the full inner workflow, run another
   fresh Windows → Remote SSH freestyle round. Repeat this loop for every new
   issue; a previous round's pass cannot validate a changed integration.
6. Stop successfully only when the full inner workflow has passed and a
   completed freestyle round on that same candidate finds no new issues or
   unresolved anomalies. Record what was explored and the evidence paths;
   this means no issue was observed in that round, not proof of no remaining
   bugs. Interrupted or infrastructure-blocked rounds are not passes.

When executing the master workflow, finding a new issue stops release/handoff,
not autonomous progress through the next inner iteration. Continue without
routine confirmation. A harness-reliability trigger enters the automatic
repair loop below; pause for the user only when input/new authority is genuinely
required. Preserve the
existing resource limits and user-profile safeguards.
The currently observed hidden-extra-tmux-client issue must complete its inner
workflow before the next freestyle acceptance round can qualify as a pass.

## Connectivity wait loop around the master workflow

User override, September 9, 2026: when the authorized Windows test host is
temporarily unreachable, keep a resumed master goal in an explicit monitoring
phase: retry every 30 minutes until it returns, then resume the pending gates.
The objective and completion conditions are unchanged.

- Preserve the current checkpoint and any live job identity. Do not restart a
  job merely because its observer lost connectivity.
- Record the latest actual probe and next due UTC time. Use the available
  wait mechanism between deadlines, in interruptible intervals no longer than
  60 seconds; do not busy-loop model turns or probe more frequently.
- The existing ArchSurface connectivity timer may supply the scheduled probe.
  Inspect its real service result/journal at the deadline; if unavailable,
  perform one bounded SSH probe against the authorized host. Avoid duplicate
  probing by coordinating with that timer.
- An unchanged offline result during this explicitly requested monitoring
  phase is expected waiting, not a new product/harness failure or by itself a
  reason to mark the goal blocked. Report the result briefly and wait again.
  A genuinely different blocker (new credentials, authority, missing host
  choice, or unavailable execution environment) still follows the blocker rules.
- On recovery verify host identity, Windows disk/resources, scoped task/process
  state and package/client/server identities before resuming H-031/I-017
  qualification and all remaining product gates. Do not waive a gate.
- This requires a running/resumed agent session. The goal is not itself a
  durable wall-clock scheduler; the systemd timer records probes but cannot
  wake the chat. A stopped/blocked goal must be resumed through the product.
- Log entry/recovery as a compact STAGE record; keep repeated probe outcomes
  in the monitor evidence, not as new repair or improvement sessions.

## Outermost master workflow loop: harness improvement

Latest user override, 2026-09-07: wrap the entire existing master workflow,
including its freestyle acceptance loop, in an **automatic harness-improvement
loop**. The frequency trigger remains the third harness failure within any
rolling 30-minute period, but it now pauses test execution for repair instead of
requiring user permission to continue. This replaces both the earlier
pre-refactor frequency comparison and the subsequent stop-and-await-user rule.

Additional user rule, 2026-09-08: if the **same harness failure mechanism
recurs after we claimed to repair it, immediately reopen that repair cycle**,
regardless of the failure count or elapsed time. The three-in-30-minute
frequency trigger remains in effect for other failures.

Additional user rule, 2026-09-09: distinguish incident-driven **REPAIR** from
comprehensive preventive **IMPROVE**. The existing REPAIR trigger above stays
unchanged. Queue an IMPROVE session when either two repair cycles involve the
same subsystem (even with different mechanisms), or three repair cycles have
occurred since the last qualified comprehensive improvement. Start at the next
safe checkpoint; do not wait for another failure burst.

1. Run the current master workflow, with all existing regression, research,
   diagnosis, fix, integration, release-line and enabled-environment gates,
   followed by its Windows GUI freestyle loop. Continue while there are at
   most two harness failures in the rolling 30-minute period and no recurrence
   of a mechanism previously claimed repaired, correcting isolated harness
   problems and rerunning affected checks as needed.
2. When the trigger fires, preserve the failed attempts and evidence, safely
   wind down only scoped test jobs, and give a brief status update. Diagnose
   the recent harness failures and improve harness robustness. Add focused
   regression/failure-injection coverage and verify the repair, including
   affected environment smoke checks. Do not weaken product assertions,
   conceal failures, or replace required GUI interactions with shortcuts.
3. After the harness repair qualifies, run any due comprehensive IMPROVE session
   below, then automatically return to step 1 without routine confirmation.
   Rerun the interrupted/invalidated checks
   under the repaired harness and continue through all remaining gates.
   Repeat whenever new failures trigger another repair cycle. Stop
   successfully only when the existing master workflow, including a fresh
   freestyle round on the same accepted candidate, passes without unresolved
   anomalies. If a repair genuinely needs user input or new authority, report
   that blocker instead of assuming permission.

### Comprehensive preventive IMPROVE sessions

- REPAIR diagnoses a concrete incident and verifies recovery, including the
  root-cause hardening needed to avoid a superficial workaround. IMPROVE audits
  an entire failure class and related paths beyond that incident: shared
  interfaces, prerequisites, input validation, lifecycle/cleanup, observability
  and failure propagation as relevant. A small correction is not comprehensive
  merely because its log row says IMPROVE.
- Tag each repair cycle with its affected subsystem(s). Count each new/reopened
  cycle once globally and once for each affected subsystem; retries and minor
  corrections inside it do not add cycles. Trigger on **two cycles in the same
  subsystem**, regardless of mechanism, or **three cycles overall since the
  last qualified comprehensive improvement**, whichever happens first.
- At a safe checkpoint preserve or cleanly wind down scoped runs, record the
  triggering cycle IDs and audit scope, and perform the broader improvement.
  An immediate REPAIR trigger takes precedence; the IMPROVE remains due.
  Repairs and improvements may share relevant evidence, but keep their scope
  and accounting distinct. Do not duplicate jobs just to label them twice.
- Inspect adjacent callers and similar failure paths, replace fragile repeated
  patterns with checked shared interfaces where warranted, add failure-injection
  coverage, and qualify affected real environments, including GUI smokes and
  cleanup where applicable. Preserve product assertions and existing acceptance
  gates. The parent owns design/changes; Terra runs prescribed qualification.
- Resume automatically after qualification. Reset the overall improvement
  counter only after a comprehensive session qualifies; reset subsystem
  counters only for subsystems actually covered. Starting a session, applying
  a patch or renaming a log row does not reset counters. Retain the full history
  and the separate rolling 30-minute REPAIR failure accounting.
- Measure effectiveness using actual harness failures per completed comparable
  test run/attempt, with sample sizes and before/after windows. Separate lanes
  and run kinds; track maintenance/setup failures separately so unit-test volume
  cannot dilute the rate. Retain failed retries; exclude deliberate injected
  failures and known product REDs from the harness-failure numerator. Do not
  claim improvement merely from elapsed time or number of sessions completed.
- Reserve new IMPROVE rows for these broader sessions. Put minor corrections
  in the related repair record (or an explicitly minor record if unrelated).
  Preserve historical IDs/failures: legacy IMPROVE rows that recorded isolated
  corrections are not retroactive comprehensive qualifications or counter resets.

Adoption checkpoint: no legacy IMPROVE label alone establishes qualification
under this definition. Recent cycles H-029/H-030/H-031 already meet the three-
cycle trigger; a comprehensive session is due at the next safe checkpoint.
H-031 and its required Windows qualification remain open, not implicitly passed.

### Harness failure accounting

- Record each actual harness failure's timestamp, run/case, environment,
  category and evidence path. Count failures across all enabled settings
  together, including preflight, transport, GUI-input, shutdown and cleanup
  failures. Count a failed attempt once, not once per duplicate log message.
- Failed retries count as new failures; a later pass does not erase them.
  Do not reset the rolling window after a harness edit, a new run, an
  environment switch or an agent continuation. Use elapsed wall-clock time,
  not a fixed half-hour bucket or time spent actively testing.
- Distinguish harness failures from product failures, unresolved causes and
  deliberate failure-injection tests. Do not count expected injected failures
  or established product defects as harness failures. Investigate unknown
  causes without treating them as passes; if classified as harness failures,
  evaluate the threshold using their original failure timestamps.
- Reassess after every harness failure and every completed or aborted matrix.
  First check whether the failure repeats a mechanism previously claimed
  repaired. If so, immediately preserve the new evidence, safely wind down
  scoped test jobs, report the recurrence and reopen that repair cycle; do not
  wait for two additional failures or for a rolling-window threshold. Diagnose
  why the previous repair/qualification missed it, extend regression coverage,
  requalify the affected environments and resume automatically. A superficially
  similar symptom alone does not establish the same mechanism; investigate
  that uncertainty without treating the failed attempt as a pass.
  If three failures fall within a 30-minute interval, preserve evidence,
  safely wind down only scoped test jobs, and immediately report the failure
  timestamps, categories and relevant logs, then enter step 2 above. Do not
  simply retry the failing matrix or wait for failures to age out.
- Preserve the rolling history across repair cycles. After qualification,
  the already-handled trigger does not immediately re-trigger solely because
  its old timestamps remain in the window; each new failed attempt is
  evaluated against the retained history. Unexpected qualification failures
  count too; remain in the repair phase until the harness qualifies.
- Record each repair cycle's triggering attempts, diagnosis, changes,
  qualification evidence and resumed checkpoint. Repairing the harness does
  not accept a product candidate or reset any product-validation gate.
  Autonomous repair/resume remains subject to resource limits, profile
  safeguards and authority constraints. A harness failure never counts as a
  product pass.

## Mandatory test environment matrix

Temporary user override, 2026-09-06: **Linux → Remote SSH testing is disabled
until the user re-enables it**, to speed up the master workflow. Do not schedule
that lane for focused regressions, integration tests, or comprehensive stress
tests on either release line. Preserve its harness and existing evidence; mark
it `SKIPPED (user-disabled)`, never PASS. Its absence does not block backport,
outer freestyle acceptance, or handoff during this suspension. This override
also applies to Terminal Sessions testing.

Every focused regression, integration test, and comprehensive stress suite must
be exercised in both currently enabled settings before its gate is considered
passed. The supported settings are:

1. A local VS Code client and local terminal backend.
2. A Linux VS Code client connected through Remote SSH to ArchSurface —
   **temporarily disabled**.
3. A Windows 11 VS Code client connected through Remote SSH to ArchSurface.

Run the matrix for the Insiders candidate before any Stable backport, and run
the complete matrix again for the Stable candidate after backporting. The
remote settings must use the matching patched server payload on ArchSurface;
a patched desktop client paired with an unpatched or mismatched server is not a
valid test. Record separate results and artifacts for each setting. A pass in
one setting never substitutes for another, and a harness failure must be fixed
and rerun rather than counted as a product pass. Do not package or hand off a
candidate until all enabled settings pass their focused regressions and
comprehensive stress tests.

## Exact GUI workflow requirement

- End-to-end and stress tests must drive the visible VS Code GUI directly. A
  source-level unit test, SQLite mutation, internal service call, or DevTools
  state injection may support diagnosis, but must not substitute for the GUI
  reproduction and acceptance test.
- Match the user's exact workflow on their machine: use the same permanent
  launcher, persistent profile, client/server combination, workspace form and
  path, extension installation, terminal creation command, rename method,
  panel/editor placement operation, and reload/restart/close action.
- Execute commands through the Command Palette or the same visible menu/button
  the user uses. Verify that the intended GUI command was actually selected and
  completed; do not infer success merely from a sent key sequence.
- For a reported failure, first reproduce the complete action sequence in the
  corresponding real GUI environment before reducing it to a minimal automated
  regression. Preserve screenshots and GUI/client/server logs from that run.
- DevTools may inspect visible workbench state and automate keyboard/mouse input,
  but assertions must describe what the user can observe: terminal count,
  titles, placement, layout, restored process identity, dialogs, and connection
  state.
- On Windows, every acceptance-test action must enter through the visible GUI
  using mouse or keyboard input. DevTools may locate controls, bring the window
  forward, take screenshots, and read state, but must not activate controls with
  DOM `click()`, invoke VS Code's command service, mutate storage, or call an
  internal workbench API. Native Windows dialogs must likewise be completed
  with Windows mouse/keyboard input in the interactive desktop session.

## Terminal Sessions issue workflow

Apply the same regression-first discipline to bugs in the modified Terminal
Sessions extension. The canonical extension repository is
`/workspace/terminal-sessions_repo`.

For each newly observed Terminal Sessions failure:

1. Preserve the failing profile, extension logs, VS Code logs, tmux state, and
   Terminal Sessions index before changing code.
2. Classify the failure boundary. Determine whether the behavior is caused by
   VS Code, Terminal Sessions, tmux, or their integration. If a VS Code defect
   is plausible, try to reproduce it without Terminal Sessions before changing
   the extension.
3. Create a minimal regression test and prove that it is red on the accepted,
   unfixed Terminal Sessions base.
4. Create a dedicated regression-test branch for the issue.
5. Create a separate diagnosis branch, determine and document the actual cause,
   and keep diagnosis-only instrumentation out of the eventual fix.
6. Apply the same two upstream-research gates as the VS Code workflow: once
   after establishing the red regression and again after diagnosis. Search the
   extension's upstream repository plus relevant VS Code issues/PRs. Test any
   PR that claims to solve the demonstrated failure before writing our fix.
7. Create an independent fix branch based directly on the accepted, unmodified
   extension base. Do not include unrelated Terminal Sessions fixes.
8. Add the regression to the fix branch, implement the minimum fix, and prove
   that the focused regression is green.
9. Compile and run the extension's unit and integration tests, then package a
   versioned VSIX.
10. Stress-test the packaged VSIX with isolated profiles, including hard and
   graceful restarts, repeated reloads, mixed panel/editor terminals, terminal
   renames, concurrent terminal creation, and changing layouts, in every
   setting in the mandatory test environment matrix.
11. Combine accepted independent extension fixes only on a separate integration
    branch. Re-run the complete extension stress suite on that exact combined
    commit before handing it to the user.

Terminal Sessions has no Insiders-versus-Stable source-line or backport phase.
That is the only part of the VS Code workflow that does not apply. When testing
the extension against VS Code, still state which VS Code build and patch set was
used, and test against the relevant packaged client rather than assuming a unit
test covers integration behavior.

Use a branch topology analogous to the VS Code topology:

- `test/<issue>` contains the minimal red regression and any test-only harness.
- `diagnose/<issue>` preserves root-cause evidence and diagnosis-only changes.
- `fix/<issue>` contains the regression and one independent production fix.
- `integration/<accepted-fixes>` combines independently accepted extension
  fixes for packaging and end-to-end testing.

Do not describe a Terminal Sessions issue as fixed merely because tmux sessions
survive. Verify the visible VS Code terminal count, placement, names, layout,
and one-to-one correspondence between terminals and tmux sessions.

## Regression-test separation

- All tests described as “VS Code regression tests” must be independent of Terminal Sessions.
- Native VS Code regression tests may use stock `tmux` solely to keep a shell process alive across a VS Code restart. That does not make them Terminal Sessions tests.
- A VS Code regression must not install, activate, invoke, or inspect the Terminal Sessions extension.
- If an extension-independent reproduction is difficult, keep trying to reduce it. A small purpose-built extension or script is preferable to depending on the full Terminal Sessions extension.
- Only use Terminal Sessions in explicitly named integration/stress cases.
- Current Terminal Sessions integration gates include hard and graceful evolving-topology restarts.
- Keep extension-dependent and extension-independent artifacts in distinct test profiles and directories.

## Core regression invariants

Tests must validate behavior, not merely whether VS Code stayed open. Relevant invariants include:

- A persistent process is claimed by at most one live terminal instance.
- A terminal identity does not appear simultaneously in the panel and editor areas.
- Different persistent IDs must not conceal the same PID or tmux-session identity in both locations.
- Editor and panel locations remain correct after hard and graceful restarts.
- Drag-and-drop location changes have the same persistence guarantees as command-driven moves.
- Moving a restored editor terminal into the panel remains an intentional durable move; startup cleanup listeners must not undo it later.
- Terminal names, terminal counts, editor placement, panel placement, and the correspondence to persistent processes survive restart.
- Tests should inspect live workbench state as well as persisted SQLite/buffer state. Deliberately seeded stale storage is input evidence and must not be mistaken for a live duplicate without checking the UI/process instances.
- Assert terminal-instance/PID/tmux identity uniqueness where the data is available.

## Stress-test expectations

- Apply the outermost harness-improvement loop throughout the matrix, not only
  at final acceptance: on the third harness failure within a rolling 30-minute
  period, pause scoped test work, report, repair and qualify the harness, then
  resume automatically. A recurrence of the same mechanism after a claimed
  repair reopens that repair cycle immediately, regardless of count or age;
  otherwise continue normally with at most two failures in the window.
- Use `vscode-terminal-editor-restoration-issue/scripts/run-restoration-matrix.py`
  and an explicit candidate JSON manifest for new local and Windows Remote-SSH
  acceptance runs. The two release lines share that runner and its adapters.
  Do not add another generation-specific wrapper with copied environment
  settings. See `vscode-terminal-editor-restoration-issue/HARNESS.md`.
- Require preflight and the GUI smoke gate before the full suite. Every run
  uses a frozen harness/VSIX snapshot with checksums and run-specific Windows
  task paths; never update files underneath an active run. Preserve failed
  evidence and start a fresh run after a harness correction.
- Record controller/child identities, stage, timestamps and final outcome.
  Distinguish infrastructure failure from an unresolved scenario failure;
  neither counts as a product pass. Do not retry whole scenarios or add
  readiness waits inside intentional race stimuli to obtain a pass.
- Run comprehensive matrices sequentially, including Windows versus Linux.
  Their DevTools listeners/SSH forwards share ArchSurface loopback ports;
  separate GUI desktops do not make concurrent matrices safe. The dispatcher
  must hold its shared matrix lock before setup, launch, or port cleanup.
- Run focused minimal regressions before the comprehensive suite.
- Run both the focused regressions and comprehensive suite in every setting in
  the mandatory test environment matrix.
- The comprehensive suite should cover at least:
  - seeded overlapping revival claims;
  - moving a restored editor terminal after restart;
  - drag-and-drop location races;
  - hard-restart evolving layouts;
  - graceful-restart evolving layouts;
  - mixed panel/editor ID collisions over repeated iterations;
  - modified Terminal Sessions under hard restarts;
  - modified Terminal Sessions under graceful restarts.
  - explicit terminal-title durability while native VS Code reattaches the tmux process.
- Stress tests must perform multiple edits, moves, terminal creations, and restarts, rather than replaying one static startup.
- Match terminal counts exactly in both visible and stored topology checks.
  Bash glob `[0-9]*` is not a numeric regex and can silently accept extra IDs
  such as `1,2`; use the shared anchored numeric matcher and run its unit
  checks when changing topology assertions. Supplemental snapshot audits do
  not substitute for rerunning acceptance with corrected assertions.
- If a genuine new product issue appears during stress testing, stop the release/backport/package workflow, preserve artifacts, and report it before continuing.
- First distinguish product failures from harness failures. Command-palette misses, stale DevTools ports, focus mistakes, and test expectation errors are harness failures and should be fixed in the harness rather than in VS Code.
- Command execution should verify that the command palette opened and select the exact command result. Do not assume a sent key sequence executed.
- Hard-restart cleanup must terminate helpers that retain the test's dedicated DevTools port. Stable may spawn `dconf watch` with an inherited listening socket.
- Windows hard-restart tests must cause an actual crash, not a DevTools
  `Browser.close` followed by a nominal force-stop. Normal close/reopen uses
  native GUI input and exact-process exit observation. Scope process cleanup
  to the dedicated executable/profile, never all `Code.exe` or `ssh.exe`
  processes by image name, and do not silently convert stop failures to success.
- Give network probes bounded timeouts so a stale listener cannot hang a suite indefinitely.
- Windows-matrix DevTools forwards must use explicit SSH control sockets, and
  every phase must invoke the registered Windows stop hook and close those
  sockets. The Windows VM refuses multiplexed session channels, so use bounded
  short-lived connections for launch/state-transfer/stop commands; never
  accumulate one unmanaged `ssh -fNT -L` process per restart.

## Build and validation gates

- Use the Node toolchain configured on ArchSurface for the repository.
- Before scheduling a package build, use the shared runner's read-only
  `--plan` mode with the intended explicit heap. Allow its additional512MiB
  planning margin; the real preflight and1GiB native reserve remain unchanged.
  Do not retry a rejected unchanged budget from one borderline memory sample.
  A smaller explicit heap must qualify through an actual successful build.
- After switching between Insiders and Stable, run the dependency installation appropriate to the checked-out lockfiles before compiling.
- At minimum, a candidate integration branch must pass:
  - VS Code compilation;
  - `valid-layers-check`;
  - every focused regression associated with the included fixes;
  - the comprehensive stress suite on that release line.
- The focused-regression and stress-suite gates above require independent
  passes in every currently enabled mandatory test environment.
- Passing that matrix feeds the outer Windows → Remote SSH freestyle loop;
  it is not by itself the final acceptance or user-handoff gate.
- Package only the tested Stable integration commit. Record the packaged commit hash in the handoff.
- Do not infer that a source-build pass guarantees the packaged application. Verify the packaged binary version/commit and launch the packaged test instance.

## Evidence and documentation

- Maintain the compact, timestamped session ledger at
  `/workspace/vscode-terminal-editor-restoration-issue/master-workflow-log.md`.
  Add at least one row for every comprehensive IMPROVE session, formal REPAIR
  or reopened repair cycle, and every Terra assignment, even when
  reusing a worker. Also log major regression, diagnosis/research, fix,
  build/matrix, freestyle and recovery stages. Add the row on start and update
  its verified end/outcome; do not wait for a user status request.
  Keep minor corrections in their related repair detail, rather than creating
  a misleading comprehensive IMPROVE row.
- Use UTC, a stable session ID, scope, status and one short outcome sentence
  with a link to detailed evidence. Keep raw logs, failure timestamps and
  stack traces out of this compact ledger. Distinguish formal repair
  activations, retries within a cycle, isolated improvements, harness failures
  and expected product REDs. Preserve history and explicitly label approximate
  or unknown backfilled times. Parent reviews worker rows and synchronizes the
  workspace ledger to canonical tooling documentation and ArchSurface.
- Keep the ledger as one fully chronological table across all session types,
  not separate tables by category. Use columns Type, Start, Stop, Duration
  (mins), Outcome / evidence, ID; insert backfilled entries in chronological position while
  preserving their IDs. Order by first recorded time/checkpoint, keeping the
  verified completion time in the same session's outcome.
- Do not use `STAGE` as a catch-all for issue work. Use exactly one parent row
  for every material issue phase: `REGRESSION` (minimal reproduction and red
  result), `RESEARCH` (each upstream-search / claimed-PR gate separately),
  `DIAGNOSIS` (root-cause result), `FIX` (independent implementation branch),
  and `INTEGRATION` (combination/backport decision). Give every row the branch
  and commit where known plus a link to its issue document/evidence. A
  `TERRA` row records a delegated prescribed run, not any of those parent
  phases; its outcome must name the phase/case it qualified. Use `BUILD`,
  `MATRIX`, `FREESTYLE`, `PROVISION`, `RECOVERY`, or `CHECKPOINT` for their
  literal work, never a vague phase label. `REPAIR`, `IMPROVE`, `RETRO`, and
  `POLICY` retain their existing special meanings.
- Add the phase row when its work begins and update its stop/outcome as soon
  as it is known. Do not combine diagnosis, research, and a fix in one row,
  even if their minute-level timestamps coincide. When historical evidence
  lacks a separate time, backfill separate rows with `~` / `best-effort` and
  state the shared source of timing; never invent precision.
- Put the type (`REGRESSION`, `RESEARCH`, `DIAGNOSIS`, `FIX`, `INTEGRATION`,
  `BUILD`, `MATRIX`, `FREESTYLE`, `PROVISION`, `REPAIR`, `IMPROVE`, `TERRA`,
  etc.) first and ID last. Display
  Start and Stop as `MM-DD HH:MM`, without seconds; state UTC/year once.
  Give duration in minutes only when supported by both times; mark estimates,
  unknowns and checkpoint bounds explicitly. Preserve full precision in evidence.
- Use an embedded HTML table in the Markdown file to color the entire row by
  type: REPAIR red, IMPROVE amber, RETRO pink, TERRA/TEST blue, REGRESSION
  rose, RESEARCH/DIAGNOSIS purple, FIX/INTEGRATION green, BUILD/MATRIX cyan,
  FREESTYLE gold, PROVISION/RECOVERY teal, CHECKPOINT gray, POLICY purple.
  Keep readable contrasting text and labels as well as color. Retain
  usable table structure if a viewer strips inline styles. Do not put empty
  rows between entries; retain blank lines around sections and the table.
- Before describing terminal canvas output as absent, reopen the exact retained
  PNG at original resolution and record its hash and original-pixel region.
  When using the JavaScript tool wrapper, forward the original-resolution hint
  to the image output as well: `image(result.image_url, 'original')` after
  `view_image({path, detail: 'original'})`. Passing only the URL lets the image
  output downscale the frame even though the file was loaded at original size.
  Resolve a preliminary visual discrepancy against that original image before
  declaring a product or harness failure; retain any corrected interpretation.
  Use `scripts/screenshot_region.py` to check that region for foreground pixels;
  never infer absent canvas text from `document.body.innerText`. Foreground
  pixels are not OCR, proof of correct content, or a product pass. Preserve
  misinterpretations with explicit corrections and original failure times.
- Keep regression scripts and issue-specific documentation in `/workspace/vscode-terminal-editor-restoration-issue`.
- When changing a reusable script on ArchSurface, also update its workspace copy. The workspace copy is authoritative for future work.
- Record artifact paths for every enabled environment in the final successful
  Insiders and Stable comprehensive runs, and explicitly record the disabled
  Linux → Remote SSH lane as skipped while the temporary override is active.
- Keep failure artifacts until the cause is understood; do not overwrite the only reproducing profile.
- Clearly label whether evidence came from native VS Code tests or Terminal Sessions integration tests.
- For every regression, preserve the search date, search terms or scope, and
  the upstream issue/PR conclusions after both the regression-stage and
  diagnosis-stage searches. State explicitly when no credible candidate PR was
  found.
- If a candidate PR claims to solve the failure, document its exact head commit,
  base, regression result, and any matrix limitations before proceeding.
- When comparing GitHub issues, use the concise format:

  ```text
  problem: [one sentence]
  similarity: [one sentence]
  difference: [one sentence]
  verdict: same bug/not same bug (optional clarification)
  ```

## Safety and user handoff

- Do not mutate the user's persistent personal test profile during automated stress tests.
- Kill only the scoped test/build processes and dedicated test-port holders. Preserve unrelated user processes and data.
- Keep installation replacement recoverable through a timestamped backup.
- At handoff, state:
  - the permanent command (`code-stable-terminal-fix`);
  - the Stable commit packaged;
  - whether the modified extension is installed;
  - whether the theme is dark and the editor-title scrollbar is large;
  - the successful stress-artifact locations;
  - the rollback backup location.
