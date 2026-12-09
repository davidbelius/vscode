# Terminal title update dropped across panes

The diagnosis branch is based on VS Code Insiders be55. It contains evidence and a deterministic reproducer.

## Confirmed behavior

In the captured Linux Remote SSH reload, the client queued the API rename `restore-middle` for PTY 7. It queued a title event for PTY 6 **411 ms** later. The single 500 ms timer on `TerminalService._updateTitle` dispatched the title for PTY 6. The client never dispatched PTY 7's rename.

At reload, PTY 7 was still the same process and appeared as `bash` with interaction state `None`. The remote PTY host shut it down during detach. The saved layout referenced PTY 7, but the returned layout omitted it. The separate terminal kept focus.

`linux-remote-ssh-trace.json` includes the filtered client and server events and the failing comparison. The live build included the active-member and revival-ID fixes at the source revision recorded in the trace, plus observation hooks. The title and detach methods involved are also present on the clean Insiders baseline.

The original dashboard run lost the first pane without recording title dispatch. The confirmed trace shows the same symptom on the middle pane and identifies why that pane disappeared.

## Reproduce

Run from the root of this diagnosis worktree with Node 22.23.5 or Node 24.

```sh
node test/diagnostics/terminal-title-update-dropped/reproduce.mjs
```

The probe runs the exact baseline title update, debounce, and PTY detach methods with controlled timers and an in-memory backend. When the two title events overlap within the 500 ms window, the middle title is dropped and its PTY is shut down. When the events are spaced beyond the window, both titles reach the backend and both PTYs survive. The rename-only control confirms that the second PTY receives its title when no first-pane update follows it.

## Shortest live sequence verified

Use a fresh Linux Remote SSH window with terminal persistence enabled. Open two Bash panes in one split. Give pane 1 the name `restore-first` and wait for that title to reach its PTY. Leave pane 2 at its default name, `bash`, and wait for both panes to finish shell initialization and for title events to settle. Do not type into pane 2 if checking shell survival.

Issue the two actual `TerminalInstance.rename` calls in the same renderer evaluation. In the disposable build, add `globalThis.__vrtTerminalService = this` at the start of the compiled `TerminalService._attachProcessLayoutListeners` method. Resolve each instance ID from its visible terminal row before running the expression.

```js
const compete = true;
const instances = globalThis.__vrtTerminalService.instances;
const [first, second] = [firstInstanceId, secondInstanceId].map(
    id => instances.find(instance => instance.instanceId === id),
);
second.rename('restore-middle');
if (compete) {
    first.rename('restore-first-burst');
}
```

Record title dispatch from `TerminalService._updateTitle` and receipt in `PtyService.updateTitle`. Let the 500 ms debounce settle. For the control use a fresh fixture and set `compete` to `false`. The first pane's seed title stays in place in the control. Reload is optional for verifying title delivery.

| Sequence | Client pane 1 | Client pane 2 | Remote pane 1 | Remote pane 2 |
| --- | --- | --- | --- | --- |
| Two updates in order | `restore-first-burst` | `restore-middle` | `restore-first-burst` | `bash` |
| Pane 2 update alone | `restore-first` | `restore-middle` | `restore-first` | `restore-middle` |

### Shell survival on reload

Select pane 1 before using reload or panel commands so the command-palette keys do not count as input to pane 2. Hide the panel, reload, then reveal it. The unrenamed remote Bash pane had interaction state `None` and disappeared in all three paired trials. Both panes returned in all three rename-only trials. An earlier live overlap left pane 2 in the `Session` state and it returned with the default title.

`linux-remote-ssh-deterministic.json` contains the repeated trial results. The live fixture used Insiders runtime `be55`, and candidate `ceb499aea5b` with the preceding restoration dependencies. Its hooks recorded title and detach events without changing those methods’ decisions. The controlled clock test exercises the corresponding code from clean Insiders.

## Implementation handoff

The workbench entry points are `_attachProcessLayoutListeners` and `_updateTitle` in `src/vs/workbench/contrib/terminal/browser/terminalService.ts`. The decorator in `src/vs/base/common/decorators.ts` stores its timer on the service instance. PTY detach is in `src/vs/platform/terminal/node/ptyService.ts`.

A product regression should cover overlapping custom titles for distinct terminal instances. Each title should reach its own backend PTY, and both shells should remain eligible to persist before reload. The active-member restore-order row depends on this outcome for its Remote SSH pane-membership checks.
