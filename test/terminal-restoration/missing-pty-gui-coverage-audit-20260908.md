# Missing-PTY GUI coverage audit — 2026-09-08

Status: OPEN. This is a test-coverage audit, not another confirmed product
defect or a new accepted fix. Historical green screenshots prove visible
restoration, not that the unavailable-PTY branch was exercised.

## Existing gap

`native-tmux-bidirectional-restart.sh`, mode `missing-pty-editor-title`, closes
the GUI normally, tolerates a failed `tmux detach-client`, then reopens it.
Normal local shutdown already removes the client. Buffer revival can create
a replacement before editor attachment, making the detach a no-op and the
test pass without any failed attachment. A renamed editor and one tmux client
are necessary outcome assertions but insufficient causal evidence.

The f884 local comprehensive run started08:42UTC with a frozen copy of this
case. Its eventual result cannot close this audit, even if the runner reports
all cases passed. Do not mutate that snapshot or erase historical receipts.

The current case reported PASS at approximately08:54UTC. Read-only log
inspection afterward found ordinary buffer revival at
`user-data/logs/20260908T105358/ptyhost.log:8`:
`Revived process, old id e24d02f04d13b270d0c709dbae9665bd-1 -> new id 1`.
No `Attach to process failed for terminal` warning appears in its logs. This
confirms that this run does not demonstrate the unavailable-PTY branch; retain
its visible restoration result without accepting it as fallback coverage.

## Source-guided reduction to verify in the real GUI

The initially considered `persistentSessionReviveProcess: never` setting alone
does not establish the precondition. In current f884, topology/title changes
can already save a buffer, and local/remote `getTerminalLayoutInfo` can revive
that saved buffer without consulting the shutdown-only setting.

A stronger native-GUI probe is:

1. In a fresh native operator profile with ordinary bash as default, create an
   explicit Matrix native tmux profile while persistence is enabled. Rename
   it and move it to an editor through the GUI. Capture its exact session,
   client PID, tmux pane/shell PID, serialized launch command and visible name.
2. In native Settings UI, select Workspace scope and disable
   `terminal.integrated.enablePersistentSessions`. Keep the existing editor.
   Verify the visible checkbox and read the effective workspace setting.
3. Close the GUI normally. Verify that the original client has actually gone
   while its tmux shell survives; inspect the persisted editor read-only.
4. Reopen normally and inspect the editor, terminal count, original tmux shell,
   client count, and logs. Require the existing `Attach to process failed for
   terminal` warning tied to this editor's original persistent ID. No warning
   or an editor absent before reopening means this probe did not establish
   the intended path; do not substitute a visible title-only assertion.

Source rationale, not yet a tested result: an already-created process retains
its original `shouldPersist` eligibility for editor serialization, while the
disabled setting prevents backend buffer reconnection during initialization.
Shutdown disposes its client. Editor deserialization independently attempts
the old ID, which should then enter original-command fallback. The setting
change is a deliberate native fixture, not a recommendation for personal use
or a claim that disabled persistence should generally restore terminals.

Perform and inspect this probe on local and Windows→SSH only after the shared
GUI lock is free. If it works, use the demonstrated sequence to strengthen
the existing regression, with ordinary bash as default and explicit evidence
of failed attachment as well as retained name/session identity. Preserve
ordinary buffer-revival coverage separately. If it does not work, preserve
the observation and continue reducing; do not introduce storage mutation or
an internal workbench command to obtain an acceptance pass.

The successful-attachment/Relaunch regression is a different path. Its new
local and Windows focused passes do not resolve this audit.
