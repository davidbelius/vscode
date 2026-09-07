# Master workflow stopped: harness reliability did not improve — 2026-09-07

Historical report: the user subsequently replaced this baseline-relative rule
with a stop on the third harness failure within a rolling 30-minute period.
Continue with at most two; see the current workflow for counting and reporting
rules. The evidence below records the earlier stop, not an additional gate.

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
or Terminal Sessions result. It was initially left unchanged under the stop
rule, then corrected during the explicitly authorized experiment below.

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

## Authorized rerun result

The authorized rerun (`~/harness-windows-full-20260907-r2`) passed preflight
and the frozen GUI smoke, but failed in its first full case,
`native-hidden-tmux-client`. The first close/reopen completed and retained one
visible panel terminal. The following reload stalled at **Opening Remote… /
Initializing VS Code Server**. Its Remote SSH log begins resolving again at
22:17:35 and the final renderer evidence is at 22:19:10 (about 95 seconds).
The previous report incorrectly attributed this to the close/reopen and
described a five-minute wait.

The harness applied terminal assertions after detecting a new renderer but
without establishing that Remote SSH had connected. That is an identified
readiness/classification weakness. The underlying resolver stall remains
unclassified: the screenshot alone does not establish a harness root cause,
and the new SSH log stops after checking `ssh.exe -V`. This attempt cannot
count as a terminal-restoration pass or establish another terminal defect.
It is preserved in
`evidence/harness-reliability-stop-20260907/windows-full-r2/`.  Per the stop
condition, no further harness repair or rerun was performed.

The user subsequently requested "improve harness robustness", authorizing the
readiness improvements and qualification described in
`harness-readiness-hardening-20260907.md`. The historical failed attempts remain
in the reliability record; that authorization does not reset their counts.
