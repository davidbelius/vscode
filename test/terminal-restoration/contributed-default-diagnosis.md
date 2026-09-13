# Vibe coded diagnosis of an apparent VS Code restoration bug

September13,2026. Diagnosis branch is based on current Insiders integration
e2db3a2bc771fab9264e42e8dac669369c65b6fb. Independent raw regression branch
test/contributed-default-terminal-restoration-current is retained separately.
No production fix or diagnostic instrumentation is included here.

## Demonstrated boundary

The source regression runs the real TerminalProfileService with a registered
contributed default and an existing-process attachment. Both ordinary and
findRevivedId attachments incorrectly resolve to that default. Empty launch
configuration correctly resolves to the default. Transpile passed; the one
test failed, preserving the actual output under contributed-default-source-
red-20260913-r1 in workspace evidence. Windows raw-production GUI confirms
renamed panel replacement after Reload with the minimal public Bash provider;
local GUI control passes. No Terminal Sessions is involved in those tests.

## Cause traced in source

1. TerminalService._recreateTerminalGroup passes config containing only
   attachPersistentProcess to createTerminal for each saved panel process.
2. createTerminal converts that config and calls _getContributedProfile,
   which delegates to getContributedDefaultProfile.
3. The profile service excludes explicit executables and extension-host
   recursion, but not attachment targets. An attachment therefore looks like
   a request for the default when a matching contribution is available.
4. createTerminal chooses createContributedTerminalProfile and passes icon,
   color, location, cwd and titleTemplate, but not attachPersistentProcess.
   It returns the newly created provider terminal rather than attaching the
   original process. This explains both the fresh provider name and shell.
5. TerminalEditorService.reviveInput instead calls the instance service
   directly with the attachment, bypassing this profile selection. That
   explains the panel/editor asymmetry observed in the full freestyle.

The defective guard is identical on raw1512 and integratione2db. The existing
source RED therefore does not require any of our other fixes. Local/remote
profile availability or startup ordering may determine whether the wrong
branch is taken; the precise reason for the local GUI control's pass is not
established and must not be claimed as diagnosed. The unconditional invariant
is that a default for new terminals must not replace a specified attachment.

## Second upstream gate

GitHub API search on September13,21:22UTC for attachPersistentProcess and
getContributedDefaultProfile in microsoft/vscode, following the first search
documented on the regression branch. No matching claimed fix found.

PR311075 (merged head9e685928079fe4708b9def689c00ae2232e8676f) introduces
programmatic defaults for new terminals; actual diff retains this same guard
and does not claim to repair restoration. PR210799's embedder bypass was
already reviewed at gate1. Neither is a candidate fix for this reproducer.

PR312482 (open head1ac34e230de24df25680f2fa88a138a5815c501f) proposes a new
opt-in daemon-backed Stateful Terminal command; its stated restoration path
requires daemonId. Our existing Bash provider is not daemon-backed, so this
does not claim to repair our existing contributed-default attachment path.
No competing PR test is indicated by these findings. Links:

- https://github.com/microsoft/vscode/pull/311075
- https://github.com/microsoft/vscode/pull/210799
- https://github.com/microsoft/vscode/pull/312482

## Fix direction, not implemented on this branch

Exclude attachPersistentProcess from contributed-default resolution, ahead
of both configured and programmatic defaults. Keep new-terminal selection
unchanged. Validate the independent source regression and both enabled GUI
lanes, then combined Insiders tests before any Stable backport. A source
GREEN alone is not a packaged GUI acceptance.
