# Freestyle observation: profile creation leaves the old terminal active

Status: repeated actual Stable Windows GUI observation, not yet an independent
upstream regression or a diagnosed fix. The fresh freestyle gate is NOT a pass.
Do not replace the personal installation. No production source was changed.

## Exact observed environment

- Stable client/server50faeb0d141850041688e5fc8f8f97bc05938517.
- Native-first Terminal Sessions0.22.2,d126675ff9cf2093199006855fc3106a842f9638.
- Windows11→RemoteSSH, fresh operator root
  `~/stable-verified-backports-freestyle-windows-20260908-r1`.
- Its own4-cycle GUI smoke passed before interactive exploration. The two
  complete32-case Stable matrices had already passed, as had both Insiders
  matrices; those passes do not cover this new active-selection observation.

## Native mouse/keyboard sequence and evidence

All action IDs below refer to the operator receipts and same-ID screenshots
under `operator-state/artifacts`. Copies are in the matching workspace
`evidence/` directory. Original Windows profile remains on the VM.

1. Initial capture7561d76db0ea4b0da17041d12b6437d6 showed an empty terminal
   panel/workspace, Welcome editor, connected RemoteSSH. Existing global
   recent-workspace/session listings were visible; no case terminal existed.
2. Command Palette `View: Toggle Terminal`, action50051f3208d44d5e8e3fdd2e08ab810b,
   created ordinary bash. Capture9907cc4c369a4b23ad2f32fc6b35bb41 showed its
   prompt and ordinary initial Copilot CLI hint.
3. Native dropdown clickbec8bb4b30eb499b8d94f18725962cbe, menu capture
   132c66d47a784190b88a0f2acb41a094, then click0f552f1fdf0a4417bd0b2b27eb59dd49
   selected the exact visible `Persistent Session` profile at19:53:34UTC.
   Captureca3bbfb544ff40999df98bd388a79e54 showed bash still selected and a
   new workspace#1 row. No rename, shell input or restart was sent.
4. No-input capture d7a7c5f89d2d4663b5a383c82f7905fc at19:54:17 and native
   Windows physical-screen capture d675e2d9ac524015a5a411e335be9375 at19:54:21
   retained the same old active tab. Read-only DOM confirmed bash `is-active`,
   workspace#1 inactive, only one visible terminal wrapper. The new tmux
   session `handofftest-085de57f-1`, pane%1909, shell2076149, had one client.
   A read-only Windows workspace SQLite snapshot was preserved under
   `artifacts/profile-created-before-selection` before changing selection.
5. Clicking workspace#1 manually at19:58:21 (712b1708914b41479cdf6425f50353c9)
   selected it normally. Capture9b0aec8e55d145119ea3fe9f975b70ab showed its
   complete prompt; no lost session or simultaneous duplicate was observed.
6. Reopened the native dropdown (2145cb078a8c49559d6ea0665e66fbd7), inspected
   menu7eaee362c1f443dcb8c7992d5004cdd4, then selected `Persistent Session`
   again (65c3cd3bfe874c0f8f9f842c9ffbd393) at19:59:48.
   Capture3c6dc45b49004da68be9831225336e20 and later read-only DOM inspection
   show bash inactive, workspace#1 active, new workspace#2 inactive.
   Session `handofftest-085de57f-2`, pane%1910, shell2079464, also has one
   client. This repeats the wrong active-selection result without a visible
   Copilot hint, separating it from the visual observation below.

## Separate unresolved hint observation

After step3 revealed the tab list and narrowed the old bash terminal, its
initial Copilot CLI hint overlapped the end of the existing prompt. Both
independent capture methods show it. DOM shows one visible xterm surface and
an initial-hint decoration, not two live terminal canvases. Selecting the new
terminal removes the hint from view because that is a different terminal;
this does not prove the old hint was repaired. Do not conflate this visual
observation with missing/duplicated restored terminals or declare it resolved
without a corresponding check. No independent upstream defect number yet.

## Next gates

## Insiders controls and isolated fixture (20:25UTC)

Native operator `~/contributed-profile-focus-insiders-windows-20260908-r1`
used matching Insiders f884968bbeeffc1c7bc850ff14c5b2d1a0393ce7 with
Terminal Sessions disabled. Its own4-cycle smoke passed. Opening ordinary
bash, then choosing the built-in JavaScript Debug Terminal through the native
dropdown selected the NEW terminal correctly (click010e9d1f35a2444b9213c7a57b6f350f,
capture6a8d2eca52ee4a1cb5fb97232296e9c5,20:08:32UTC). This control is PASS,
not an independent reproduction. After clicking the original bash again,
capture35bf984dc6534d9d8ad89632e691699b shows its hint absent; that alone does
not explain the Stable hint-overlap observation. The operator finished with
receipt258d55346a73488f8f2f4d19287c1229 at20:17:39UTC; both controller and child
were verified gone. Artifacts are copied, original profile preserved.

Canonical branch `test/contributed-terminal-profile-focus-current`, commit
641add7e11c, now contains a minimal profile fixture on direct unmodified
Insiders1512d0c4bf14ee644cf3e8617930beae20999e00. It contributes bash and tmux
profiles only; no Terminal Sessions imports, listeners, persistence or focus
calls. It is a reduction fixture, NOT yet a demonstrated RED test. Its VSIX
0.0.1 SHA256 is cd64925f582d525edef5b36988487550753af03b16aeff92a545405bdfaeadba.
The fixture is temporarily installed only in the dedicated f884 test server's
extensions directory. Remove it through that server's CLI after reduction,
before unrelated acceptance runs. The user's installation is unchanged.

Fresh native Windows operator r2 uses the same candidate plus this explicitly
recorded fixture. Require its own smoke and inspect actual profile creation.

## Remaining gates

Preserve this operator's artifacts/state and finish its scoped GUI owner.
Reduce active-selection behavior without Terminal Sessions on current
Insiders, preferably using an existing contributed profile or otherwise a
minimal profile-provider fixture. Create the isolated regression branch in
the canonical workspace VS Code repository, prove RED, run the first upstream
issue/PR research gate, then a separate diagnosis and second research gate.
Do not fix Stable first or treat the guarded optional focus call as evidence
that the newly created instance was selected. The hint observation remains
separately pending. No failed GUI input request occurred in this round.
