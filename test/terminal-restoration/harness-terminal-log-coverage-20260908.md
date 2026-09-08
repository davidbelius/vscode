# Terminal diagnostic collection coverage — September8, 2026

While auditing the unavailable-PTY GUI case, source inspection showed that
`collect-harness-client-logs.py` selected renderer/extension/main/Remote-SSH
logs but omitted `terminal.log` and `ptyhost.log`. TerminalProcessManager writes
attachment warnings to the former; the backend writes revival mappings to
the latter. Missing those channels could obscure a failure's explanation.
This is an isolated diagnostic-coverage improvement, not a product fix, a
new failed GUI attempt, or closure of the separate missing-PTY test audit.

A focused fixture first returned an empty dictionary instead of the expected
attachment warning and revival mapping: RED before changing the collector.
The collector now includes both terminal channels, keeping only logger-level
warnings/errors and the specific informational revival mapping. Trace records
that contain full environments or serialized buffers are excluded even when
their payload includes words such as `error`, `reconnect` or `[warn]`.
Existing credential-line redaction remains in place. Collection is still
limited to the dedicated supplied profile, newest three log sessions,128KiB
tails per selected file, and120 returned records per file. It is not a full
historical log search or proof that an earlier warning never happened.

Qualification:

- All77 harness unit tests PASS locally and on ArchSurface at09:08UTC.
- Actual Windows embedded Python executed the byte-identical new collector
  against the completed focused f884 test profile, read-only. It collected18
  log files, including terminal/PTY channels in all three retained sessions.
  No GUI or test-profile mutation was performed.
- Collector SHA-256:
  `8a0b922974d1f23d91ada6c9e76cb22116d6b7a785cab99a65e4e10ede2ee303`.
- Evidence: `evidence/client-log-coverage-20260908-r1` in the workspace;
  real Windows receipts/logs also retained at ArchSurface
  `~/client-log-coverage-20260908-r1`.

The Python3.14 unit logs contain two ResourceWarnings from the existing
descriptorless SQLite snapshot fixture: its connection context managers
commit transactions but do not explicitly close connections before garbage
collection. They are not GUI failures or warnings introduced by collecting
terminal logs; all77 assertions passed. The original output is preserved.

Only the future-run source collector/tests were updated on ArchSurface. The
active full local matrix continues using its frozen, unchanged snapshot.
No product assertion, GUI action, timeout or acceptance gate was changed.
