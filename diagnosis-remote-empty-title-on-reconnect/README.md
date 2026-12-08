# Blank terminal title after Remote SSH reconnect

Observed on December 8, 2026 with Linux x64 Stable Remote SSH on ArchSurface. Both client and patched Linux server came from combined fixes commit `6f424f1e2769bfdf5ca2dd4875f281936399eef3`, reporting Stable runtime `c4453f8ea430795f941c1b2ff6c9321135a74a02`.

The startup-layout-overwrite suite failed in `revealed-panel`, first graceful close and reopen. The editor grid, panel geometry and named editor terminal survived. The panel terminal label changed from `bash` to empty. A clean repeat reproduced a persistent `Terminal 6 ` accessible label after 30 seconds. The blank row still executed keyboard input in Bash.

## Reproduce

Use the matched patched Linux client and server with the testing repo's `workflow/qualify_remote.py ssh --row 5 --full-startup`, supplying the normal isolated root, desktop stage, server receipt and output. The suite applies a 1500 ms PTY host startup delay. For a focused diagnostic, use close/reopen transitions, get to the revealed panel with one default Bash terminal and a separately named editor terminal, and compare before and after the first graceful reopen. The instrumented run explicitly seeded the single default Bash panel before that reopen. The ordinary run reached the same mismatch without that diagnostic seed. Custom-named panel splits passed in a separate run.

## Confirmed mechanism

In `src/vs/workbench/contrib/terminal/browser/terminalInstance.ts`, after `await this._createProcess()`, the reconnect callback reapplies any attached title whose source is non-API. The traced Bash process (PID 2932908) initialized the title to `bash`. The callback then read the attached PTY 66's empty persisted title with source `Process` and called `_setTitle('', Process)`, overwriting `bash`. The same Bash PID handled keyboard input while its accessible label remained blank. See evidence.json for event ordering, baseline, observed state, samples and input proof. Owned test resources were cleaned up.

The upstream reason that the attached title was empty is still unverified. Trace the saved title through remote PTY process details and revive metadata before choosing a product fix. Cover the empty process-derived saved title, a nonempty process title and custom API titles when writing the regression. A longer readiness wait alone would not address the reproduced overwrite.

## Dependency

The `startup-layout-overwrite` Linux Remote SSH Stable combined validation depends on resolving this issue. Its existing startup fix (`2f360addf25`, defer terminal layout saves until connection completes) addresses a separate failure. Retest the original startup suite once this title bug is fixed.

## Shared process-title experiment

Both saved reconnect metadata and live PTY title properties go through
`TerminalInstance._setTitle`. The experimental guard treats empty process
titles as unavailable when the instance is configured to attach to a
persistent process. Nonempty updates still apply, and API and sequence title
sources retain their existing behavior.

Two Chromium regressions isolate the saved and live inputs. Both failed with
a blank title on the original diagnosis source and passed with the shared
guard. Both also verify that a later nonempty process title is applied. The
full TerminalInstance Chromium suite passed. The live input was injected
through the terminal child-process property event. A live Remote SSH
reproduction of that event during the intermittent failure remains open.

A second experiment removed the attachment-specific guard. Process title
updates now have to yield a usable name after platform-specific parsing
before changing the stored name or refreshing the displayed label. Both
original Chromium regressions passed unchanged, including their subsequent
nonempty update assertions. All 130 tests in the browser suite passed.
