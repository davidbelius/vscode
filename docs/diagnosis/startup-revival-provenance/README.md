# Remote SSH terminal loss across consecutive window closes

Reproduced on ArchSurface with a Linux desktop client, a Linux Remote SSH server and the combined Stable c445 candidate at `7f75a09f73b5063e72ff9d4c0530b7b9ff60641e`. Use this product commit on both sides. The provenance branch’s historical PTY-ID collision test at `39d19f794dd` exercises a different ordering. These two observations used ordinary shell terminals.

## Running the original comparisons

From the restore-tabs **harness workspace**, with the same candidate staged and a configured Linux host inventory, run the complete suite. Its cases share setup and editor history. Each invocation needs a fresh output directory.

```sh
nice -n 19 python workflow/linux_matrix.py --inventory "$inventory" \
  --route ssh --box startup-revival-provenance --jobs 1 --output "$new_run"
```

The recorded parallel-run controller inventory was `/home/dev/combined-stable-20261210.wTil1k/parallel-inventory.json`. For an inventory on another controller see `workflow/linux-parallel-test-plan.md` in the harness workspace. The suite compares full workbench shapes in `workflow/qualify_linux_issue.py` (`SuiteGate.both` and `startup`). Fixture setup is in `windows-loop-20261110/unified_native_adapter.py` (`startup_core`, `combined_core`). Read the resulting `case-1/trial/events.jsonl` and `result.json`. An earlier same-commit serial run passed all eight cases. These are timing-sensitive observations. For intermittent runs, preserve renderer terminal logs and server PTY logs before normal fixture cleanup.

## hidden-panel — editor tab missing

1. Start with two editor groups, documents alpha/beta/gamma, panel terminals panel-A and panel-B in a split, and a named editor terminal. Run the original mixed-named-split and renamed-moved steps. They move the editor terminal through the panel and back into the editor area and name it “moved-twice 日本語”.
2. Hide the panel, reload twice, and perform two consecutive graceful window close/reopens against the same workspace, profile and remote server. At the first reopen the restored tab can display its saved name before its remote process attaches. Close again during that interval.
3. On the second reopen the expected second editor group contains gamma.txt and the selected terminal. The failed run selected gamma.txt and lost the entire terminal tab. Both editor groups and the hidden panel state survived. The trace-only reproduction still showed zero editor terminals throughout twelve subsequent polls.

In the trace-only reproduction the first reopened window constructed the tab from saved terminal ID 56. The second close occurred before the trace recorded its remote attachment or a new server snapshot. At the next reopen the server revived 56 as 74. The client never constructed the corresponding editor input. On the same build a diagnostic that waited for the existing terminal readiness mark before that particular close found it pending, waited about 0.45 seconds, then passed all 36 original comparisons. The overnight capture lacks this internal trace.

For a deterministic regression, deserialize a valid saved terminal editor input, keep its real backend attachment pending with a deferred promise, and drive the ordinary editor-group save/restore path while it is pending. Then allow successful revival and check that exactly one correctly named editor terminal is present in its original selected slot and attaches to the intended process. Include an already-attached control. Inspect `TerminalInputSerializer.canSerialize` and `TerminalProcessManager.persistentProcessId` / `shouldPersist`. The serializer requires a persistent process ID and an instance eligible for persistence. The natural failure trace establishes the missing attachment and tab, but does not record the serializer’s exact return value.

A separate delayed-revival experiment exposed an additional ordering: the hidden-panel assertion sampled a still-visible tab, the server subsequently refused its early attachment with identityNotFound, and the client disposed of it before the next baseline. Assert the final state after attachment settles as well as the visible pre-close state.

## hide-cycle-reveal — split panel empty on reveal

Continue through revealed-panel and fresh-pinned-asymmetric. The fixture now has three editor groups, a pinned delta.txt, two editor terminals (“fresh B 🧪” and “moved-twice 日本語”), and the panel-A/panel-B split. With the panel visible, record its original shape. Hide, reload, compare while hidden, reveal and compare with the visible baseline. Repeat twice for reload and twice for graceful close/reopen, preserving the fixture throughout.

In the serializer-instrumented run the second close/reopen passed its hidden-state assertion. On revealing the panel the container became visible with the expected rectangle. Both split terminals and both of their pane rectangles were absent. The two editor terminals and all document groups matched. This is a separate observation from the missing editor tab. Subsequent diagnostic polls captured editor names only, so they cannot establish how long the panel remained empty.

To narrow this to a deterministic regression, capture the panel layout and both terminal IDs at the second close, the persisted layout, the server's restore response, and the panel group membership immediately after reveal and once reconnection and layout settle. A lost saved split, a lost restored group, and a late population of the panel require different tests. The original assertion should still compare the complete shape. For a focused check require both named split members in order, both pane rectangles, and preservation of both editor tabs. Existing Stable coverage for closing with pending panel attachments is in combined commits `fc43e55495d` and `02406fd130b`. Replay this three-group hidden/reveal sequence before attributing it to that fix.

## Evidence

`observations.json` contains the actual before/after shapes and comparison history for both failures, plus the readiness control. Geometry is from the recorded display. A portable test should compare with its own pre-close geometry. Times are UTC.
