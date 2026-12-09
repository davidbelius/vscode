# Terminal title update dropped across panes

The diagnosis branch is based on VS Code Insiders be55. It contains evidence and a deterministic reproducer.

## Confirmed behavior

In the captured Linux Remote SSH reload, the client queued the API rename `restore-middle` for PTY 7. It queued a title event for PTY 6 **411 ms** later. The single 500 ms timer on `TerminalService._updateTitle` dispatched the title for PTY 6. The client never dispatched PTY 7's rename.

At reload, PTY 7 was still the same process and appeared as `bash` with interaction state `None`. The remote PTY host shut it down during detach. The saved layout referenced PTY 7, but the returned layout omitted it. The separate terminal kept focus.

`linux-remote-ssh-trace.json` includes the filtered client and server events and the failing comparison. The live build included the active-member and revival-ID fixes at the source revision recorded in the trace, plus observation hooks. The title and detach methods involved are also present on the clean Insiders baseline.

The original dashboard run lost the first pane without recording title dispatch. The confirmed trace shows the same symptom on the middle pane and identifies why that pane disappeared.

## Reproduce

Run from the root of this diagnosis worktree with Node 24.

```sh
node test/diagnostics/terminal-title-update-dropped/reproduce.mjs
```

The probe runs the exact baseline title update, debounce, and PTY detach methods with controlled timers and an in-memory backend. When the two title events overlap within the 500 ms window, the middle title is dropped and its PTY is shut down. When the events are spaced beyond the window, both titles reach the backend and both PTYs survive.

For a live comparison, use a fresh Linux Remote SSH fixture. Create and name three split panes and one separate terminal without typing into the shells. Select the separate terminal, hide the panel, reload, reveal it, and check pane membership. Trace the client title queue and dispatch, then the remote title receipt and interaction state at detach. The live symptom is intermittent.

## Implementation handoff

The workbench entry points are `_attachProcessLayoutListeners` and `_updateTitle` in `src/vs/workbench/contrib/terminal/browser/terminalService.ts`. The decorator in `src/vs/base/common/decorators.ts` stores its timer on the service instance. PTY detach is in `src/vs/platform/terminal/node/ptyService.ts`.

A product regression should cover overlapping custom titles for distinct terminal instances. Each title should reach its own backend PTY, and both shells should remain eligible to persist before reload. The active-member restore-order row depends on this outcome for its Remote SSH pane-membership checks.
