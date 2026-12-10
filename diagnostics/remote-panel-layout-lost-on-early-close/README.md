# Remote panel layout lost on early close

Linux direct Remote, Insiders be55. The failing mixed-named-split case was observed on 5e797b12204 with the Row 1 custom-name fix included. This diagnosis branch is based on upstream be55.

Both panel names and the split were visible before close. In the traced reproduction the client sent an empty panel layout during reattachment and then requested serialization of zero terminal IDs at shutdown. The server still held all three revived terminals. After close the workspace database contained an empty buffer state. On reopen the server returned an empty layout and the panel showed one bash pane. The editor kept its title.

The original failure was on close/reopen 2. The logging-only reproduction failed on close/reopen 3. The preceding cycle restored both panes. The dependency is on completing the startup-revival-provenance layout suite in Linux direct Remote. These observations do not establish a dependency between product patches.

The original and replay directories contain the saved comparisons and event streams. replay/after-close-3.json captures workspace storage before reopen. replay/end-of-test.json includes the subsequent server lookup. The originalResult path in replay/diagnosis.json refers to the testing workspace. The identical original result is included here as original/result.json.

## Preliminary four-terminal shutdown regression on Insiders be55

Run the Electron unit runner for `vs/workbench/contrib/terminal/test/browser/terminalService.test` with `--grep 'fresh-pinned-asymmetric remote close'`. The test closes through TerminalService and reopens a RemoteTerminalBackend from the storage available at close. A stub remote host serializes both split panel terminals and both editor terminals before delaying its reply. The regression asks whether all four named PTYs can be revived.

The 50 ms control passes. At 2500 ms the host receives all four IDs and the reopen assertion fails with an empty revived list. The same pair of results was observed with the terminal service, group and backend from integration revision `176e4241fbc`. This preliminary expectation leaves the shutdown policy open for investigation.

The original Linux Remote failure was the second close/reopen in the fresh-pinned-asymmetric case. It lost both named editors and showed one bash in place of the split. The original run lacks snapshot timing. The injected delay reproduces its symptom and does not establish what delayed the original run. The testing repository holds the live control, delayed comparison and shutdown traces under `evidence/startup-provenance-row1.609het/be55/linux-direct-176e-full/shutdown-diagnosis/`.
