# Git-archive source identity repair — September 9, 10:23 UTC

Terra's first test-runner trial dispatched the prepared exact PR333397 source
regression once. Task `VSCodeRestoration-Test-PR333397-20260909-r1` finished
Ready/result 1, last run 10:23:11 UTC, before creating its source-regression
directory or executing transpilation/Electron. The strict hash guard rejected
`scripts/test.bat`. Zero tests ran; this is not a product RED or a passing test.

This preparation failure counts under the harness rules. With the retained
09:53:49 inventory failure and approximately 10:03 (observed 10:04) parser
qualification failure, it triggers the third-in-30-minute rule. September 9
totals are now 19 actual failed attempts and 6 formal repair activations.
No failed test was retried; no existing job was killed. The GUI lanes are idle.

## Diagnosis

The manifest used `git show COMMIT:scripts/test.bat` (the LF repository blob),
but the built source came from `git archive`. That commit's `.gitattributes`
explicitly sets `*.bat eol=crlf`. Git applies this conversion to its archive.

- Canonical Git blob: SHA256
  `9058120b093a8a36c9c8a049369dd53fc9c3e2b588ed5e02e6cd5825e1b81a87`.
- Canonical archive and actual Windows file: SHA256
  `2736d1d62aacd977a217ff618c46d977da01ae7c46b60bb9fb136632de9149a4`;
  916 bytes, 34 CRLF line endings, zero bare LF.
- Diagnostic CRLF-to-LF normalization gives the repository hash exactly.
  The runtime guard must still compare exact raw bytes, not normalize them.

The parent independently compared the pinned archive member and Git blob.
Terra independently collected the actual Windows byte statistics, build
receipt and failed task log. Artifacts are in
`evidence/upstream-pr333397-exact-head-test-20260909-r1/`, including the
original manifest retained as `manifest-before-repair.json`.

## Repair and qualification

`git_archive_input_hashes.py` is a read-only attestation helper: it verifies
the full archive checksum, exports the selected paths from the exact canonical
commit using Git's attribute rules, compares every selected archive member
byte-for-byte, and checks the manifest hashes. The old manifest reproduced
the mismatch; all 12 other pinned paths matched. The corrected manifest pins
the canonical exported batch file and records both forms' provenance. Neither
the Windows source nor any test assertion is modified.

Three fixture tests pass in Docker and Arch: attribute conversion is part of identity;
altered command bytes are still rejected; bad archive checksums, missing files
and traversal paths fail. Terra's live Windows check at10:30:37UTC verified the
corrected manifest SHA256ee7c309b22547c36126e7ca08d3f6f0f39e702d4dc51ef4376db937b06440a22
and every raw hash of its13declared inputs, with no normalization. Receipt:
`evidence/upstream-pr333397-exact-head-test-20260909-r2-preflight/windows-live-source-hash-comparison.json`.
Parent reviewed that receipt against the independently checked canonical export.

The subsequent read-only disk check found786MiB free and prevented any smoke
dispatch. This was not a failed GUI attempt. Parent reclaimed archived copies
and inactive dependencies at the user's urgent request; recovery is documented
in package-archive-recovery-20260908.md. Terra then rechecked5.26GiB free before
starting fresh qualification. Local smoke reports PASS10:41:52; Windows smoke
is live with controller2743014/start41414695, child2743142/start41416002.
Windows smoke passed10:45:03UTC,135.0seconds, including all expected actions
and final controller/child cleanup. Parent reviewed both actual status/results
logs and original-resolution final PNGs. Local SHA256
`73f64279b2bee3063fe7ca6126adfb84474301e3635e6369c0d49663cd9a2191`;
Windows SHA256`37f9008befd8b163f516f2fe739eba722eb56f681325aad13e9548ae3955a0a6`.
Selected copies live directly under each evidence run's `artifacts/` folder;
the parent initially assumed the remote `smoke-state/artifacts/` layout and
corrected that read-only lookup after listing the copied paths. No test attempt
failed at that observation boundary. Repair1023 is qualified; counts remain
19 actual failed attempts/6 formal activations. These are smoke-only results.

Parent authorized exact PR source r2 after that review. Terra verified fresh
task/evidence/log absence and all staged pins, then dispatched
`VSCodeRestoration-Test-PR333397-20260909-r2` at10:47UTC. It is running exact
source transpilation, not yet a regression pass. Original r1 remains retained.
The parent owns repair/acceptance; Terra may not repair or retry on its own.

Update10:56UTC: source r2 completed at10:52:26.5041842UTC, Ready/result0,
3passing (registry setup plus both unchanged upstream tests), all13 post-test
raw source hashes unchanged and no remaining scoped source processes. Parent
reviewed the actual receipt and Electron output. This passes the interrupted
source-regression gate only; no GUI/product/full-workflow acceptance follows.
No additional failed harness attempt occurred in r2. Original failure evidence
and Node/GPU stderr are retained. See the model-routing and upstream-disposal
documents for the reviewed trial result and outstanding independent Stable work.
