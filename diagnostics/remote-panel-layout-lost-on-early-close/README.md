# Remote panel layout lost on early close

Linux direct Remote, Insiders be55. The failing mixed-named-split case was observed on 5e797b12204 with the Row 1 custom-name fix included. This diagnosis branch is based on upstream be55.

Both panel names and the split were visible before close. In the traced reproduction the client sent an empty panel layout during reattachment and then requested serialization of zero terminal IDs at shutdown. The server still held all three revived terminals. After close the workspace database contained an empty buffer state. On reopen the server returned an empty layout and the panel showed one bash pane. The editor kept its title.

The original failure was on close/reopen 2. The logging-only reproduction failed on close/reopen 3. The preceding cycle restored both panes. The dependency is on completing the startup-revival-provenance layout suite in Linux direct Remote. These observations do not establish a dependency between product patches.

The original and replay directories contain the saved comparisons and event streams. replay/after-close-3.json captures workspace storage before reopen. replay/end-of-test.json includes the subsequent server lookup. The originalResult path in replay/diagnosis.json refers to the testing workspace. The identical original result is included here as original/result.json.
