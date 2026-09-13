# Expanded Insiders matrix acceptance — September13,2026

Candidate e2db3a2bc771fab9264e42e8dac669369c65b6fb, Insiders1.138.0,
modified Terminal Sessions0.22.2 (VSIX9e3cdfe0), profile fixturecd64925f,
disposal fixture317a9694. Both enabled lanes used the matching packaged server.
Linux→RemoteSSH remains user-disabled, not PASS.

- Local r2: PASS12:36:07 UTC,2095.8s. Controller3745436/start76445017 exited.
- Windows r1: PASS13:54:05 UTC,4537.2s. Controller3823588/start76668691 exited.
- Parent independently counted34 exact dispatcher START/PASS pairs per lane,
  no omitted case, and the separate cursor result:35checks per lane.
  The additional raw PASS line is the summary footer, not another test.
- Original evidence directories are `evidence/integration-disposal-insiders-local-20260913-r2/`
  and `evidence/integration-disposal-insiders-windows-20260913-r1/`.
- Parent reviewed preflight identities, full status/results, exact GUI and
  panel-profile restart results, selected/focused profile terminal state, and
  original full-resolution profile/disposal PNGs. Windows profile PNG SHA256
  dce46e51307d4457e4eb50abf4c95583d303c6ba28e5240302423e5248684794;
  disposal closed PNG3081207651e3a0a9da522c00d70829e39df47615ad02c60b975702aa1d3d744b.
  Both closed disposal records have zero listeners and no live terminal.

## Cleanup classification

Windows post-run read-only query at13:58:20 UTC found zero run-specific tasks
and zero Code-OSS processes; see `evidence/windows-r1-cleanup-observation-20260913.txt`.
The worker reported18 retained tmux processes; parent inspection found19:
4+4+3+3+1+1+3 sessions from the seven Terminal Sessions cases, each attached
exactly once. Their parent3823975 is the matching remote persistent ptyHost,
under test server3823861 started with this run. This is expected remote PTY
retention after desktop closure, not duplicate attachment or a live controller.
The existing scenario explicitly documents intentionally surviving tmux sessions
and isolates counts by workspace. We did not kill these shells or conceal
them under a claim that all remote processes vanished. Original scoped inventory:
`evidence/windows-r1-retained-pty-observation-20260913.txt`.

Monitoring was resumed after an interrupted parent wait and one premature
worker final while its controller remained live. The same controller identity
was revalidated; no test retry or duplicate launch occurred. These are
orchestration observations, not extra failed product/harness test attempts.

No new product defect was observed in either matrix. The local X11 input
correction also passed the full local suite. This accepts the expanded Insiders
gate only: independent Stable raw/fixed disposal GUI controls, Stable combined
source/package/matrices, fresh Windows freestyle, and exact personal handoff
remain required. It is not final goal completion.
