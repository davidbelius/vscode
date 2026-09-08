# Vibe coded GUI coverage improvement — native persistent-profile menu

Audit date: 2026-09-08. The existing named panel and "exact GUI" extension
cases used the extension's Command Palette creation command. That did not
prove the user's distinct `+ → Persistent Session` creation path.

The comprehensive matrix now includes
`terminal-sessions-profile-panel-restarts`. It seeds one panel terminal via
the palette so merely opening an empty panel does not implicitly create an
unrelated shell. It creates two more through the actual native profile
dropdown and its exact `Persistent Session` item, using OS mouse input.
Screenshots and visible menu text record that selection.

All three terminals are renamed through VS Code's GUI rename prompt to
`profile-panel-1`, `profile-panel-2`, and `profile-panel-3`. The case requires
exact visible panel counts, exact names, and exactly one client on each
original tmux session initially, after Reload Window (new renderer generation
verified by the shared readiness gate), and after native GUI close/reopen.
No command-service calls, DOM clicks, or state mutation substitute for GUI
input. The palette-based cases remain separately present.

Three failure-injection helper checks verify the two native mouse clicks,
missing-dropdown refusal and missing-menu-item refusal. They pass on
ArchSurface and in the workspace. The first workspace attempt at 00:29:41 UTC
could not run because this container lacked jq; jq was installed only inside
the container, then the checks passed. Conservatively retain this as one
tooling qualification failure, not a product defect; the two deliberate
missing-control cases are expected injections and not failed workflow runs.

This is new coverage, not yet a GUI pass. Qualify the case on both enabled
lanes, then include it in fresh full Insiders and Stable matrices (28 cases,
up from 27). Linux → Remote SSH remains SKIPPED (user-disabled).
Fresh Windows freestyle must still explore additional actions rather than
only repeating this case, including the configured default profile's plain
`+` behavior. The user's personal profile is not modified.

