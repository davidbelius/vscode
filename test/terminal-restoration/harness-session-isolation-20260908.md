# Harness isolation repair — 2026-09-08

At 00:07:34 UTC, Insiders local full run
`~/master-complete-insiders-local-20260907-r1` stopped at
`native-hard-evolving`: four GUI editor terminals, no panel terminal, but
five tmux clients in all 30 final samples. The screenshot agrees with the
four-editor topology. This run is **not passed**.

## Diagnosis: cross-run test-state contamination

All native cases named their tmux session solely by debug port:
`native-handoff-19501`. The unexpected client was PID 939656; the four
current clients were 981970, 981972, 981974, and 981976.

The earlier Stable Windows run's remote ptyhost log explicitly records:

```text
2026-09-08 01:34:11.116 [trace] PtyService#_onProcessReady:
id=203, pid=939656
cwd=/home/vscode-patch-agent/master-complete-windows-20260907-r1/matrix/native-hard-evolving-state/workspace
```

That timestamp is ArchSurface local time (UTC+2), before the current local
run. Its launch configuration used the same `native-handoff-19501` name.
Source log:
`~/.vscode-server-oss-stable-matrix/.vscode-server/data/logs/20260908T010948/ptyhost.log`,
line 4401; surrounding launch records start at line 4392.
The Windows run was deliberately interrupted at 23:34 UTC. Its remote PTY
survived, which is expected behavior for persistent terminals, but the next
test attached to its session. Fresh VS Code profiles alone did not isolate
tmux state. This is a harness failure, not evidence of a new product defect.

Failure evidence is preserved in the workspace under
`evidence/harness-session-isolation-20260908/native-hard-evolving-state`
and in the original full run. No original failure is relabeled as a pass.

## Repair and coverage

- Derive native session identity from a SHA-256 digest of the run-specific
  initial workspace path plus the port, with a safe fixed-format session name.
- Retain that identity through reloads, full restarts, and Save Workspace As;
  launch uses the already-staged settings, including per-terminal suffixes.
- The legacy Windows native-profile option validates the staged profile
  instead of silently replacing its identity with the port-only name.
- Record the namespace in each case's artifacts. Use exact tmux cleanup
  targets. Refusing an already-existing case root does not execute cleanup.
- Keep the existing exact per-session client-count assertions unchanged:
  old-run clients cannot contaminate a new run, but an extra client belonging
  to the current run still fails.
- Nine namespace checks cover foreign-client contamination, current-run
  duplicates, restart stability, distinct roots/ports, safe names, invalid
  inputs, Windows preservation of staged per-terminal identities, and
  refusal of reused roots without cleanup side effects.
  The eight existing client-count checks and 47 runtime checks also pass.

Local Insiders qualification passed at 00:23:22 UTC:
`~/harness-isolation-insiders-local-20260908-r1`, including fresh GUI smoke
and the previously failing native-hard-evolving scenario with exact client
counts after three hard restarts. Nine namespace checks pass on both hosts.
Windows qualification is now running at
`~/harness-isolation-insiders-windows-20260908-r1`, selecting native-hard-evolving
and native-save-workspace-mixed-close-reopen after its own fresh GUI smoke.
Both enabled settings and reruns of invalidated acceptance gates are still
required. No production source or personal
installation is changed by this repair.

## Failure accounting

Count the actual failed attempt once, at **00:07:34 UTC**, across all enabled
lanes. Classification was established later using the original timestamp.
At that failure, the retained 23:42:29 build failure is the only other
harness failure inside the preceding 30 minutes; the 23:34 attempt is outside.
Thus this is an isolated repair under the two-failure allowance, not a new
third-failure trigger. Preserve prior trigger history and original evidence.
Expected failure-injection unit checks are not failed workflow attempts.
