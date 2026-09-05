# Vibe-coded regression and fix: revived terminal ID collision

This branch contains a vibe-coded regression test and correction for an
apparent VS Code bug in panel/editor terminal-revival arbitration. A minimal
extension using only `vscode.window.createTerminal` reproduces the loss; it does
not depend on Terminal Sessions.

After a workspace transition and pty-host revival, a panel process can receive
the same numeric PTY ID held in a different terminal editor's old memento. The
previous overlap fix treated that equality as sufficient and discarded the
panel claim. Numeric IDs are scoped to a pty-host generation. The correction
makes two available shell-integration nonces authoritative, then two available
PIDs, and uses the numeric ID only when neither stronger identity is available.

## Related reports

- problem: microsoft/vscode#327326 requests an extension-visible terminal ID that remains stable across revival.
  similarity: It confirms that process IDs can change during revival and therefore are not durable logical identity.
  difference: It is a public API request and does not report a panel/editor claim collision.
  verdict: not same bug (same identity invariant).
- problem: microsoft/vscode#140429 reports terminal editors disappearing after restart and was fixed in 2022.
  similarity: Both produce a missing terminal during mixed panel/editor restoration.
  difference: It predates the overlap arbitration code and contains no reused-ID evidence.
  verdict: not same bug.
- problem: microsoft/vscode#319200 reports a terminal editor restoring another workspace's working directory.
  similarity: It may associate revived state with the wrong logical terminal or workspace.
  difference: It reports wrong cwd and no panel/editor collision evidence.
  verdict: not same bug.

Symptom-based and mechanism-based searches found no pull request claiming to
fix this specific collision, so there was no candidate upstream patch to test.
