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
