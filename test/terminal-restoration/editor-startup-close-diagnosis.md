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

## Runtime confirmation

Windows Remote SSH r3 (2026-09-06), desktop logging commit603419, reproduces
the missing editor after normal close. The trace proves the pending-attachment
hypothesis rather than premature disposal or failure to deserialize:

- At1788702049165ms, deserialization sees savedId7, instance1, shouldPersistfalse.
- At1788702050640ms and1788702050956ms, saveState has a nonempty grid and a
  previous saved grid, but canSerialize sees no persistentProcessId,
  shouldPersistfalse, attachId7, and isDisposedfalse.
- After normal desktop exit and reopen, the editor group is empty.

`EditorGroupModel.serialize` omits an input when its serializer rejects it.
The synchronous revived editor therefore overwrites its own durable entry
while `TerminalProcessManager.createProcess` still awaits backend/environment
resolution and remote attachment. Its two process-derived getters cannot
distinguish this pending restoration from a terminal that must not persist.

Workspace evidence:
`vscode-terminal-editor-restoration-issue/evidence/editor-startup-close-diagnosis-r3/`
contains GUI screenshots, the read-only console event trace, logs and database
copies. The diagnostic server has the unchanged integration backend bytes and
matching diagnostic commit metadata; it is not a new server implementation.

## Diagnosis-stage upstream research (2026-09-06)

GitHub REST title/body searches: TerminalInputSerializer; canSerialize plus
terminal; terminal editor plus restoration; terminal serialize PRs; terminal
editor shutdown titles. Exact serializer searches returned zero matches.
Reviewed all42 PR titles from the broader terminal-serialize query, narrowing
to the relevant editor-lifetime fix rather than unrelated chat/agent results.

### [PR #168887](https://github.com/microsoft/vscode/pull/168887)

- problem: TerminalService shutdown disposed editor terminals before their editor inputs were serialized.
- similarity: Both lose editor terminals because serialization sees no usable process identity during shutdown.
- difference: This PR delays disposal of an attached instance; our trace proves the input is not disposed and its initial remote attachment has not completed.
- verdict: not same bug (related serialization eligibility failure, different lifecycle interval).

Head: c6f154e1b0788e72257b7da880a2fc83f4d0a3fe; merged as
cb1113ac32862559fde2b724f2eff8d1ba5991d5 in2022. The merge is an ancestor of
our red unmodified Insiders1512 base, and the delayed-disposal implementation
is still present in TerminalEditorInput. No current PR was found claiming to
cover pending initial attachment, so there is no credible untested candidate
PR to apply before implementing this specific fix. PR151852 was also inspected
as historical context; it does not claim the rapid-reload/initial-attach fix.
