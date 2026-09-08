# Paired recovery backport audit: upstream research —2026-09-08

This is a vibe coded regression test for a defect in our Stable backport of
an apparent VS Code terminal-revival bug. It is not a newly numbered upstream
defect. The source RED preserves process IDs5/6/7 but replaces their layout
with8/9/10 when shutdown serialization is cancelled. No Terminal Sessions
extension is involved.

## After qualified regression —15:29–15:31UTC

Qualified Stable source0a15df3e5ef:1194PASS/15pending/one intended assertion
failure, no cleanup error; independent-backport basea413. Equivalent test
8996b69016b on Insiders integrationf884 passes1258+11storage (15pending).
Both source runs pass typechecking, layers and transpilation. These source
controls do not substitute for final GUI acceptance.

Search scope: GitHub issue/PR search in microsoft/vscode, plus web searches
restricted by query to that repository, for terminal persistTerminalState;
terminal shutdown serialization; terminal recovery snapshot cancellation.
The first GitHub query returned0 results; the PR shutdown/serialization query
returned6, of which two were relevant enough to compare below. The remaining
hits concerned agent document/catalog lifetimes, issue reporting, or old editor
revival support. No reviewed PR claims to preserve the existing native client
process/layout recovery pair during cancelled serialization.

[PR271983](https://github.com/microsoft/vscode/pull/271983), merged2025-10-17;
inspected headcd8da7f9c3017985f6fcd03d9eed1336d1974679 and its file patches.

problem: Background forcePersist terminals were not restored across sessions.

similarity: It changes the same layout and process persistence paths.

difference: It adds background-terminal persistence, not cancellable paired publication.

verdict: not same bug (merged feature, not a solving PR).

[PR312482](https://github.com/microsoft/vscode/pull/312482), open;
inspected head1ac34e230de24df25680f2fa88a138a5815c501f and architecture description.

problem: Terminal processes and scrollback depend on the VS Code window lifecycle.

similarity: It aims to improve terminal continuity across restarts.

difference: It adds opt-in daemon-backed terminals instead of repairing the existing native recovery-pair contract.

verdict: not same bug (alternative architecture, not an exact candidate fix).

No PR-head test is claimed: neither reviewed PR claims to fix the demonstrated
invariant on this path. Repeat the search after diagnosis. This is a bounded
search, not proof that no matching report exists.

## After diagnosis —15:35UTC

Diagnosisfe39a60b63c completed full source checks15:34:34:1195PASS/15pending
and the separate storage suite. The actual TerminalService method calls
standalone layout publication, starts serialization without a layout argument,
returns from the bounded shutdown, then observes cancellation. Both inspected
real backends already implement the correct optional paired operation, but
the Stable service/API adaptation omits it.

Repeated GitHub searches: setTerminalLayoutInfo cancel (2 unrelated issues:
Copilot tool cancellation and Wayland menu crash), TerminalBufferState
TerminalLayoutInfo (0), and is:pr terminal revival layout (only271983,
already compared above). No credible solving PR was found at this second
gate. The implementation is a faithful correction of our existing independent
Insiders backport, not a competing new upstream design.
