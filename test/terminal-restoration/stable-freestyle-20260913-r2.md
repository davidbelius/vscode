# Windows freestyle r2: panel replaced after reload

Started2026-09-13 20:31UTC, controller105367, actor107891/start79516393.
Runtime63bb58a8cd6ee2fe607d3b282a523fb296f7390d, matching server,
native-first Terminal Sessions0.22.2, candidate manifest e6173c37.
Own preflight and smoke passed; corrected frozen palette helper ec5d6fa.
No personal profile modified. Linux→SSH remains user-disabled.

## Observed GUI sequence

-20:33 Select Default Profile, type Persistent Session, select exact row.
-20:34 View Toggle Terminal creates workspace#1; typed identity shows
  handofftest-0e04a06e-1, pane%2305, shell109432, one client.
-20:36 Native Rename→shared-name; click native Split Terminal button.
  New split workspace#2, both split rows visible.
-20:37 Rename second split→shared-name (deliberate duplicate display names).
  Type tmux identity command, Enter, then Move Terminal into Editor Area.
-20:38 Original capture fc2e9ad0e50f4af3a8e3c9d020e155a9 shows one editor and
  one panel named shared-name. Earlier second-shell command output is absent;
  tmux capture-pane also lacks it. Cause remains unresolved, not silently passed.
-20:39 Second typed identity confirms editor handofftest-0e04a06e-2,
  pane%2306, shell110841, one client; original9921fb87bb7340cda58b3182e087595c.
-20:40:35 Reload Window completes. At20:40:53 original screenshot
  0aa4f6e680b44afbba7dff39d3fff18d shows editor shared-name retained but
  panel workspace#3 with new empty prompt instead of original shared-name.
  Read-only tmux state shows sessions1,2,3 all attached once; new session3
  pane%2307 shell113521. The original panel process survives but is not shown
  in the visible terminal list. Parent inspected original2734×1728 PNG.

## Outcome and next gate

NOT ACCEPTED. Preserve profile, logs, DB and session identities before further
input. Determine VS Code versus Terminal Sessions boundary; create isolated
Insiders regression first, preferably using only a minimal contributed-profile
fixture. Both duplicate names and the default contributed profile are variables,
not established causes. Full close/reopen has not yet been performed in r2.
Full native close completed20:44:56 (f345bd4ec2b2407b99a8e74252e24566),
reopen20:45:31 (83e2e401afad47b08f854f526a840c83). Original capture
02680f24da2b48578e551090f61c4804 shows editor shared-name and new panel
workspace#4, session4/pane%2308/shell117105. Sessions1/3 now detached,
session2 still the same editor shell with one client. The failure recurs on
full reopen, not just Reload Window. Finish52971026abd14102be4107624e3b0702
at20:46:41; controller/actor dead verified20:47. Operator exit0 is cleanup,
not product acceptance. Full run and pre-close DB/log snapshot copied.

No new product fix count is assigned until diagnosis distinguishes recurrence
from a genuinely distinct defect. No packaging/personal activation authorized
by the prior green inner matrices alone.

Evidence root: evidence/stable-disposal-freestyle-windows-20260913-r2.
Remote run: /home/vscode-patch-agent/stable-disposal-freestyle-windows-20260913-r2.

Original screenshot SHA256s, parent inspected2734×1728:

- Reload0aa4f6e:1eaa205c1e6d49e1d360dcc6f95209f085d16d7a3fc589582d80ac9a251a43a6.
- Full reopen02680f24:572f0a2e591960cf6766eb6dbbd6e14d5975c1932b21c6aa8cec43f14b0c8e89.

The complete copied run occupies45MiB at this checkpoint. Original pre-close
Windows workspace snapshot is observation-reload-failure/workspaceStorage/
e1c7209c5ff7673e8ec6888a8fa3ac97/state.vscdb. Client traces are under
observation-reload-failure/windows-logs/20260913T223308/terminal.log.
These are private diagnostic artifacts, not a sanitized public-issue bundle.

September13,23:40UTC evidence review of the earlier output anomaly: original
fc2e9 PNG at2734×1728 again shows the full tmux display-message command followed
by a fresh prompt in the editor (pixels roughlyx735–2110,y145–245), without its
expected result. The panel below retains its own previous identity result.
Receipts show typing20:37:55, Enter20:37:58, Move into Editor20:38:05 and
capture20:38:20. Thus the recorded move was seven seconds after Enter, not an
immediate same-input action. Later printf+tmux at20:39:02/05 produced identity.
No pre-move capture of the second command's result or exit status is retained;
this evidence cannot distinguish tmux not emitting it from loss during a move.
Keep this unresolved. In the next available isolated Windows GUI investigation,
observe command result and exit status before moving, then inspect GUI and tmux
history afterward; no new product-fix count or successful freestyle conclusion
follows from the current evidence alone. The live local matrix was not touched.
