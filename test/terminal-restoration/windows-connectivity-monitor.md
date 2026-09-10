# Windows connectivity monitor

The master workflow now includes a user-approved connectivity wait loop.
After `/goal resume`, the parent waits between half-hour deadlines, reviews
this timer's actual result (or makes a bounded probe if the timer is absent),
and resumes pending qualification on recovery after identity/resource checks.
Expected repeated offline readings do not themselves end that monitoring phase.
See `AGENT.md` / `WORKFLOW.md`, Connectivity wait loop, for the complete rule.
The parent must remain operational; this timer alone cannot wake it.

User-requested read-only retry every 30 minutes, installed September 9, 2026
on ArchSurface as `vscode-patch-agent`. The transient user timer
`vscode-windows-connectivity.timer` invokes a bounded SSH `hostname` command
against `agentuser@10.73.42.138` using the existing key and strict host checking.
It neither restarts Windows nor launches builds/tests. A failure records
unreachability, not proof of a crash or a new failed product test.

Inspect from the ArchSurface agent account:

```bash
systemctl --user list-timers vscode-windows-connectivity.timer
journalctl --user -u vscode-windows-connectivity.service --no-pager
```

Stop it:

```bash
systemctl --user stop vscode-windows-connectivity.timer
```

This is a transient systemd timer, not a Codex scheduled task. It cannot wake
the assistant, send a chat notification, or resume the master workflow.
It depends on ArchSurface and its user service manager remaining available;
recreate it after a reboot. Windows qualification and all remaining product
gates remain pending until actual connectivity is restored and checked.

## Probe history (UTC, September 9)

- 14:23:52–14:23:55: timer invoked SSH; exit255, `No route to host`.
  Parent reviewed the actual service timestamps/status and journal at14:24:21.
  Timer remains active, next scheduled14:53:52. This is expected monitoring,
  not an additional harness failure; no product job was launched.
- 14:53:53–14:53:56: scheduled SSH exit255, `No route to host` again.
  Parent reviewed actual service/journal at14:54:24; timer remains scheduled
  for15:23:53. Monitoring continues; no new test attempt or repair activation.
- 15:23:54–15:23:57: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed15:24:20; next timer deadline15:53:54.
  Expected connectivity wait continues; all qualification gates remain pending.
- 15:53:55–15:53:58: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed15:54:24; timer still scheduled for16:23:55.
  No product test, harness repair activation, or additional manual probe.
- 16:23:56–16:23:59: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed16:24:25; next scheduled16:53:56.
  Monitoring remains active; product qualification has not resumed.
- 16:53:57–16:54:00: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed16:54:30; next timer deadline17:23:57.
  No additional manual probe or product/harness test attempt.
- 17:23:58–17:24:01: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed17:24:33; next scheduled17:53:58.
  The requested monitoring phase continues without restarting tests.
- 17:53:59–17:54:02: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed17:54:09; next scheduled18:23:59.
  No new product/harness failure; connectivity monitoring remains active.
- 18:24:00–18:24:03: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed18:24:18; next scheduled18:54:00.
  Monitoring continues. Timer accuracy introduces about one second of drift
  per interval; reported deadlines follow actual timer state, not fixed guesses.
- 18:54:01–18:54:04: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed18:54:24; next scheduled19:24:01.
  Expected monitoring continues; no tests or extra probes launched.
- 19:24:02–19:24:05: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed19:24:33; next scheduled19:54:02.
  Requested monitoring remains active; product/harness gates unchanged.
- 19:54:03–19:54:06: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed19:54:43; next scheduled20:24:03.
  No test or additional manual probe; continuing the authorized wait loop.
- 20:24:04–20:24:07: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed20:24:40; next scheduled20:54:04.
  Monitoring continues; no product or harness qualification attempted.
- 20:54:05–20:54:08: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed20:54:12; next scheduled21:24:05.
  No extra probe or test launch; continuing the requested monitoring phase.
- 21:24:06–21:24:09: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed21:24:29; next scheduled21:54:06.
  No product/harness test attempted; scheduled monitoring remains active.
- 21:54:07–21:54:10: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed21:54:28; next scheduled22:24:07UTC
  (September10 00:24CEST). Monitoring continues; no test restart.
- 22:24:08–22:24:11: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed22:24:41; next scheduled22:54:08UTC.
  Monitoring continues; no product/harness test attempted.
- 22:54:09–22:54:12: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed22:54:41; next scheduled23:24:09UTC.
  Continuing the requested connectivity wait; no extra probe or test run.
- 23:24:10–23:24:13: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed23:24:41; next scheduled23:54:10UTC.
  Monitoring continues; no product/harness qualification resumed.
- 23:54:11–23:54:14: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed23:54:44; next scheduledSeptember10
  00:24:11UTC. Monitoring continues; no additional probe or test launch.

## Probe history (UTC, September 10)

- 00:24:12–00:24:15: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed00:24:46; next scheduled00:54:12UTC.
  Requested monitoring continues; no product/harness test attempted.
