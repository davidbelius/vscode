# Vibe-coded regression: upstream comparison for apparent profile-selection bug

## Regression-stage search — 2026-09-08 20:42–20:45 UTC

Evidence boundary: minimal plain-bash profile reproduced the selection failure
twice in the actual Insiders f884 Windows→Remote SSH GUI, with Terminal Sessions
disabled and no tmux invoked. Independent test commit
7d2f097409dd22d13ff7de10410c8aafc5ae45ca is based directly on upstream
1512d0c4bf14ee644cf3e8617930beae20999e00. Source run
`~/source-contributed-profile-focus-red-20260908-r2` completed20:41:16UTC:
typecheck/layers/transpile passed;1197 Electron tests passed,15 pending;
10 storage tests passed; the terminal API suite had3 passes and exactly1
failure: profile completion was observed before main-thread creation finished
(`true !== false`). No setup, disposal or cleanup failure. This proves an
upstream ordering violation, not yet every causal detail of the GUI symptom.

Web search was supplemented with GitHub's repository-scoped issue/PR API.
Queries included `TerminalProfileProvider` (6 hits), `focusWhenReady` (8),
`terminal profile focus in:title` (1), `is:pr "125125"` (0), and
`is:pr "profile" "focus" in:title` (0), all scoped to microsoft/vscode.
For the separate visual observation, `terminal hint overlap` returned23;
only the close hint-position reports below were followed. Bodies, comments,
closure timelines and relevant commit patches were inspected. Unrelated
keyboard shortcuts, editor groups and terminal-find reports were excluded.

## Strong profile-selection match

[Issue #125125](https://github.com/microsoft/vscode/issues/125125), closed June3,2021:

- problem: A new terminal from an extension-contributed profile does not receive focus.
- similarity: The dropdown creation route and minimal provider reproduce our visible symptom.
- difference: The old report does not establish our remote creation-acknowledgement ordering or previous-terminal selection.
- verdict: same bug (user-visible failure; exact historical versus current mechanism remains to be diagnosed).

Its first closure added selection of the last known terminal in
[515c64f05e6bb767b684024b80e9240ebe49d709](https://github.com/microsoft/vscode/commit/515c64f05e6bb767b684024b80e9240ebe49d709).
The author reported the dropdown still failed, prompting reopening; the
second closure added a focus call in
[be1cf4bddb5ff5e318f69aaa3775390a8beb077b](https://github.com/microsoft/vscode/commit/be1cf4bddb5ff5e318f69aaa3775390a8beb077b).
Both commits are verified ancestors of our unmodified Insiders base. Their
present-day equivalent calls remain in TerminalService. The isolated source
test still fails with that historical code included. This is not an untested
open PR to apply; no separate PR claiming to fix the demonstrated profile
selection/acknowledgement failure was found in this search.

## One nearby open PR, excluded from the candidate-fix gate

[PR #319855](https://github.com/microsoft/vscode/pull/319855), open at search time,
head76e3147ba9fa3f5bedc1d5b659297090acdd681e, base05bf4f5ce25799e2d0daf32bf90cb885ca75a0b9:

- problem: Disposed terminal instances retain startup promises and barriers.
- similarity: Its readiness cleanup touches focusWhenReady and terminal creation.
- difference: Our failure occurs while creating live terminals, without disposing any terminal or waiting on a disposed one.
- verdict: not same bug (it does not claim to fix contributed-profile completion or selection).

No claim that this PR was tested or fixes our issue. Keep it out of the fix
branch unless diagnosis establishes a genuine dependency.

## Separate hint overlap: candidate historical work, not a resolved verdict

[Issue #286080](https://github.com/microsoft/vscode/issues/286080), closed January13,2026:

- problem: A terminal's initial suggestion hint overlaps a lazily updated shell prompt.
- similarity: Our initial hint also obscures the prompt end, reproduced with ordinary bash.
- difference: Our observed trigger is terminal-width reduction after another profile is created, not delayed zsh Git-prompt output.
- verdict: not same bug (different demonstrated trigger; shared underlying cause is still possible).

[#287044](https://github.com/microsoft/vscode/issues/287044) was closed as a duplicate
of #286080; it supplies a delayed Git-prompt example, not independent evidence
of our resize failure. Earlier #212221 likewise concerns initial zsh prompt
updates, so it is not collected as an additional match.

The linked [PR #286392](https://github.com/microsoft/vscode/pull/286392)
recreates the hint on cursor movement. Exact head
16bebacf765cee19e3d0c696410ce6b8624566cd, base
0a29012f26a80170293ed80cf39977b188dda4f1, merged as
f76928590dc39ab13bac53422721e33110b33048. Its release backport is #286803.
The current source contains the referenced cursor-move handling. Before
implementing any hint fix, isolate its resize invariant, check ancestry and
current behavior, and test this candidate head as required by the workflow.
The separate hint PR gate is PENDING, not waived by the profile regression.

## Next gate

Create the separate profile diagnosis branch; confirm the creation/RPC/focus
ordering and explain the passing JavaScript Debug Terminal control. Repeat
the upstream search against the diagnosed mechanism and test any newly found
claiming PR before our fix. Preserve independent GUI/source baseline evidence
and both enabled local/Windows acceptance lanes. No production fix yet.
