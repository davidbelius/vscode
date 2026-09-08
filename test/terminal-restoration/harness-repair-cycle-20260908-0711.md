# Harness repair cycle — source diagnosis output contract

Triggered during the 07:11 UTC diagnosis attempt; final controller result
07:12:05 UTC. Retained failures within thirty minutes:

1. 06:46:27: source r1 test fixture omitted required process-option fields;
   corrected in e674. Compilation failed, no product assertion executed.
2. 07:03:46: source r3 manifest used an abbreviated commit; existing preflight
   correctly rejected it. Corrected to the full 40-character source identity.
3. Approximately 07:11: diagnosis r1 added console.log to an Electron test;
   the runner's afterEach rejects unexpected console output and aborted before
   the remote consumer probe. Logs under
   `~/source-restored-terminal-relaunch-diagnose-20260908-r1`, final07:12:05.

The diagnostic runner's controller1334522 and child1335221 are gone. No GUI
test was running, no unrelated process was stopped. The two product assertion
failures visible before the afterEach error do not make this incomplete run a
qualified diagnosis. The earlier complete upstream r4 remains valid evidence.

## Repair and qualification

- Replace console logging with diagnostic assertion messages (diagnosis branch
  7c4d06bf258), retaining local/remote query-count and config-boundary facts.
- Add a source preflight that parses changed `*.test.ts` files with the pinned
  TypeScript parser and rejects newly added direct console calls. Compare to
  the first explicitly required ancestor; do not scan standalone child
  fixtures as though they run inside Electron's afterEach. Record checked file
  counts and report locations only, never call arguments or environments.
- Comments/string literals and unchanged upstream calls are not violations.
  This focused static check is not proof that no indirect runtime console
  output can occur; the actual Electron gate remains authoritative.
- Keep the existing full-commit and typecheck guards. Validate candidate JSON
  locally before launch; retain failed attempts rather than reusing run roots.
- 72 Python harness boundary tests passed at07:15:27. The six real TypeScript
  parser fixtures, rejection of the original c5 diagnostic, and the complete
  corrected source run are still pending. No product fix is implemented yet.

Resume automatically after those source-harness gates qualify. Retain the
06:11 cycle/history and the new immediate-reopen-on-recurrence rule. This
source-only repair does not qualify GUI stress or resolve the missing-PTY
coverage audit, Stable composition audit, full matrices, freestyle or handoff.

## Qualified — 07:19:17 UTC

The six real TypeScript parser fixtures passed; scanning the original c5
diagnostic correctly found its single newly added console.log. The corrected
7c4 source preflight found zero violations. Its fresh r2 completed compilation,
layers, transpilation and the complete selected Electron suite: 1245 passing,
15 pending, exactly three expected product assertions failing. Both local and
remote diagnostic messages were captured through assertions, with no
afterEach/output-contract failure or cleanup error. Controller1337592 and
child1338512 are gone. Evidence: source-restored-terminal-relaunch-diagnose-
20260908-r2. The diagnostic RED is harness qualification, not product approval;
the later desktop-storage stage is not reached after an expected RED.

Cycle handled; resume automatically at the independent Insiders correction.
All timestamps remain in history. A new recurrence of this console-output
mechanism immediately reopens this cycle under the September8 rule.
