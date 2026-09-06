# Vibe-coded diagnosis of an apparent VS Code startup-close editor loss

This logging-only branch is based on Insiders integration
`2e6e8d3254163d76dc06ec1b2e00c3c2143cc6b2`. It is not an independent fix and must
not be merged into production integration branches.

The isolated GUI regression on branch `test/terminal-reload-close-during-startup`
fails on both unmodified Insiders and this integration on Windows Remote SSH:
start with a saved workspace file, create three native tmux-backed terminals,
move the third into the editor area, Reload Window, close the new renderer via
native Alt+F4 before restoration settles, observe normal desktop exit, and
reopen. Two panel terminals return; the editor terminal is missing. Terminal
Sessions is explicitly disabled. No Save Workspace As operation is required.

Logging at `TerminalInputSerializer.canSerialize` records only instance/process
identifiers, persistence eligibility, attach-target identity and disposal.
Deserialization and `EditorPart.saveState` also record their control state.
No environment values or launch arguments are logged. The logging changes no
restoration logic.

Hypothesis to verify: `TerminalProcessManager.persistentProcessId` and
`shouldPersist` depend on `_process`, which is not assigned until asynchronous
backend/environment/attachment calls finish. Shutdown may then treat an
already-deserialized terminal editor as nonserializable and omit it from the
saved group. Alternatives include saving an empty grid before deserialization
or disposal removing the input. Runtime trace evidence must distinguish these
before selecting a fix.

Regression-stage upstream search found no PR claiming this exact fix. Repeat
the search with the proven code path after diagnosis, and test any credible
candidate PR before creating an independent implementation branch.
