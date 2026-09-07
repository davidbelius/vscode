# Master workflow stopped: harness reliability did not improve — 2026-09-07

The master workflow stopped under the user-directed harness-reliability stop
condition in `AGENT.md`. No test or build process remains running.

## Comparable Windows evidence

Pre-refactor Windows execution had one harness abort before the accepted full
run:

- `~/vscode-windows-remote-full-5c2e-20260907-185008` stopped before its first
  case could close normally because the external process-observer hook was not
  exported.
- The immediate rerun,
  `~/vscode-windows-remote-full-5c2e-r2-20260907-185305`, completed all 26
  cases. This is 1 harness-caused abort across 27 attempted case executions
  (about 3.7%), or 1 of 2 matrix attempts.

Refactor qualification and the first frozen full run produced:

| Lane | Attempted runs | Harness-caused failures | Successful runs |
| --- | ---: | ---: | ---: |
| Windows → Remote SSH | 5 | 3 | 2 |
| Local Linux | 3 | 2 | 1 |

Windows failures were: process-local PowerShell execution policy missing (r1),
cmd.exe result-path parsing (r2), and the full run r1. Local failures were:
virtualenv Python symlink resolution (r1) and dconf retaining the DevTools
listener after normal exit (r2). All qualification fixes were preserved and
tested, but they still count as failed attempts. The two Windows smoke passes
and one Local smoke pass are not enough to offset these rates.

The new full Windows evidence is
`~/harness-windows-full-20260907-r1`, copied locally under
`evidence/harness-reliability-stop-20260907/windows-full-r1/`. It passed the
frozen GUI smoke and the first full case, then stopped in
`native-title-process-reattach` before product assertions:

```text
Workspace state lookup failed: Expected one database for
'vscode-remote://ssh-remote+archsurface-test/...', found 0
```

The live Windows descriptor encodes the authority as
`ssh-remote%2Barchsurface-test`; the strict locator decodes the URI path but
not its authority/netloc. This is an identified harness defect, not a VS Code
or Terminal Sessions result. It has deliberately not been fixed or retried:
the stop rule requires user direction rather than another autonomous repair
loop.

## Conclusion

The refactor has not demonstrated a significant reduction in harness errors.
Its observed qualification/frozen-run failure rate is materially higher than
the comparable pre-refactor Windows sequence. The master workflow is stopped,
the current candidate is not accepted, and no personal installation was
changed. Linux → Remote SSH remains user-disabled.

The user explicitly authorized one repair-and-rerun experiment after this
report. The narrow authority-decoding fix has a red-then-green unit test. This
does not reset the comparison or change the stopped conclusion unless the
fresh comparable full run demonstrates a material reliability improvement.
