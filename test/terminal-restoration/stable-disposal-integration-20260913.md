# Vibe-coded integration of apparent VS Code terminal-restoration fixes

Candidate only; no full Stable acceptance or personal handoff yet.

Canonical branch `stable/integration-terminal-restoration-disposal-current`
starts from previously matrix-tested Stable50faeb0d141850041688e5fc8f8f97bc05938517.
Working tree is `/home/dev/vscode-stable-disposal-integration-work`, owned by
the canonical workspace repository. Independent branches remain unchanged.

It merges the independently validated profile-focus branch260074367b8bc1adbe79d6ca9c65cc39a527f17f,
the resize brancha2237c5431525ed8647b42447bd2b90e4049f26f, and the upstream
disposal-backport branch6ea6fcadb8a25cb12238ae72395a01b67040cf9a (runtimec107).
Combined runtime is63bb58a8cd6ee2fe607d3b282a523fb296f7390d.

Insiders expanded35-check matrices passed before this combination was created.
Independent Stable disposal raw/fixed GUI controls now reproduce RED/GREEN in
both enabled lanes; see `pseudoterminal-disposal-gui.md`. Profile and resize
independent Stable gates are retained separately. Linux→SSH remains user-disabled.

Merge resolutions preserve the union of required test imports. The overlapping
custom-terminal creation callback retains the profile acknowledgement promise
and returned numeric identity, while invoking the upstream listener-registration
method without the obsolete disposable-array assignment. This callback matches
the already-tested Insiders e2db integration; it is not a new independent fix.
No regression assertions were removed. `git diff --check` passed after resolution.

Source gate passed September13 16:31:09UTC: exact canonical source validation,
typecheck, layer check, transpilation, 1259 Electron regressions passing with
15 pending, 11 storage regressions, and 6 terminal API regressions. Parent
reviewed original stage exits and logs in
`evidence/source-stable-disposal-integration-20260913-r1/`. This is not GUI
acceptance. Linux desktop packaging passed at16:36:50UTC, and the matching
server package passed at16:41:26UTC. The server is installed in a fresh isolated
directory with verified matching server-main/ptyHostMain bytes and the pinned
native-first extension; see the installation evidence note for the recorded
helper-invocation deviation and checks. No personal installation was changed.

The Windows archive is a full canonical export of63bb, SHA256
`57ca52253e876ec55d9fb93b3e418c18abff6e08e2abaf9bed0918c686461e52`.
All44 core files changed from the qualified c107 cache were attested against
canonical Git-archive bytes. Build/extensions/remote/root dependency metadata
is unchanged; source staging must still validate all core files before reuse.
The archive and pinned source manifest were copied to the Windows Downloads
directory. Windows cache copy passed; clean staging verified10400 core files
and all44 changed-file hashes. TERRA057 is building that exact source using the
pinned shared builder. Windows build completed Ready0 (observed17:10:12UTC),
and compatibility qualification passed17:12:34UTC. Runtime hashes remained
unchanged: main.js e4cab905… and workbench9d26ce75…; configured product9953d710….

Combined local focused GUI passed17:17:26UTC, including its own preflight,
smoke, separate cursor case, profile/disposal cases and cleanup. Native-only
preflight explicitly omitted Terminal Sessions. Parent inspected original
1440×900 cursor/profile/disposal screenshots and corresponding observations:
cursor44→44; profile2 selected with terminal input focus; both closed custom
terminals have zero write/close/dimensions/name listeners. Disposal final PNG
SHA25671e1d8a93cdaa4a5523fc447a27a1f5d9c28c4cfc0b04cf16a970fcc5d851fad;
profile final PNG b1a5d0558a42c31b717ad6c49a07d38836e064e39e57a85b0cc961ce24ec480e.
Originals are in `evidence/integration-disposal-stable-local-focused-20260913-r1`.
TERRA060 now owns the full local35-check matrix. Focused passes do not replace
either full acceptance lane.

Pending: Windows focused integration checks, full35 matrices
in local and Windows→SSH, fresh Windows freestyle, and only then personal handoff.
