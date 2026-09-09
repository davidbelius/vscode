# Windows Stable cache preparation failure — September9,08:04:47UTC

Actual task `VSCodeRestoration-Prepare-Stable27-20260909-r1` finished with
result1; its Robocopy child returned9. Both original processes10376/18352 are
gone. The retained log reports263375/263375 files and7.756GiB copied, zero
failed files, but2 failed directories. The normal quiet output does not name
those directories. No new source overlay/build was attempted or accepted.

This is one actual setup/harness failure at the original08:04:47UTC completion
time, bringing September9 to13 failed attempts. It is the only failure in the
current30-minute window. Formal repair activations remain3 while its cause is
investigated. Similarity to a previous cache-copy symptom does not establish
recurrence: the earlier bare `out` exclusion omitted dependency runtime files;
this run used the already-correct absolute root exclusions. Preserve the new
failure rather than blindly retrying or normalizing exit9 as success.

The ongoing Insiders Windows GUI matrix is unaffected and remains the sole
GUI owner. Source copying and diagnosis use noninteractive S4U/Session0.
Current packages, frozen harness inputs and personal profiles are unchanged.

## Read-only diagnosis

Task `VSCodeRestoration-Inspect-Stable27-20260909-r1` runs
`inspect-windows-build-cache.ps1` with `/L`, the same exact source/destination
and root exclusions, but retains directory names. It cannot copy or delete
source/cache files. Its completion is explicitly not a successful cache copy;
the observation receipt retains the actual Robocopy exit code.
Script SHA256`f8253e406080e71a301cc507bcfca3c2fc35484dc30eda7f81239f9ffdfd848c`.

Logs under`C:/Users/agentuser.DESKTOP-V977O7C/Downloads/`:

- `stable27-cache-copy-20260909-r1.log`: original failed copy.
- `stable27-cache-inspection-task-20260909-r1.log`: diagnostic task receipt.
- `stable27-cache-inspection-20260909-r1.log`: detailed list-only observation.

## Diagnosis and scoped repair,08:13–08:21UTC

The list-only diagnostic completed08:10:31 with Robocopy8/two failed directories.
Directory-link inspection identified exactly two junctions whose targets no
longer exist beneath the former`vscode-terminal-restoration-insiders-test/src-current-stable-integration`:

- `.claude/skills` → that former source's`.agents/skills`.
- `extensions/microsoft-authentication/node_modules/keytar` → that former
  source's`extensions/microsoft-authentication/packageMocks/keytar`.

Both intended target directories exist inside the current50fa cache. The keytar
mock is the pinned package.json's `file:./packageMocks/keytar` dependency; its
index.js/package.json hashes match canonical50fa:
`15d029b3e86503f59a5a5ee6bedba0e7f99c58064c798966ab431563848ba717` and
`278a194209d5a94a64b0cf5d3919ef304da6065e84de2c2dd781452344b7350a`.
The agent-metadata link is leftover cache metadata, not a Stable product file.
This is not recurrence of the earlier bare-output-exclusion mistake.

New `repair-windows-cache-junctions.ps1` repairs only explicit broken links
within an explicit former-root mapping, requires physical internal replacement
targets, validates the whole list before mutation, and writes recovery targets
before nonrecursive junction removal. It refuses a live/already repaired link.
Helper SHA256`6347f120f5ef959bb8d8ef6c6d58bd20c25b709bc862b134c865a48fae6dbd14`.
The Windows fixture reproduces the original copier's broken-junction RED, then
checks traversal rejection/complete prevalidation, unchanged target bytes,
successful dependency copying, the recovery receipt and no repeat mutation.
Fixture task`VSCodeRestoration-Test-CacheJunctions-20260909-r1` passed08:18:03;
expected injected failures are not new actual harness failures.

Actual task`VSCodeRestoration-Repair-StableCacheJunctions-20260909-r1`, started
08:19:26, is Ready/result0 with both declared links marked applied. Receipt:
`Downloads/stable-cache-junction-repair-20260909-r1.json`; log has the same
stem with`.log`. No dependency/source bytes, package or personal profile were
changed; only those two inactive cache junctions were retargeted. The normal
copier itself has not changed and still rejects error exits. A corrected full
copy has NOT yet been run; its separate new task/result is required before
source preparation. Original r1 evidence remains under
`evidence/harness-windows-cache-directory-inspection-20260909`.

An additional early-copy junction guard is a possible harness follow-up, not
implemented or claimed qualified. Do not confuse this scoped repair and its
fixture with a successful full cache copy, source build or product acceptance.

## Corrected full copy passed08:24:23UTC

Fresh task`VSCodeRestoration-Prepare-Stable27-20260909-r2` completed in14seconds,
Ready/result0. The unchanged copier reports34899 directories,263382 files,
zero failures/mismatches/extras. Exactly two directories and seven files were
added; previously copied263375 files were skipped. The ordinary error guard
was not weakened. Use this r2 task in the future source-preparation manifest,
not failedr1. Recovery/fixture logs and the repair receipt are retained beside
the original failure under`evidence/harness-windows-cache-directory-inspection-20260909`.
This qualifies the scoped cache repair/copy, not any new Stable source or build.
No additional actual failed attempt or formal repair activation occurred.
