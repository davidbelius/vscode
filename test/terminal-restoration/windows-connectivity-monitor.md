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
- 00:54:13–00:54:16: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed00:54:48; next scheduled01:24:13UTC.
  Monitoring remains active; no extra probe or test launch.
- 01:24:14–01:24:17: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed01:24:42; next scheduled01:54:14UTC.
  Requested monitoring continues; no product/harness test attempted.
- 01:54:15–01:54:18: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed01:58:43; next scheduled02:24:15UTC.
  Timer verified active/waiting; no extra probe or test launch.
- 02:24:16–02:24:19: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed02:24:40; next scheduled02:54:16UTC.
  Verified timer wait completed; no product/harness test attempted.
- 02:54:17–02:54:20: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed02:54:31; next scheduled03:24:17UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 03:24:18–03:24:21: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed03:24:42; next scheduled03:54:18UTC.
  Requested timer wait continues; no product/harness test attempted.
- 03:54:19–03:54:22: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed03:54:45; next scheduled04:24:19UTC.
  Timer verified active/waiting; no extra probe or test launch.
- 04:24:20–04:24:23: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed04:24:39; next scheduled04:54:20UTC.
  Requested monitoring continues; no product/harness test attempted.
- 04:54:21–04:54:24: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed04:54:27; next scheduled05:24:21UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 05:24:22–05:24:25: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed05:24:40; next scheduled05:54:22UTC.
  Requested monitoring continues; no product/harness test attempted.
- 05:54:23–05:54:26: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed05:54:43; next scheduled06:24:23UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 06:24:24–06:24:27: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed06:24:46; next scheduled06:54:24UTC.
  Requested monitoring continues; no product/harness test attempted.
- 06:54:25–06:54:28: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed06:54:49; next scheduled07:24:25UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 07:24:26–07:24:29: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed07:24:43; next scheduled07:54:26UTC.
  Requested monitoring continues; no product/harness test attempted.
- 07:54:27–07:54:30: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed07:54:36; next scheduled08:24:27UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 08:24:28–08:24:31: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed08:24:56; next scheduled08:54:28UTC.
  Requested monitoring continues; no product/harness test attempted.
- 08:54:29–08:54:32: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed08:54:55; next scheduled09:24:29UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 09:24:30–09:24:33: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed09:24:53; next scheduled09:54:30UTC.
  Requested monitoring continues; no product/harness test attempted.
- 09:54:31–09:54:34: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed09:54:58; next scheduled10:24:31UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 10:24:32–10:24:35: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed10:25:00; next scheduled10:54:32UTC.
  Requested monitoring continues; no product/harness test attempted.
- 10:54:33–10:54:36: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed10:55:08; next scheduled11:24:33UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 11:24:34–11:24:37: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed11:25:15; next scheduled11:54:34UTC.
  Requested monitoring continues; no product/harness test attempted.
- 11:54:35–11:54:38: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed11:54:52; next scheduled12:24:35UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 12:24:36–12:24:39: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed12:25:09; next scheduled12:54:36UTC.
  Requested monitoring continues; no product/harness test attempted.
- 12:54:37–12:54:40: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed12:55:01; next scheduled13:24:37UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 13:24:38–13:24:41: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed13:25:08; next scheduled13:54:38UTC.
  Requested monitoring continues; no product/harness test attempted.
- 13:54:39–13:54:42: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed13:55:12; next scheduled14:24:39UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 14:24:40–14:24:43: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed14:25:06; next scheduled14:54:40UTC.
  Requested monitoring continues; no product/harness test attempted.
- 14:54:41–14:54:44: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed14:54:53; next scheduled15:24:41UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 15:24:42–15:24:45: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed15:25:10; next scheduled15:54:42UTC.
  Requested monitoring continues; no product/harness test attempted.
- 15:54:43–15:54:46: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed15:54:47; next scheduled16:24:43UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 16:24:44–16:24:47: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed16:25:11; next scheduled16:54:44UTC.
  Requested monitoring continues; no product/harness test attempted.
- 16:54:45–16:54:48: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed16:55:12; next scheduled17:24:45UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 17:24:46–17:24:49: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed17:25:01; next scheduled17:54:46UTC.
  Requested monitoring continues; no product/harness test attempted.
- 17:54:47–17:54:50: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed17:55:15; next scheduled18:24:47UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 18:24:48–18:24:51: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed18:25:17; next scheduled18:54:48UTC.
  Requested monitoring continues; no product/harness test attempted.
- 18:54:49–18:54:52: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed18:55:00; next scheduled19:24:49UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 19:24:50–19:24:53: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed19:25:24; next scheduled19:54:50UTC.
  Requested monitoring continues; no product/harness test attempted.
- 19:54:51–19:54:54: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed19:55:20; next scheduled20:24:51UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 20:24:52–20:24:55: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed20:25:01; next scheduled20:54:52UTC.
  Requested monitoring continues; no product/harness test attempted.
- 20:54:53–20:54:56: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed20:55:27; next scheduled21:24:53UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 21:24:54–21:24:57: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed21:25:09; next scheduled21:54:54UTC.
  Requested monitoring continues; no product/harness test attempted.
- 21:54:55–21:54:58: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed21:55:26; next scheduled22:24:55UTC
  (September11 00:24CEST). Monitoring continues; no test launch.
- 22:24:56–22:24:59: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed22:25:31; next scheduled22:54:56UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 22:54:57–22:55:00: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed22:55:07; next scheduled23:24:57UTC.
  Requested monitoring continues; no product/harness test attempted.
- 23:24:58–23:25:01: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed23:25:29; next scheduled23:54:58UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 23:54:59–23:55:02: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed23:55:36; next scheduledSeptember11
  00:24:59UTC. Requested monitoring continues; no test launch.

## Probe history (UTC, September 11)

- 00:25:00–00:25:03: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed00:25:07; next scheduled00:55:00UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 00:55:01–00:55:04: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed00:55:26; next scheduled01:25:01UTC.
  Requested monitoring continues; no product/harness test attempted.
- 01:25:02–01:25:05: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed01:25:12; next scheduled01:55:02UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 01:55:03–01:55:06: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed01:55:24; next scheduled02:25:03UTC.
  Requested monitoring continues; no product/harness test attempted.
- 02:25:04–02:25:07: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed02:25:28; next scheduled02:55:04UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 02:55:05–02:55:08: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed02:55:29; next scheduled03:25:05UTC.
  Requested monitoring continues; no product/harness test attempted.
- 03:25:06–03:25:09: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed03:25:28; next scheduled03:55:06UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 03:55:07–03:55:10: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed03:55:29; next scheduled04:25:07UTC.
  Requested monitoring continues; no product/harness test attempted.
- 04:25:08–04:25:11: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed04:25:21; next scheduled04:55:08UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 04:55:09–04:55:12: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed04:55:34; next scheduled05:25:09UTC.
  Requested monitoring continues; no product/harness test attempted.
- 05:25:10–05:25:13: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed05:25:17; next scheduled05:55:10UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 05:55:11–05:55:14: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed05:55:21; next scheduled06:25:11UTC.
  Requested monitoring continues; no product/harness test attempted.
- 06:25:12–06:25:15: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed06:25:36; next scheduled06:55:12UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 06:55:13–06:55:16: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed06:55:41; next scheduled07:25:13UTC.
  Requested monitoring continues; no product/harness test attempted.
- 07:25:14–07:25:17: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed07:25:42; next scheduled07:55:14UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 07:55:15–07:55:18: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed07:55:37; next scheduled08:25:15UTC.
  Requested monitoring continues; no product/harness test attempted.
- 08:25:16–08:25:19: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed08:25:37; next scheduled08:55:16UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 08:55:17–08:55:20: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed08:55:36; next scheduled09:25:17UTC.
  Requested monitoring continues; no product/harness test attempted.
- 09:25:18–09:25:21: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed09:25:39; next scheduled09:55:18UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 09:55:19–09:55:22: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed09:55:42; next scheduled10:25:19UTC.
  Requested monitoring continues; no product/harness test attempted.
- 10:25:20–10:25:23: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed10:25:45; next scheduled10:55:20UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 10:55:21–10:55:24: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed10:55:57; next scheduled11:25:21UTC.
  Requested monitoring continues; no product/harness test attempted.
- 11:25:22–11:25:25: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed11:25:50; next scheduled11:55:22UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 11:55:23–11:55:26: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed11:55:44; next scheduled12:25:23UTC.
  Requested monitoring continues; no product/harness test attempted.
- 12:25:24–12:25:27: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed12:25:42; next scheduled12:55:24UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 12:55:25–12:55:28: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed12:55:47; next scheduled13:25:25UTC.
  Requested monitoring continues; no product/harness test attempted.
- 13:25:26–13:25:29: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed13:25:51; next scheduled13:55:26UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 13:55:27–13:55:30: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed13:55:53; next scheduled14:25:27UTC.
  Requested monitoring continues; no product/harness test attempted.
- 14:25:28–14:25:31: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed14:25:50; next scheduled14:55:28UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 14:55:29–14:55:32: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed14:55:53; next scheduled15:25:29UTC.
  Requested monitoring continues; no product/harness test attempted.
- 15:25:30–15:25:33: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed15:25:40; next scheduled15:55:30UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 15:55:31–15:55:34: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed15:55:58; next scheduled16:25:31UTC.
  Requested monitoring continues; no product/harness test attempted.
- 16:25:32–16:25:35: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed16:25:59; next scheduled16:55:32UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 16:55:33–16:55:36: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed16:55:43; next scheduled17:25:33UTC.
  Requested monitoring continues; no product/harness test attempted.
- 17:25:34–17:25:37: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed17:25:56; next scheduled17:55:34UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 17:55:35–17:55:38: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed17:55:59; next scheduled18:25:35UTC.
  Requested monitoring continues; no product/harness test attempted.
- 18:25:36–18:25:39: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed18:26:02; next scheduled18:55:36UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 18:55:37–18:55:40: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed18:56:06; next scheduled19:25:37UTC.
  Requested monitoring continues; no product/harness test attempted.
- 19:25:38–19:25:41: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed19:26:02; next scheduled19:55:38UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 19:55:39–19:55:49: scheduled SSH exit255, `Connection timed out`.
  Actual service/journal reviewed19:56:01; next scheduled20:25:39UTC.
  Error changed from no-route to timeout, but no successful connection or
  host identity was obtained. Monitoring continues; no test launch.
- 20:25:40–20:25:43: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed20:26:07; next scheduled20:55:40UTC.
  Timer remains active/waiting; no extra probe or test launch.
- 21:00 UTC recovery investigation: an additional bounded SSH probe from
  ArchSurface returned `No route to host`; the ArchSurface route exists, but
  neighbour discovery for `10.73.42.138` is `FAILED` and two ICMP packets
  received no replies. Windows host identity and event logs could not yet be
  collected; this points to host/network unavailability rather than merely an
  SSH daemon failure.
- 20:55:41–20:55:44: scheduled SSH exit255, `No route to host`.
  Actual service/journal reviewed20:56:06; next scheduled21:25:41UTC.
  Requested monitoring continues; no product/harness test attempted.
- 2026-09-13 10:00 UTC recovery: SSH reached Windows host `DESKTOP-V977O7C`
  through ArchSurface. Windows reports boot at 09:52:44 UTC (11:52:44 local)
  and 61.3 GB free on C:. System events show no Kernel-Power 41,
  unexpected-shutdown 6008, or bugcheck 1001. The last shutdown was a planned
  restart at 19:37:39 UTC on Sep 11, initiated by
  `C:\WINDOWS\servicing\TrustedInstaller.exe` for an operating-system
  upgrade; OpenSSH then stopped as part of shutdown. Windows Update subsequently
  reports successful installation of KB5124008 and KB5126052 at 09:55:10 UTC
  on Sep 13. Conclusion: evidence supports a Windows Update restart, not a
  crash; the approximately 38-hour outage before boot remains unexplained by
  the available event records.
- 2026-09-13 10:20 UTC readiness: no running scoped scheduled build tasks or
  Code/Node processes; Explorer is running in interactive session 1. C: has
  69,890,273,280 bytes free. The user identified Linux as the default dual-boot
  target, which provides a plausible explanation for Windows SSH being absent
  after planned update restarts. At the user's request Windows Boot Manager is
  now first in firmware order, followed by Ubuntu, USB, Internal Storage and
  PXE Network. The original PXE entry was accidentally omitted in the initial
  change and restored during verification. No reboot was performed to verify
  the next boot. The default-boot change alone is not a GUI test pass.
