# Stable pseudoterminal disposal: known upstream defect exposed during backporting

Observed September 9, 2026, while validating the independent profile-focus
backport. This is separate from lost tmux terminals and from contributed-profile
acknowledgement. No Terminal Sessions is involved.

## Evidence and classification

- Profile backport `29516a111896fc001126c41606c188ad73c68a10` passed both
  shell/custom-PTY acknowledgement assertions, but its source run
  `source-stable-profile-focus-fix-20260909-r1` failed cleanup at08:54:14UTC.
  Three listener disposables remained; the subsequent unexpected-console-output
  failure is a consequence of that same leak report, not another attempt.
- Unlike September8's fixture omission, this run did deliver process exit and
  terminal close. Stable's underlying implementation still leaks the empty
  buffer subscription and the custom event subscriptions. Current Insiders
  has an upstream disposal refactor that Stable lacks.
- Test-only branch `test/stable-pseudoterminal-disposal-upstream`, revision
  `2e3cb7a02770a66c47af9a9b1d67fbd4b6025461`, adds the upstream author's
  regression unchanged to raw Stable08d4889, without our profile fix.
- That independent control `source-stable-pseudoterminal-disposal-red-20260909-r1`
  failed09:05:25UTC at the intended assertion: inputs are ['before','after']
  instead of ['before']; the supposedly closed terminal still receives input.
  Typecheck/layers/transpile and the earlier suites passed. Both controller
  and child are gone.
- This establishes a pre-existing Stable product defect, not recurrence of the
  previously repaired missing-close fixture. Keep the two failed runs as product
  evidence; do not relabel them as passing or count duplicate leak messages.
  Harness totals remain13 failed attempts/3 formal cycles on September9.
  This is one additional observed, already upstream-known VS Code issue;
  no new Terminal Sessions issue or original fix has been established.

The dedicated diagnosis branch is
`diagnose/stable-pseudoterminal-disposal-upstream`, based on that isolated
Stable test control. It contains documentation, not a production change.

## Upstream research and candidate check

Initial search used local upstream history for extHostTerminalService and then
opened [PR #333397](https://github.com/microsoft/vscode/pull/333397).
Post-diagnosis searches on September9 used the PR number/pseudoterminal and
_terminalProcessDisposables/leak; they found no additional credible candidate.
Unrelated search hits are intentionally omitted.

- problem: Closing an extension-owned terminal can leave its process and listener subscriptions alive.
- similarity: Our raw-Stable control still dispatches input after terminal close and the profile fixture exposes retained subscriptions.
- difference: The report focuses on resource retention, not our separate creation/focus acknowledgement race.
- verdict: same bug (upstream-known disposal defect, not another terminal-restoration race).

Exact PR head: `481d87fda375a8fb427c5cb79ad98bc1c965b968`.
Its parent: `cd429513258458bcbe37b17fe714874197fe2adf`.
Merged upstream commit: `4d3de9df1f41c01095b4458f6e6d325675728a71`.
The relevant production module and regression file are byte-identical at that
head and our raw Insiders1512 base (SHA256b15ddbb8bcc1d4352784a86457935f0e500d5da78af72eead27eb4f9e1df0e52
and32946f41bdd246e2e44389449611f4b88f59fba34d388011e35649c5c5855a17).
Their earlier Insiders passes are supporting evidence, not an exact-head run.

The exact-head archive was created from the canonical repository, SHA256
807d41f98bec2643d6c90319ab41476467a4b89cdfa1949401fc8f8e6f4602cc.
Its source version is1.136.0, Node24.18.0 and Electron42.10.0. Its dependency
locks differ from current Insiders, so do not substitute that dependency cache.
Windows task `VSCodeRestoration-Build-PR333397-20260909-r1` started09:05:07UTC
under S4U/Session0, with a fresh scoped source and the ordinary foreground
dependency-install pipeline. Root: %LOCALAPPDATA%/vscode-upstream-pr333397-exact-head.
Observed live09:05:36: Node26728/parent11132/session0. Packaging subsequently
passed at10:08:55UTC with a build receipt pinned to the exact PR head.

The first source attempt stopped at10:23:11 before any tests: its manifest
pinned LF Git-blob bytes for scripts/test.bat instead of the canonical archive's
committed CRLF materialization. This was a harness preparation failure, retained
and repaired separately in harness-repair-cycle-20260909-1023.md. No source
bytes or test assertions were changed. Parent qualified both GUI repair smokes
before the explicitly authorized fresh source r2 attempt.

Exact-head source r2 passed10:52:26.5041842UTC. Actual Windows task
`VSCodeRestoration-Test-PR333397-20260909-r2` reached Ready/result0, its own
source transpilation completed, and its ordinary Electron test entry point
ran the unchanged upstream module:3passing (clean-registry setup check,
link-provider/cache cleanup, and extension-process release on terminal close).
No skips, test failures or suppressed leak guard; all13 pinned raw source
inputs still matched afterward. Terra reported scoped process cleanup and
parent independently reviewed the receipt and test output. Evidence is in
`evidence/upstream-pr333397-exact-head-test-20260909-r2/`.

This qualifies the exact upstream candidate at source-regression scope;
`guiAcceptance` is false. Node deprecation and GPU recovery stderr remain
in the original Electron log, not silently removed. The separate raw Stable
RED above is preserved. The PR parent's production module is byte-identical
to raw Stable's module (SHA256
75232e1ca6c0788de8851761048dc2de4a5d3906821c58419a5089ad04816ac5),
supporting a faithful independent backport without mixing the profile fix.

Do not write a competing disposal fix, suppress the leak detector, or remove
the custom-PTY assertion to obtain green. First qualify the exact upstream
candidate, then keep any necessary Stable disposal backport independent from
the profile-focus and resize fixes. No disposal backport or combined Stable27
branch had been created at the observation checkpoint. Source/focused/full GUI,
fresh Windows freestyle and exact personal installation/rollback gates remain.

## Independent faithful Stable backport — September 9, 11:07 UTC

After the exact upstream Windows source test passed, created canonical branch
`stable/fix-pseudoterminal-disposal-upstream` directly from raw Stable08d4889.
Commit `c107dba2e6cd7f1204941df141dd28bf0c0b81c7` is an unchanged `-x`
cherry-pick of the upstream PR head, retaining Simon Siefke's authorship and
both original files byte-for-byte. It contains no profile-focus or tab-list
fix. This is vibe-coded verification/backport work for an apparent VS Code
bug already fixed upstream, not a claim of authorship of the upstream fix.

A fresh, separately staged Arch source tree and explicit source-only manifest
pin this commit. The previous raw-Stable RED source and logs remain intact.
Stable source validation is being run with the matching42.8.1 bare Electron,
unchanged leak checks and explicitly declared lockfile-identical dependencies.
No combined Stable candidate or full GUI acceptance is claimed here.

Independent Stable source run `source-stable-pseudoterminal-disposal-fix-20260909-r1`
passed at11:14:09UTC (80.2seconds): typecheck, layers, transpilation,
1187 Electron terminal/storage/extensions tests (15upstream pending),10storage
tests and3API/registry tests. Both the explicit upstream disposal regression
and final raw source/lockfile identity check passed. Controller2750432 and its
children exited. Evidence is copied to the workspace under that run name.
This is a source pass, not a GUI or combined-release acceptance.
