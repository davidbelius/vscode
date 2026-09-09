# Cursor/tab-list resize: regression-stage upstream research

Later diagnosis and the second research gate are recorded in
`cursor-tab-list-diagnosis-20260909.md`: a shell-only UTF-8 reduction identifies
the Readline invisible-prompt-run bug; exact upstream dependency head/base
controls now give GREEN/RED. The symptom-only comparisons below are preserved
as the earlier research stage, not a competing current root-cause claim.

Search date: September9,2026, after the isolated native Windows GUI regression
was RED (column44→36) and the identical local control passed (44→44).
No Terminal Sessions, tmux, test-extension activation, typing or reload is
required. Direct sash resizes were a passing manual control. Cause remains
undiagnosed; this search does not establish a shared mechanism by itself.

## Strongest candidate: PR334344

[Fix RemotePty.resize dropping the last resize of an A-B-A sequence](https://github.com/microsoft/vscode/pull/334344)
is open and unmerged. Exact head `6343813675e20b24d447862b194e308e78041343`,
base `4e7455b0774a04e794f6316c0ae76071c71e18ed` were read from the GitHub API.
The fetched PR ref matches that head. Its source line is Insiders1.137.0,
not our1.138.0 control, and its dependency locks differ.

The author attributes remote-only terminal sizing errors to deduplication
against dimensions updated one microtask too late, and moves that assignment
before the asynchronous barrier. The patch includes two RemotePty tests.
The PR body explicitly says its tests were not run by the author.

problem: Revealing a hidden maximized remote terminal can leave its backend at the smaller restored dimensions.
similarity: Our regression also changes terminal geometry during a GUI transition and passes locally but fails remotely.
difference: Our trigger is revealing the terminal list through native +, with horizontal cursor drift rather than a maximized-panel height mismatch.
verdict: not same bug (identity not established; the exact PR head leaves our cursor regression failing).

Action: test the exact PR head and its base with our GUI regression before
designing a competing fix; no pass or root-cause claim yet. Its linked reports
[#325743](https://github.com/microsoft/vscode/issues/325743) and
[#239310](https://github.com/microsoft/vscode/issues/239310) describe the same
maximized-panel symptom; do not duplicate them as independent matches here.

Head local GUI control PASS02:26:04UTC, using the unchanged regression SHA
e0518419495ad056d94094fdfa67070f64e8de15931c691c2e2bc57ace31460b and exact
source6343813675e/package1.137.0. Own4-cycle GUI smoke passed first. Cursor44→44,
same scale, prompt fits; original screenshot8107770cb23a463090d389afb44f6a55
shows the cursor after the full prompt, SHA256
d96024dc925810c6afcaf2f298978eb43c7f427b78132bede0c4e7811c22fb73.
Evidence: `evidence/native-cursor-tab-list-pr334344-local-20260909-r1`.
This is only the local control, where raw1.138 also passed. The separate build-memory/output harness
repair is documented in `harness-repair-cycle-20260909-0210.md`.

Head Windows → RemoteSSH GUI **RED03:03:29UTC**, unchanged regression SHA
e0518419495ad056d94094fdfa67070f64e8de15931c691c2e2bc57ace31460b.
Exact634 head desktop1.137 and separately installed matching server; native
operator r2's own4-cycle GUI smoke passed first. Cursor44→36 with an unchanged,
fitting prompt and identical display scale. Original physical screen capture
`operator-ec15c756bc1149d299f785e28bcc1ef2-capture-os.png` was inspected and
shows the cursor inside `workspace`, SHA256
3598b478ae029a39db18171cc89cc6bd3fb3ab8b8a6c8b4fbd5d2187ce339a73.
Evidence: `evidence/native-cursor-tab-list-pr334344-windows-20260909-r2`.
The exact PR head therefore does **not** satisfy our regression. This does not
negate its proposed fix for the separate maximized-panel report. The earlier
r1 foreground failure was harness-only,
never a cursor-test result; see `harness-background-console-20260909.md`.

Base local GUI **PASS03:07:20UTC**, exact4e7455b0774/package1.137.0 and the same
unchanged regression. Own4-cycle smoke passed; cursor44→44, same scale and
fitting prompt. Original final capture3c5cef7da0f6438abd31be1d83b8fd47 inspected,
SHA256c33fd63b180b10f07168e552ad8307f0b7546c5405eb765406848a7b6febe339;
the cursor is after the complete prompt. Evidence:
`evidence/native-cursor-tab-list-pr334344-base-local-20260909-r2`.
Base local r1 stopped at the disk preflight before any GUI; it is not a control
result. Both exact source archives and separate server/package identities are
retained. Head and base dependencies/build/extension sources are identical;
base staging removes the head-added test file instead of leaving it behind.

Base Windows → RemoteSSH **RED03:25:22UTC**, exact4e7455b0774/1.137.0 and
matching separately installed server. Own4-cycle GUI smoke passed first.
Unchanged regression again gives44→36, same scale, fitting unchanged prompt.
Original physical captureafbe735315bb4024bb6779aaaf87f788 inspected: cursor
inside `workspace`. SHA256
3598b478ae029a39db18171cc89cc6bd3fb3ab8b8a6c8b4fbd5d2187ce339a73.
These pixels match the head result; this is a separate native capture receipt,
PID27504/creation134333978507016969 at03:25:21, not reuse of its image.
Evidence: `evidence/native-cursor-tab-list-pr334344-base-windows-20260909-r1`.
Finish03:26:06 and final cleanup03:26:13 succeeded; controller2409547 and
operator2412031 gone. The complete comparison is:

| Exact source | Local | Windows→RemoteSSH |
| --- | --- | --- |
| Raw1.138 production controlf7de0d02 | PASS44→44 | RED44→36 |
| PR base4e7455b0774 (1.137.0) | PASS44→44 | RED44→36 |
| PR head6343813675e (1.137.0) | PASS44→44 | RED44→36 |

The regression-stage candidate-PR check is complete. Do not adopt this PR as
the cursor fix. Proceed to the dedicated diagnosis branch, establish the cause,
then repeat upstream research before implementing our own independent fix.

## Secondary resize candidate: PR334532 / issue329946

[PR334532](https://github.com/microsoft/vscode/pull/334532) is open/unmerged,
head `211fad5ab89c0b02b0b25272e0a3c59119c6a696`, base
`fc0a9e94576224c89cc08d390b38ab760a261f1f`. It replaces closed, unmerged
PR330040, whose original fork disappeared. The author proposes dropping
redundant resizes and lengthening horizontal resize debounce, with explicit
limitations for narrow/colored prompts. It is NOT tested with our regression.

problem: [Issue329946](https://github.com/microsoft/vscode/issues/329946) reports new prompt lines appearing repeatedly while resizing the terminal panel.
similarity: Both involve prompt/cursor state after terminal geometry changes.
difference: Our unchanged single-line prompt still fits and does not duplicate; direct sash drags were a passing control.
verdict: not same bug (keep as a secondary candidate only if diagnosis implicates resize ordering/debounce).

## One historical near-match: issue88949

[Splitting the terminal then closing changes cursor position](https://github.com/microsoft/vscode/issues/88949)
was closed with an upstream Windows Terminal referral, not a documented
VS Code fix.

problem: A Windows terminal cursor moves incorrectly after long output, splitting, and closing the split.
similarity: Creating another terminal changes layout and is followed by an incorrect cursor position.
difference: That report requires long output and a local Windows console path; ours uses a fresh Linux bash through SSH without a split or long output.
verdict: not same bug (the documented console path and trigger differ).

## Scope and exclusions

Used web search and primary GitHub API search, then read full bodies and relevant
comments/PR diffs. Queries included `repo:microsoft/vscode is:issue terminal cursor
"second"` (236 results, first15 titles), `terminal cursor tabs` (191,first15),
`is:pr terminal cursor resize` (all14), `is:pr terminal resize hidden` (all21),
`cursor in:title label:terminal` (110,first30), and terminal/cursor/tabs in issue
bodies (37,first30). The xterm.js `is:issue cursor reflow` query returned36
results; first15 titles were reviewed and5295/6130 bodies inspected.

Excluded vague cursor report160887 (missing reproduction, later shell-integration
question), xterm5295 (cursor-line wrapping/unwrapping), and6130 (truncated
wrapped content) as insufficient matches for a fitting, unchanged one-line
prompt. Earlier hint286080/PR286392 and zoom/DPR PR309165 remain documented in
the contributed-profile search; the current reduction has no visible hint
overlay and unchanged scale, so those symptoms alone cannot identify its cause.
Do not collect more generic cursor, IME or font reports without causal relevance.

The second required research gate remains after diagnosis. No own production
fix has been implemented. PR334344 is rejected for this regression on tested
head/base evidence; PR334532 remains a secondary, untested candidate whose
relevance must be decided from the actual diagnosis.
