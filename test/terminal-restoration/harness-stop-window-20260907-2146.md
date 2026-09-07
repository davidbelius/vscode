# Harness stop: three failures in nine minutes — 2026-09-07

The active master workflow stopped under the then-current rolling 30-minute
stop condition in AGENT.md: the third actual harness failure required
preserving evidence, stopping scoped work, and awaiting user direction.
The user's later instruction adds an automatic harness-improvement outer
loop: these failures now feed a repair/qualification cycle followed by
automatic resumption. The timestamps and failed attempts remain evidence;
the old requirement to await routine confirmation is superseded.

| UTC time | Stage | Failure |
| --- | --- | --- |
| 21:37:16 | Local preflight | The expected pinned 5c2e8e2 Linux desktop package did not exist. |
| 21:44:49 | Local preflight | The identity check rejected the correctly built Stable desktop because its product JSON has a null/missing quality field. |
| 21:46:28 | Full-matrix launch | The wrapper attempted to write controller.pid before the runner had created the requested run directory. |

The first failure was addressed by producing the missing package. The second
was addressed in tooling commit 4db549f1d38, with a red-then-green test for
the normal Stable product representation. They remain failures for the
rolling threshold. The third failure started the runner successfully despite
the wrapper's PID-file error; it was stopped at the smoke phase and only its
run-specific process groups were terminated.

Evidence:

- /home/vscode-patch-agent/master-preflight-local-20260907-233716
- /home/vscode-patch-agent/master-preflight-local-r2-20260907-234449
- /home/vscode-patch-agent/master-preflight-local-r3-20260907-234616
- /home/vscode-patch-agent/master-stable-local-full-20260907-234628

No Windows matrix was launched. No result from the interrupted local smoke or
matrix may be treated as an acceptance pass.
