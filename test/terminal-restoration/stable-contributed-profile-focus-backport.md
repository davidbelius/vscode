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
returns the disposable instead of storing it internally. The custom-PTY test
uses Stable's actual start/process-exit/renderer-close lifecycle to clean up.
The unrelated upstream Pseudoterminal disposal refactor is not imported.
All acknowledgement, authoritative identity, concurrency, editor/panel focus
and creation-error assertions are retained. Stable source/focused packaged GUI
acceptance is still pending; this branch is not a release or personal install.
