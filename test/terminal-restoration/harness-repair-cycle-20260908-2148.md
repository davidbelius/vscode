# Harness setup/observation repair — 2026-09-08 21:48 UTC

The frequency rule reopened repair while preparing the independent raw-upstream
profile-focus GUI controls. This is today's20th actual activation, plus the
previously recorded one retrospective missed trigger.

Retained actual failures in the rolling30-minute window:

- 21:23:36: custom-PTY source-test fixture missed normal close cleanup; fixed
  and qualified in8241/source r3, but its original timestamp still counts.
- Approximately21:39: workspace `scripts/` prefix was used in Arch's flat
  staging directory. No controller started. Corrected invocation created
  local controller2130285, which subsequently passed and exited.
- Approximately21:46–21:47: a Windows status poll used ReadAllLines on an
  actively written copy log, causing a sharing-violation observation failure.
  An earlier Get-Content-to-JSON attempt expanded provider metadata excessively;
  that noisy observation did not itself fail the task or establish completion.
- Approximately21:47: the staged server installer was invoked directly despite
  lacking executable permission. Bash rejected it before installation; the
  requested new server target did not exist at21:48:05.

The status and permission failures are not VS Code regressions. No scenario
assertion is weakened, and no new product candidate is accepted by repair.
The Linux GUI/build controllers were already terminal. The Windows copy task
is allowed to finish its scoped copy; query that same task, do not restart it
or interrupt it based on a log-read failure. No new test/build starts during
repair qualification. User windows/profiles remain untouched.

## Correction

Use the staged entry points exactly as documented in HARNESS.md, with explicit
Python/Bash interpreters and mode-preserving transfers. The successful local
raw-upstream run already qualifies the corrected flat Python path. Qualify the
installer using Bash on the still-absent, explicitly scoped new server target.

New shared `query-windows-build-task.ps1` queries task state before touching
logs, uses a bounded FileShare.ReadWrite/Delete stream, emits plain-string JSON,
and reports an unavailable log separately from task state. Fixtures cover a
live writer, exclusive lock, missing log, oversized log, compact serialization,
and actual missing-task refusal. Run them on Windows, then query the real copy
task and inspect its actual terminal result before continuing preparation.

Qualification PASS21:52UTC: all six Windows status fixtures passed, then the
new observer read the real copy task Ready/result0 and its bounded transcript
without a warning. Copy completed23:50:27local/21:50:27UTC;264393 files, zero
copy failures. Fixture evidence is in the VM temp directory
`vscode-task-status-fixture-7e4ba7848fe044f9b5390bf4666093fb`.
The explicit Bash installer completed successfully for the new target; its
server reports1.138.0/f7de0d02fdf and its own Node loaded vsda and verified a
fresh signed challenge (`ok`) at21:52:21UTC. Corrected Python path had already
passed the real local GUI smoke/focused check. No GUI scenario/input behavior
changed in this repair; the actual Windows task and Linux installer checks
qualify these setup/observation boundaries, not product acceptance.

Resume the existing Windows source preparation and subsequent GUI gates.
Preserve all original failures: this cycle does not reset rolling history or
any product acceptance gate. A recurrence of these mechanisms reopens repair
immediately, independent of the failure rate.
