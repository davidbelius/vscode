# Windows build-log observer: UTF-16 bounded tail

At01:54:40UTC September9 the real PR334344 build task was still Running,
but the shared observer returned a tail containing alternating NUL characters.
PowerShell redirected output has a UTF-16LE BOM; seeking past the first64KiB
before constructing a UTF-8 StreamReader prevented its normal BOM detection.
This is an observation failure, not a failed build or a VS Code issue. It is
distinct from September8's file-sharing/provider-metadata mechanisms.

Accounting: one actual observer failure on September9, no frequency-triggered
repair activation. The expected injected regression failure below is not a
second actual failure. No build/test restart was caused by the malformed tail.

Extended the existing Windows observer fixtures with large UTF-16LE and
UTF-16BE logs containing a non-ASCII final line. The unmodified observer was
RED (`UTF16 bounded tail decoding failed: utf-16`). It now detects the BOM at
the beginning, aligns UTF-16 seek offsets, and retains bounded shared reads
and task-first state inspection. Existing UTF-8, live-writer, locked/missing
log, compact JSON and missing-task tests remain.

Real Windows fixtures PASS; evidence directory:
`C:/Users/agentuser.DESKTOP-V977O7C/AppData/Local/Temp/vscode-task-status-fixture-edbf946690e542f5b7d8ed999a0dd113`.
Then the same original task `VSCodeRestoration-Build-pr334344-20260909-r1`
was re-observed01:57:54 with readable postinstall/build-dependency progress,
Running state, unchanged01:50:12 start identity and no log warning. No GUI
input behavior or product assertion changed; this qualifies the observer,
not product acceptance.
