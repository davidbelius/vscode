# Untouched terminal restoration

## Observed behavior

On Linux Remote SSH, open two independent Bash panel tabs with persistent sessions enabled. Leave both prompts untouched. Choose File > Close Window, wait two seconds after the window disappears, and reopen the same folder. A single fresh Bash appears. Both original PTYs are missing. With one unsubmitted x in each prompt, both tabs return. The stock build then shows blank labels, covered by remote-empty-title-on-reconnect.

Stock fe7fbeb4 and combined 604d1ecf both saved zero process records for untouched shells. The combined layout still listed both IDs. See summary.json and the per-run PTY extracts. The paired runs used separate private profiles, displays, and server directories. One setup timeout and one unsuccessful window close preceded the completed stock pair.

## Product decision

The proposed behavior is to restore explicitly created, persistent panel tabs even before the first keystroke. Stock deliberately filters by interaction in src/vs/platform/terminal/node/ptyService.ts at serializeTerminalState and detach. Confirm the desired policy for automatically created default shells before implementing a fix. A reopened tab can have a new process ID.

## Regression plan for the next session

1. Start the unit-test branch at clean fe7fbeb4. Inspect the PtyService suite in src/vs/platform/terminal/test/node/ptyService.test.ts and the remote backend persistence path. Keep diagnosis files on this branch.
2. Exercise the real serialization filter with two requested, persistent panel PTYs that have emitted prompts and received no input. Assert both IDs occur exactly once in saved state. Include a typed positive control and an unrelated PTY outside the requested set. Check that transient shells remain excluded by the layer that selects persistent IDs. Keep the real eligibility logic in the test path.
3. Add an opt-in Linux Remote SSH case beside workflow/remote_ssh_session_restore.py in the harness repository. Use a fresh private display and folder per run. Verify effective persistence settings, two ready shell prompts, and two distinct panel terminal IDs. Never enter shell text, rename tabs, change icons or use marker commands in the untouched case.
4. Close normally and reopen after two seconds. Capture saved layout and buffer IDs read-only before relaunch where available. Wait for remote workbench restoration to settle. Assert two independent panel tabs and a one-to-one mapping from both original PTYs to the restored tabs, allowing remapped IDs. Use PTY revival records or equivalent process identity evidence. Missing instrumentation makes identity inconclusive. Record labels separately. A fresh fallback Bash cannot satisfy the assertion.
5. Run the input control first with a single x per shell and no Enter. Run the untouched regression on pristine Insiders. Verify the expected failure is missing saved sessions. Preserve receipts and clean up private displays, processes and fixtures. Commit the failing test alone. After a fix is approved, repeat both cases and the existing marker replay test on the isolated fix. Keep the dashboard pending until a formal verdict exists.
