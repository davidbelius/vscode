# Windows UTF-8 archive preparation repair — September9,09:54UTC

`VSCodeRestoration-Stage-Stable84b-20260909-r1` ended with result1; its failure
log write timestamp is09:53:49.765UTC. The actual task was observed terminal
at09:54:55. This is the third failure in30min with09:35/approximately09:40,
so it triggers another repair despite the preceding0940 qualification.
Today:17 actual failed harness attempts,5 formal repair activations. This is
a preparation/encoding failure, not another VS Code or Terminal Sessions bug.

## Diagnosis and preserved evidence

The old core/output backup is retained under the candidate root's
`core-backups/50faeb0d141850041688e5fc8f8f97bc05938517`. The new core is also
retained in its failed staging state. No source-ready receipt or Stable84b
Windows package build exists. Do not rerun over these controls in place.

Both inventories contain10390 files. Their only difference is one upstream
search fixture: `src/vs/workbench/services/search/test/node/fixtures/ümlaut`
(the full directory is `üm laut汉语`, leaf `汉语.txt`). Windows native tar
misinterprets the raw UTF-8 header path; capturing its listing through
PowerShell/OEM decoding adds another encoding mismatch. A supplementary
diagnostic initially could not decode non-UTF8 SSH stdout; base64-encoded
UTF8 JSON then preserved both complete differing names for inspection.
The full inventory guard correctly refused to bless the resulting source.
Do not exclude the Unicode fixture from the assertion to obtain green.

The tiny original qualification used ASCII-only paths and therefore missed
this boundary. An expanded fixture using the exact Unicode path and raw
UTF-8 USTAR headers now reproduces the old helper's RED on Windows. The old
helper is retained as `Downloads/stage-windows-core-archive-before-utf8.ps1`,
SHA25626f8104a6b2e9f71b17ff60642adf21ece99edcad58fd71b9919620f87614520.

## Repair and gates

`windows-source-archive.py` verifies the archive checksum, explicitly decodes
UTF-8 headers, rejects traversal/unsupported links, and uses Python's data
extraction filter. It emits ASCII-escaped JSON so Windows console code pages
cannot damage the inventory. The existing pinned embedded Python is required
before any source rotation. The same complete inventory assertion remains.
Linux tests pass UTF-8 names/exact bytes and traversal refusal. The first
Windows qualification (observed10:04UTC) correctly extracted both fixture
files, including the exact Unicode path, but failed the comparison: PowerShell5
passed the decoded JSON array as a single wrapped pipeline object (expected
count1 vs actual2). This unexpected qualification failure counts too:18 actual
failed attempts today, still5 formal activations within the existing repair.
The diagnostic preserved both complete identical names. Assign the decoded
array before enumerating/sorting it; the multi-file Unicode fixture retains
coverage for this separate parser boundary. Do not relabel that attempt green.
Real Windows fixture requalification passed10:05:52UTC, including the complete
multi-file/Unicode inventory and2 Python archive tests. The fixed fixture is
retained at `%TEMP%/vscode-core-stage-fixture-173844af7ed14f58906ab03c8eea6a09`;
the failed first parser qualification remains at
`%TEMP%/vscode-core-stage-fixture-a9c44a0774e049669c2607958113dc27`.

Full-source r2 staging passed10:09:55UTC (actual task observed Ready/result0
at10:14:30). It verified10390 core paths and all28 changed-file hashes for
independent Stable84b23ed. The initial baseline backup and failed candidate
core were first moved, not deleted, into `failed-staging-20260909-r1` under
the candidate root. Fresh baseline/core backups remain alongside them.
`source-ready.json` pins84b and archiveSHA256aafeb04a6c2418ca301c4075fb8e2f67f637d32f7e0cb0630354afbce750684a.
This is source preparation, not a Windows package or product test pass.

Fresh local smoke `harness-utf8-repair-local-20260909-r1` passed10:08:21UTC,
70.5seconds, all4reloads/4normal closes/3reopens and final cleanup. Controller
2688449/start41200941 and child are gone. The final original-resolution PNG
was inspected: expected README workbench and no dialog, panel closed by the
smoke sequence; SHA256cbdf784641d14c1ae322518d2cd406a8c12ca36b9787c900db4f6308982743fa.
Selected evidence is copied into the workspace. Fresh Windows smoke
`harness-utf8-repair-windows-20260909-r1` passed10:17:53UTC,141.4seconds,
including all4reloads/4normal closes/3reopens and cleanup. Controller2695093/
start41250993 and child2695235 are gone. The final original-resolution image
was inspected: expected README workbench connected to SSH:archsurface-test,
no dialog; SHA25637f9008befd8b163f516f2fe739eba722eb56f681325aad13e9548ae3955a0a6.
Selected evidence is copied to the workspace. Repair0954 is qualified; resume
product work with18 actual harness failed attempts/5 formal activations today.
Neither smoke result is a restoration acceptance pass.

The existing exact PR333397 package task independently passed10:08:55UTC;
its receipt pins481d87fda375a8fb427c5cb79ad98bc1c965b968. Its source regression
has not run yet. Resume its exact regression and all pending Stable, freestyle
and personal gates. No production assertions or personal profiles changed.
