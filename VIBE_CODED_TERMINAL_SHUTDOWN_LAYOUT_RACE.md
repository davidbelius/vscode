# Vibe-coded terminal shutdown-layout race fix

This branch contains a vibe-coded regression test and bug fix for an apparent
VS Code terminal-restoration bug. While a remote process snapshot was pending
during window close, disposal events could overwrite a valid terminal panel
layout with an empty layout.

The fix suppresses topology writes from the start of asynchronous shutdown
preparation, not only after the remote snapshot finishes. If the user vetoes
shutdown, normal topology persistence is restored.

The bug is easiest to reproduce with a Windows client connected through
Remote SSH because backend latency widens the race. It is independent of the
Terminal Sessions extension; the minimal regression uses VS Code's terminal
service directly.
