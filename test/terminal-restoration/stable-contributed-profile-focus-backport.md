# Vibe-coded Stable backport for an apparent VS Code profile-creation bug

Branch: `stable/fix-contributed-terminal-profile-focus-current`, directly
based on unmodified Stable `08d4889f9ec4a1685d257b9b95de036c8e1ce1e5`.
The separate regression branch is
`test/stable-contributed-terminal-profile-focus-current`, revision
`19aa1c0f0dc47f447fd28f333d39e359572a0f07`.

This faithfully backports the independently tested Insiders fix
`8241f4027d6d00e2f5b7886b8276c24d9fe9160d`. Both full34-check Insiders
integration lanes passed before this branch was created. Original regression,
diagnosis and both upstream issue/PR searches remain in the contributed-profile
documents and separate Insiders branches. No credible solving PR was found.

Stable source RED is established in
`source-stable-profile-focus-red-20260909-r1`, completed September9,08:48:46UTC:
the deliberate main-thread creation block remains in place, but profile
completion is already true (expected false). Typecheck, layers, transpilation,
terminal/storage suites passed first. This is an expected product RED, not a
harness failure. No Terminal Sessions is used by this regression.

The only production adaptation to the tested Insiders implementation retains
Stable's `_terminalProcessDisposables[id]` assignment: its listener setup method
returns the disposable instead of storing it internally. The unrelated upstream
Pseudoterminal disposal refactor is not imported. All acknowledgement,
authoritative identity, concurrency, editor/panel focus and creation-error
assertions are retained.

September 9 fixture qualification: the earlier real process-exit teardown
exposed an independent upstream disposal defect. Its original failure and
separate regression/backport are preserved; it is not bundled into this fix.
After proving the revised teardown RED then GREEN on Insiders, the same
one-shot fixture events and post-assertion data-buffer cleanup were adapted
to Stable, without changing the acknowledgement stimuli or assertions.

The new raw-based test branch `test/stable-contributed-profile-ack-cleanup`
is `5628fd117b9c75f772c8f3deb59d587d4216add8`; the independent fix is now
`260074367b8bc1adbe79d6ca9c65cc39a527f17f`. Their test file is byte-identical
(SHA256 `4aafda7ba294e95ab022e89143b78fcebfe7e92a0e5af60f5d1b4342a6943147`).
TERRA-005 ran both sequentially and the parent reviewed the actual logs:

- Raw control, 12:10:30–12:11:42 UTC: exactly three expected acknowledgement
  failures; 1,187 broad Electron, 10 storage and the two API/registry controls
  passed; 15 upstream pending. No teardown leak or additional failing stage.
- Fixed control, 12:12:34–12:13:47 UTC: all six source stages passed, including
  1,190 broad Electron, 10 storage and 5 API/registry checks; 15 upstream pending.
  Final canonical source identity and scoped cleanup were verified.

Evidence: `evidence/source-stable-profile-ack-cleanup-{red,fix}-20260909-r1/`.
This qualifies the independent source gate only. Matching packaged GUI checks,
combined Stable full matrices, freestyle and personal handoff remain required.

September13 11:16 UTC: matching independent Windows GUI gate now passes in
`stable-profile-independent-focused-windows-20260913-r3` (case11:15:04 UTC).
Parent verified matching2600743 client/server, no Terminal Sessions, exact
regression-bash-1/2 selections and keyboard focus through real native dropdown
actions, original screenshot and cleanup. Failed r1/r2 were retained as H-032
occlusion infrastructure evidence, not discarded product failures. The earlier
local independent GUI pass is retained separately. Combined Stable full matrices,
upstream disposal GUI verification, freestyle and personal handoff remain open.
