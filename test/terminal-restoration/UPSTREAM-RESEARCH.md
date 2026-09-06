# Hidden tmux client: regression-stage upstream research

Search date: 2026-09-06.

The current-production-source Linux local and Remote SSH controls pass.
The accepted patch integration, rebased onto the same upstream commit, fails
the native Remote SSH regression. This is evidence of a downstream regression;
do not describe the observed integration failure as red on unmodified upstream.
Windows current-upstream validation is still pending its build.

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
