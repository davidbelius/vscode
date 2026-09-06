# Hidden tmux client: regression-stage upstream research

Search date: 2026-09-06.

The current-production-source Linux local and Remote SSH controls pass.
The accepted patch integration, rebased onto the same upstream commit, fails
the native Remote SSH regression. This is evidence of a downstream regression;
do not describe the observed integration failure as red on unmodified upstream.
Current-upstream GUI validation now passes in all three settings, including
Windows Remote SSH. The same three-setting focused GUI gate also passes on
the candidate integration with the independent fix; comprehensive stress
and Stable/freestyle gates remain pending.

Search scope: microsoft/vscode issues and PRs for terminal revival, duplicate
attachments, tmux multiple clients after reload, revived identity, and
"Could not find pty" reconnect failures. Queries included:

- `site:github.com/microsoft/vscode "terminal" "revived" "attach" "duplicate"`
- `site:github.com/microsoft/vscode "tmux" "multiple clients" reload`
- `site:github.com/microsoft/vscode "Could not find pty" "reconnect"`
- `site:github.com/microsoft/vscode/pull terminal "revived" "identity"`
- `site:github.com/microsoft/vscode/issues terminal "tmux" "duplicate" reload`

No credible PR claiming to solve this demonstrated downstream regression was
found in this search. No candidate PR was therefore available to test at this
gate. Repeat the search after diagnosis with the actual mechanism.

## [microsoft/vscode#210792](https://github.com/microsoft/vscode/issues/210792)

problem: A Windows-to-Remote-SSH setup repeatedly reports missing PTYs while experiencing remote-extension problems.

similarity: Our failing restoration also logs "Could not find pty on pty host".

difference: The report predates our patches and does not establish an invisible extra tmux client after native terminal relocation and reload.

verdict: not same bug (shared error message, not evidence of this downstream regression).

Other search results concerned unrelated tmux selection or intentional
multi-client usage and are omitted rather than presented as close matches.

## Mechanism-stage search (2026-09-06)

The first logging-only diagnosis disproves the fallback hypothesis: remote
attachment succeeds, but `reviveTerminalProcesses` creates a new process first.
The original tmux client remains alive. The second diagnostic run confirmed
that the saved process ID, OS PID, workspace and nonce all match that live PTY.

Searched GitHub's issues/PR API as well as web search for
`repo:microsoft/vscode reviveTerminalProcesses`,
`repo:microsoft/vscode is:pr terminal revive duplicate`, and
`repo:microsoft/vscode tmux duplicate reload`.

The reviewed PRs do not claim to solve this normal shell-PTY duplication:
[187078](https://github.com/microsoft/vscode/pull/187078) and
[189683](https://github.com/microsoft/vscode/pull/189683) concern remote RPC
argument forwarding; [311786](https://github.com/microsoft/vscode/pull/311786)
and [331908](https://github.com/microsoft/vscode/pull/331908) concern agent-host
terminal ownership, not `PtyService` shell-process revival. No credible
candidate PR for this demonstrated mechanism was found. These were screened
out by scope, not tested or claimed ineffective against our regression.

### [microsoft/vscode#221884](https://github.com/microsoft/vscode/issues/221884)

problem: A serve-web client loses terminals after connection loss while shell processes accumulate on the server.

similarity: Processes survive without corresponding visible terminal tabs.

difference: That report involves serve-web reconnects and timeouts, whereas our patch integration creates a new PTY during a successful Remote SSH reload.

verdict: not same bug (similar process leak symptom, no evidence of our diagnosed revival path).

Reviewed its comments and timeline: it was closed after reported improvement
in 1.97, with a later comment still discussing serve-web reconnection limits;
no fixing PR for our mechanism is linked there.
