# Upstream research: terminal shutdown-layout race

Research on 2026-09-05 found no upstream pull request claiming to guard terminal
layout persistence while asynchronous shutdown persistence is pending. The
full issue comparisons and exact reproduction evidence are maintained in the
companion investigation workspace at
`vscode-terminal-editor-restoration-issue/terminal-shutdown-layout-race.md`.

The strongest reports were VS Code #140429 (fixed editor-only restoration),
#82102 (older reload/split layout loss), Remote-SSH #5731 (editor loss while
adding a folder), and #313726 (an empty layout correctly written after a
terminal process exited). Each is similar in symptom but not the same bug.
