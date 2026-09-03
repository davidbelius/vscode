# Vibe-coded diagnosis: newly visible terminal lost on abrupt restart

The deterministic regression calls the topology saver immediately after a
terminal topology change and proves that upstream starts no persistence work
until its 500 ms debounce expires. End-to-end evidence showed one live panel
terminal and two editor terminals immediately before a hard restart, but the
durable buffer contained only the editor PTYs and `terminal.integrated.layoutInfo`
contained an empty panel layout afterward.

Root cause: terminal instance changes and process-ID readiness both route to a
debounced topology write. Visibility therefore precedes durable process/layout
state by at least 500 ms, allowing an abrupt renderer exit to lose the newest
terminal.

Upstream research found no issue or PR claiming to fix this precise debounce
window. #51064 concerns older general workbench crash consistency; #133516 and
#117265 are terminal persistence test plans; #140429 is the fixed 2022 terminal
editor restoration bug; #202219 and #225515 concern an unresponsive PTY host or
terminals that close immediately. None is the same bug.
