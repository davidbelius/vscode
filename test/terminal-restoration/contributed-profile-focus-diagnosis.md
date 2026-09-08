# Vibe-coded diagnosis of apparent contributed-terminal profile selection bug

Diagnosis branch: `diagnose/contributed-terminal-profile-focus-current`, based
on current Insiders integrationf884968bbeeffc1c7bc850ff14c5b2d1a0393ce7.
The independent upstream RED remains on its separate test branch; diagnosis
changes must not be merged as a production fix.

## Proven observations and ordering under investigation

The minimal ordinary-bash profile reproduces the GUI symptom without Terminal
Sessions or tmux. An independent source test on unmodified upstream production
code proves `$createContributedProfileTerminal` resolves while `$createTerminal`
is still pending. The diagnostic run completed at 20:52:14 UTC on September 8:
`~/source-contributed-profile-focus-diagnosis-20260908-r1`, tested commit
7ae9e9ee658753855fed688b5bb306a1c26af373. Its assertion recorded:

```text
main-thread creation requested
profile caller can select and focus
main-thread terminal created
```

The expected order puts terminal creation before the caller can select/focus.
This was exactly one intentional assertion failure, with three API controls,
1,256 other Electron tests and the separate storage suite passing (15 existing
pending tests). Compilation, layering and transpilation passed. The controller
and final child were verified gone; this is product diagnosis evidence, not a
harness failure. Complete logs are copied to the workspace evidence directory
with the same run name.

Source inspection identifies the chain:

1. TerminalService awaits its contributed provider's creation RPC.
2. MainThreadTerminalService forwards to `$createContributedProfileTerminal`.
3. ExtHostTerminalService awaits the provider's profile options, then invokes
   `createTerminalFromOptions`, whose synchronous public return is a Terminal.
4. Both Node and Worker implementations start `ExtHostTerminal.create` without
   awaiting it. That method does await the main thread's `$createTerminal` RPC,
   but its promise is not joined to the outer profile-creation RPC.
5. TerminalService continues by selecting the last instance currently in its
   group service, then focusing that active instance. If the new one has not
   been registered yet, this is the previous terminal. The GUI observation
   (creating#2 selects#1) matches this ordering.

This is not a request to make the public synchronous createTerminal API async.
Diagnosis must determine the proper internal acknowledgement/identity boundary,
including custom PTY, editor-targeted and concurrent profile creations, before
the independent fix. Merely guarding focusWhenReady or focusing the last array
entry later is not yet a complete ownership/selection design.

## Why the JavaScript Debug Terminal control passed

Read-only inspection of the exact installed server extension
`extensions/ms-vscode.js-debug/src/extension.js`
(SHA256 `8b5ab35499164b5685150697c11d669baefc0e8454cbfeebb033eb3e9f9a8f10`)
shows its contributed provider uses subclass DE of Ko. DE returns profile options but also waits for
`window.onDidOpenTerminal`; Ko.launchProgram awaits that terminal and calls
`terminal.show()` itself. Thus this provider has an additional post-open focus
action that the minimal provider and Terminal Sessions profile do not have.
That explains why its passing GUI control does not disprove the missing
profile-RPC acknowledgement. This conclusion comes from the installed bundle,
not from assuming all contributed profiles share identical extension logic.

The separate initial-hint overlap is still unresolved. It appears after the
old terminal narrows; no hint fix or causal equivalence to the historical zsh
reports is claimed.

## Research gates

See contributed-profile-focus-upstream-search-20260908.md for the completed
regression-stage search. Issue#125125's two focus/selection commits are already
ancestors of our upstream base and the source assertion remains RED.
The diagnosis-stage search is now recorded in that same research document.
No PR claiming to fix this acknowledgement/selection failure was found in the
reviewed results. The hint PR remains a separate pending gate. No production
fix on this branch.
