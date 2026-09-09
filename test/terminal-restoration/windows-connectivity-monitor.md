# Windows connectivity monitor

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
