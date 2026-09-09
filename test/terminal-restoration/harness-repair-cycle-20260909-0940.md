# Harness preparation repair — September9,09:40UTC

The third setup failure in a rolling30-minute period triggered automatic
repair. Actual attempts: source audit/orchestration09:10:52, fuser diagnostic
misclassification09:35, missing staged Stable installer approximately09:40
(before the09:40:42 clock observation). Today now16 failed harness attempts
and4 formal repair activations. No new VS Code/Terminal Sessions bug.

The installer command exited127 before copying any server files. It assumed
the workspace helper was present in ArchSurface's flat staging directory.
The Windows PR333397 build remains a distinct live Session0 task; leave it
running, but pause new product tests/staging until preparation repair qualifies.
No GUI controller is active. Source/package evidence remains valid.

Repairs and qualification:

- `assert-file-unused.sh` distinguishes unused/status1/empty diagnostic from
  active readers and inspection errors. Real Arch fixture passed all four
  controls. The earlier archive deletion's no-reader claim remains withdrawn;
  verified read-only Windows recovery copies are intact.
- `run-verified-helper.py` requires actual staged entry point/dependency hashes
  before dispatch. Missing/changed helpers cannot start its child. Use it for
  standalone Linux installer actions after explicit workspace deployment.
- `stage-windows-core-archive.ps1` replaces cached core source recoverably,
  retaining old core/output and checking the new archive inventory. Its real
  Windows fixture passed at09:40:12: legacy-overlay RED, hash prerequisite,
  stale-source removal, dependencies retained, backup and restaging refusal.
  This closes a separately identified preparation hazard before building the
  independent Stable Windows candidate; it does not weaken product tests.

Helper-dispatch fixtures passed in Docker and ArchSurface (four refused
prerequisites plus the successful child control). The actual checksum-gated
Stable84b installer was then dispatched into a previously absent server root;
no historical installation was overwritten. Local GUI smoke passed09:43:47,
73.5seconds, including final cleanup. Original controller2677856 and child are
gone. Evidence is in `evidence/harness-preparation-repair-local-20260909-r1`;
original final screenshotSHA256
cbdf784641d14c1ae322518d2cd406a8c12ca36b9787c900db4f6308982743fa
was inspected. Windows smoke controller2680009/start41065277 remains live,
through successful reopen/readiness and into reload at09:48UTC.

Windows smoke passed09:51:01UTC,387.1seconds: four reloads, mouse/keyboard,
screenshots, four normal closes and three reopens, with final cleanup. Both
original controller2680009 and child2680151 are gone. Evidence is copied to
`evidence/harness-preparation-repair-windows-20260909-r1`; the final native-
resolution frame was inspected, SHA256
37f9008befd8b163f516f2fe739eba722eb56f681325aad13e9548ae3955a0a6.
The scoped Stable84b installer completed and reported the correct version and
commit; its fresh VSDA signing challenge passed. Its target was previously
absent; the historical50fa server/product/VSDA donor is unchanged.

Repair0940 is qualified and the workflow resumes. Counts remain16 actual
failed attempts/4 formal activations; the failed attempts are not erased.
This qualification is not product acceptance. Keep all remaining independent,
integration, Stable, freestyle and exact personal handoff gates.
