# Vibe-coded diagnosis of apparent contributed-terminal profile selection bug

Diagnosis branch: `diagnose/contributed-terminal-profile-focus-current`, based
on current Insiders integrationf884968bbeeffc1c7bc850ff14c5b2d1a0393ce7.
The independent upstream RED remains on its separate test branch; diagnosis
changes must not be merged as a production fix.

## Proven observations and ordering under investigation

The minimal ordinary-bash profile reproduces the GUI symptom without Terminal
Sessions or tmux. An independent source test on unmodified upstream production
code proves `$createContributedProfileTerminal` resolves while `$createTerminal`
is still pending. The diagnosis variant records that same sequence explicitly
in the assertion payload; its real execution is pending.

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
`extensions/ms-vscode.js-debug/src/extension.js` shows its contributed provider
uses subclass DE of Ko. DE returns profile options but also waits for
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
After executing the diagnosis ordering check, repeat issue/PR searches using
the missing nested creation acknowledgement and named code paths. Test any
claiming PR before implementing our own fix. No production fix on this branch.
