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

Follow-up search2026-09-09 at00:01–00:03UTC (while the unchanged966 Windows
matrix owns the GUI): web queries for VS Code/xterm terminal resize, cursor,
bash prompt and initial-hint overlap; primary GitHub issue search
`repo:microsoft/vscode is:issue terminal cursor resize` returned149 results
(first20 titles reviewed), and `repo:xtermjs/xterm.js is:issue cursor resize`
returned84 (first15 reviewed). These are supplemental search results, NOT a
replacement for an isolated resize regression and its diagnosis-stage search.
No new source fix was designed or implemented from these reports.

[Issue #309160](https://github.com/microsoft/vscode/issues/309160) and its
open [PR #309165](https://github.com/microsoft/vscode/pull/309165), checked via
the issue/PR bodies and primary API:

- problem: Changing zoom leaves terminal canvas/font dimensions stale and misaligns prompt and suggestion output.
- similarity: Our retained image also shows cursor/hint misalignment after the terminal becomes narrower.
- difference: Our action created a profile and revealed the tab list without an explicit zoom change; DPR/font metrics have not yet been measured across that action.
- verdict: not same bug (not established; retain as a candidate if diagnosis demonstrates stale zoom/DPR metrics).

PR head `d8d5dd833e7e8ee09744d49865749f650c755b08`, base
`63f7113ca6db5d3d3e341fa565ce5075e42f41d2`, open/unmerged as checked.
It proposes zoom/DPR listeners and deferred full relayout; it has NOT been
tested here. If the isolated invariant and diagnosis make this a credible
solving PR, test its exact head before our own competing fix. Its description
is the author's claim, not an independently established cause of our symptom.

[Issue #291679](https://github.com/microsoft/vscode/issues/291679), open,
body and all6 comments reviewed:

- problem: A reopened bash terminal displays its cursor inside the prompt path.
- similarity: Our old terminal's cursor also appears before the visible prompt end.
- difference: That report ties the symptom to process revival and a previous project's path; our preserved sequence uses a freshly created shell before any reload or close.
- verdict: not same bug (the documented restoration trigger does not match our fresh-shell trigger).

Other broad matches (IME, ConPTY, multiline reflow and malformed colored
prompts) were not collected as additional comparisons: none demonstrates the
fresh Linux bash/no-input width-change invariant. The Arch account's PS1 was
read-only checked as the ordinary `[\\u@\\h \\W]\\$ ` form, with no custom
colored prompt/plugin inferred. This is not a diagnosis of the cursor shift.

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

## Diagnosis-stage search — September 8, 20:52–21:04 UTC

The diagnostic assertion now records the outer profile RPC completing before
main-thread terminal creation. See contributed-profile-focus-diagnosis.md.
GitHub repository-scoped searches for `createContributedProfileTerminal` (2),
`createTerminalFromOptions` (6), `createContributedTerminalProfile` (4), and
`terminal profile "race"` (58; all returned titles reviewed) were followed up
by inspecting the relevant PR bodies. Narrow acknowledgement/await and
terminal/profile/focus-title queries found no additional candidate. Broad
contributed/focus searches were noisy and are not claimed exhaustively reviewed.

Three code-path matches were checked and excluded; this short audit is retained
to explain why no PR test was skipped on the basis of its title alone:

[PR #129261](https://github.com/microsoft/vscode/pull/129261), merged July 2021,
head `9080c9c90536032a5dfe47ef6dcc22f8eabf6e41`:

- problem: Default contributed profiles were not consistently used for editor-targeted terminal creation.
- similarity: The change routes contributed-profile creation through TerminalService.
- difference: It fixes profile/target selection, not acknowledgement of asynchronous instance creation.
- verdict: not same bug (historical creation-route change, not a claimed focus-race fix).

[PR #309141](https://github.com/microsoft/vscode/pull/309141), open,
head `07cd03c37e34c369f1ab472e0e823c5799ee9564`:

- problem: Profile-provider registration wraps provider and extension metadata together unnecessarily.
- similarity: Its refactor touches the same extension-host profile RPC.
- difference: It reorganizes lookup maps without claiming to await terminal creation or select its identity.
- verdict: not same bug (data-structure cleanup).

[PR #334100](https://github.com/microsoft/vscode/pull/334100), merged,
head `2f03f2e7c12340a812966ca10f19a818d39667cb`:

- problem: Disposing a profile-provider registration removes the wrong map key and retains the provider.
- similarity: The leaked callback is a contributed-terminal profile provider.
- difference: Our live-provider regression does not dispose or re-register its provider.
- verdict: not same bug (registration-disposal leak).

No reviewed PR claims to fix the demonstrated missing creation acknowledgement
and previous-terminal selection. These excluded PRs were not tested as fixes;
the exact historical focus commits remain included in the failing baseline.
Independent baseline GUI confirmation and automated GUI regression coverage
remain required before accepting a new fix. The separate hint PR gate above
remains pending and is not waived by this result.
