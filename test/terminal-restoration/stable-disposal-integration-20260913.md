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

Pending: exact combined source compilation/layer/regression checks, Linuxdesktop
and matchingserver/Windows packages, focused integration checks, full35 matrices
in local and Windows→SSH, fresh Windows freestyle, and only then personal handoff.
