# Vibe coded harness repair cycle — 2026-09-08 00:30 UTC

## Trigger and preserved evidence

The isolated Windows qualification run
`~/harness-isolation-insiders-windows-20260908-r1` passed GUI smoke and
`native-hard-evolving`, then stopped at **00:30:51 UTC** while inspecting
the database after Save Workspace As. The native mixed-layout GUI had two
panel terminals and one editor terminal; the test did not reach its explicit
Reload Window or final close/reopen. This is not a full or focused pass.

Conservatively counting the workspace's missing jq qualification attempt,
the rolling window contains three actual harness/tooling failures:

1. 00:07:34: old Windows tmux client contaminated a later local run's
   port-only session namespace (see `harness-session-isolation-20260908.md`).
2. 00:29:41: new profile-menu helper qualification in this Docker workspace
   lacked jq. Installed jq only in the container; the three helper checks
   then passed here and on ArchSurface.
3. 00:30:51: this saved-workspace database lookup required a descriptor that
   VS Code did not create.

No matrix remained live at the trigger. Repair qualification, not acceptance
testing, follows automatically; retain all three timestamps and older history.
The intentional red regression and injected missing-control tests do not add
failed workflow attempts.

Windows failure artifacts/logs are preserved under workspace
`evidence/harness-workspace-lookup-20260908` and in the original remote run.
The original status remains infrastructure_failure.

## Diagnosis

The database exists at the exact saved-workspace ID
`1fed9dee43c3baa4da7ddc8f6103c8e0/state.vscdb` in the dedicated Windows
profile; it is 106,496 bytes. Its directory contains chatSessions and
chatEditingSessions, but no optional `workspace.json` descriptor.
The current main log records storage creation for that ID at
`2026-09-08 02:30:38.945` (ArchSurface/Windows local time, UTC+2).

The pinned VS Code sources explain this boundary:

- `src/vs/platform/storage/electron-main/storageMain.ts`:
  `prepareWorkspaceStorageFolder` skips metadata creation when the directory
  already exists.
- `src/vs/workbench/contrib/chat/common/model/chatSessionStore.ts` joins
  workspace transitions to migrate chat files into the new storage directory.
  Pre-existing chat directories are consistent with the skipped-metadata path.
- `src/vs/platform/workspaces/node/workspaces.ts` computes saved workspace IDs
  from the MD5 of the formatted configuration URI, lowercasing it on Windows
  and macOS. `src/vs/base/common/uri.ts` specifies URI escaping.

Applying that exact calculation to the GUI-saved remote workspace URI gives
`1fed9dee43c3baa4da7ddc8f6103c8e0`, matching the real database and main log.
The harness's requirement that every database have a descriptor was too
strong. Missing optional metadata does not establish terminal loss. No
production change is being made to VS Code.

## Repair

The lookup still prefers exact descriptor identity and rejects ambiguous
matches. If the descriptor is absent, it can also identify a **saved remote
workspace only** by the exact platform-specific ID. It never guesses local
folder IDs, uses newest-file heuristics, or ignores conflicting descriptors.

Windows snapshot output now has an explicit JSON receipt with workspace URI,
workspace ID, platform, database path, and optional descriptor path. The
transfer copies the descriptor only if present, preserves the receipt as
`matrix-workspace-identity.json`, and never fabricates a VS Code descriptor.
The Linux-side inspection of copied Windows state uses Windows ID semantics;
local Linux inspection retains its own platform.

The actual preserved failed Windows workspace was successfully located and
snapshotted with this helper: receipt reported the exact ID above, platform
`win32`, and `descriptor: null`. Original database access is read-only.
All 53 runtime boundary checks pass in the workspace, including ambiguity,
wrong metadata, Windows/Linux encoding differences, and a descriptorless
SQLite snapshot that preserves source bytes. ArchSurface checks and fresh
Windows GUI qualification are required too.

## Qualification underway

`~/harness-workspace-profile-insiders-windows-20260908-r2` uses a fresh
frozen harness and profile/case roots, and selects:

- native-save-workspace-mixed-close-reopen;
- terminal-sessions-profile-panel-restarts (new explicit native dropdown case).

It runs its own Windows GUI smoke first. The profile-menu case must also
qualify locally. Then resume the full 28-case matrices on both enabled lanes
and release lines, followed by fresh Windows freestyle. Earlier 27-case
passes remain historical evidence, not proof of the expanded coverage.

## Qualification failures retained — shadow menu and rename sequencing

Windows r2 stopped at **00:42:47 UTC**: the profile item was visibly present
in the screenshot but absent from the light-DOM selector. VS Code's context
menu uses an open shadow root (`contextview.ts`). The read-only menu locator
now traverses open roots; actual selection remains native mouse input.
Seven JavaScript fixture checks cover ordinary/shadow/nested menus, absent
menus, visible panel labels and hidden templates.

Windows r3 selected the profile successfully twice, then stopped at
**00:52:35 UTC**, before any restart, on its initial names assertion.
Intermediate screenshot `profile-menu-463.png` shows the older seed terminal
already renamed to the second intended name while the new terminal retained
its default label. Final labels were profile-panel-2, profile-panel-3, and
workspace#3, plus an invisible empty list template in the unfiltered capture.
The harness waited on the session index, which is recorded by the profile
provider **before** returning the profile and completing GUI creation/focus.
Thus its rename could target the preceding active terminal.

Rename setup now waits for the new visible row and clicks that row with OS
input before invoking Rename. Name assertions inspect visible rows, exclude
hidden templates, and still reject visible blank/wrong names. The new GUI
case still requires exactly three original sessions, one client each, and
exact names before and after reload/full close. A dedicated input fixture
checks selection of the newly visible row.

Both unexpected qualification failures count in retained history; remain in
the same repair phase until qualification succeeds. They are not product
passes. R2/r3 artifacts are under `evidence/gui-profile-menu-20260908`.

## Windows run/profile isolation audit

The menu screenshot also demonstrated stale native-profile settings carried
from an earlier case. New master runs now use
`<state_root>/runs/<run-name>/user-data` rather than sharing legacy user data.
The explicit path must stay within the dedicated test root. Shutdown, logs,
state transfer and launch all use that same run-scoped profile.
The old profile/data remains untouched as evidence and as the VM SSH-setting
template; extension binaries and helper mailboxes remain shared test fixtures.

At each new case's staged-settings boundary, only VM Remote-SSH settings and
the explicit navigator compatibility setting carry forward. Terminal defaults,
profiles, zoom, and unrelated preceding-case settings do not. Dark theme and
large editor title scrollbar are explicit defaults. Restarts within the same
case have no new staged-settings file and preserve its exact state/settings.

All **56 runtime**, **6 lifecycle**, **4 native profile-input**, and **7 DOM
observation** checks pass in the workspace; runtime/input/DOM checks also
pass on ArchSurface. Live GUI qualification of these combined changes is
`~/harness-workspace-profile-insiders-windows-20260908-r4`, with the same two
selected cases and a fresh Windows GUI smoke gate. No accepted candidate,
full matrix, or personal installation has been replaced.

## Qualification passed; automatic resumption

Windows r4 passed both selected cases and its smoke gate at **01:05:43 UTC**
(383.4 seconds). The exact native profile-dropdown case retained all three
names and original session/client identities initially, after Reload Window,
and after full GUI close/reopen. Its artifacts are copied under
`evidence/gui-profile-menu-20260908/r4`; final screenshot and exact-name/client
receipts were inspected. The native mixed Save Workspace As case also passed;
its state/evidence is under `evidence/harness-workspace-lookup-20260908/r4`.

Local qualification passed the same two cases and its smoke gate at
**01:11:24 UTC** (208.5 seconds),
`~/harness-workspace-profile-insiders-local-20260908-r1`.
Profile-case evidence is under `evidence/gui-profile-menu-20260908/local-r1`.
All qualification controllers/children have exited. These focused passes
qualify the repair; they are not complete integration acceptance.

The workflow automatically resumed with fresh full Insiders local run
`~/master-complete-insiders-local-20260908-r2`, using the expanded 28-case
suite and frozen tooling from 1f7660f4051. Retain the failure history above.
Next are full Insiders Windows, both full Stable lanes, fresh Windows
freestyle, and exact personal handoff after all gates. Linux → Remote SSH
remains SKIPPED (user-disabled).
