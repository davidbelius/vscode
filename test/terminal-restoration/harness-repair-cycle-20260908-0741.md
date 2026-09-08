# Reopened harness repair — dependency-copy file cache, 2026-09-08 07:41 UTC

At07:41:29, `~/build-launch-metadata-linux-20260908-r1` failed before spawning
compilation: cgroup usage5517119488 left less than the unchanged4096MiB heap
plus1024MiB native-allocation reserve. Controller1348094/start31685445 and its
child are gone. The10GiB guard worked; this is a harness staging failure, not
product RED. Failed evidence is preserved and copied into the workspace.

This repeats the dependency-copy cache mechanism from04:53:24, handled by the
05:06 repair cycle and claimed qualified05:24:02. Under the September8 rule,
reopen immediately, without waiting for three failures. Retain all history,
including the separate07:11 repair qualified07:19:17. That source-console
repair remains qualified; it did not address cache pressure.

## Missed boundary and repair

Copying physical dependency trees reads the donor and writes the destination.
The original automatic advice covered only the destination source/packages.
It advised250453 owned regular files without errors or hitting its deadline,
yet a later memory.stat showed about4.5GB file cache and only36MB anonymous
memory. The earlier manual donor-cache release was not represented in the
reusable runner, so destination-only qualification missed this recurrence.

Declare the exact inactive donor in the candidate manifest. Verify matching
root/build/remote dependency inputs; reject broad, symlinked or mismatched
sources before advising pages. Advise only the declared donor's dependencies
and generated caches, then the candidate, sharing one deadline. Keep the
same ownership/link protections, memory limit and heap/native reserve. Do not
drop global caches, delete files, stop unrelated processes or alter product
assertions. Old donor packages and original source are unchanged.

## Qualification — pending

At07:44:52, qualification r2 stopped at schema validation: the new manifest
field had not yet been admitted by the strict shared loader. This is another
actual harness failure during the open repair cycle, not an injected failure
or product result. Added a loader-level regression (RED before correction)
and explicit field/path validation; do not relax rejection of unknown keys.

At approximately07:47, Windows copy-task registration failed with “No mapping
between account names and security IDs.” No task or new source tree was created;
the staged archive/helpers remain. The ad hoc registration constructed an
identity from SSH environment variables instead of using the proven GUI
harness's WindowsIdentity.GetCurrent().Name. This is a third retained attempt
within30minutes while this repair cycle is already open. A shared build-task
helper now uses that actual token identity and named parameter splatting,
refuses existing task names, records a script hash, and preserves task logs.
No permission change or manual Windows intervention is required. Qualify it
with the actual copy/preparation tasks before accepting Windows staging.

Three new focused fixtures were intentionally RED before implementation.
They cover donor inclusion without touching its source/product, dependency
mismatch rejection, and broad/symlink donor rejection. Existing boundedness and
no-link-following fixtures remain. Required qualification: full harness units,
real donor/destination cache release with receipts, and a fresh guarded Linux
package. No GUI adapter was changed; its prior qualification is retained, and
normal mandatory GUI smoke will run on the new package. Do not retry the failed
run in place or call this cycle qualified before these checks finish.

76 shared units pass locally and on ArchSurface (07:46:05). Fresh guarded
Linux r3 released457123 files with zero errors, within its deadline; cgroup
usage fell5904932864→1876295680 without changing limits or file contents.
That package passed07:50:04, and the matching server passed07:54:35. New
desktop GUI smoke passed07:57:10; controllers/children for both builds are gone.

The real Windows task-helper fixture passes token identity, named parameters,
Unicode/apostrophes, switch binding, existing-task rejection and child-error
exit/log propagation. Mocked Scheduler calls create no actual fixture tasks;
the encoded payload executes in actual Windows PowerShell. The real copy task
then completed07:56:03UTC, result0,264389 files copied/zero failures. Source
archive preparation task `VSCodeRestoration-Source-f88496-20260908-r1` has been
started; qualification remains pending its checksummed final source receipt.

Source preparation r1 subsequently returned1 before extraction because its
builder hash was5c69c0cb37e rather than the pinned73a32fe3a11. The Arch flat
builder was stale, even though the canonical workspace manifest was correct;
the existing checksum guard prevented an incorrect build. The old script is
preserved both in workspace evidence and as a Windows staged backup. Redeploy
the actual workspace builder, check its hash on Arch before transfer and again
in Windows before registering source taskr2. Future build-tool staging must
start with canonical workspace files, not assume all flat mirror tools match.
This is another retained qualification failure; exact end time is in the
Windows task receipt (observed near07:59). Do not erase it or weaken the hash.

At approximately07:59, an auxiliary local screenshot-copy attempt failed
because its nested destination parent did not exist; source GUI artifacts
remained intact. Explicitly creating the destination and recopying succeeded,
and the panel screenshot was inspected. Conservatively retain this evidence-
collection setup failure too; it did not change the GUI run's product outcome.

## Qualified and resumed — 08:01:35 UTC

Windows source taskr2 completed08:01:35.3898835Z, result0. The source receipt
matches the canonical archive and all six changed core/test file hashes;
the deployed builder matches73a32fe3a11 on both hosts. No package/build was
started from the stale helper. Together with the76 unit passes, real Windows
task fixture, zero-failure copy, guarded Linux desktop/server package passes
and new local GUI smoke, this qualifies the reopened cycle. Retain every
attempt above; a recurrence of any claimed repaired mechanism reopens it.

Local focused GUI testing also completed07:59:44: all three native cases pass,
with panel/editor final screenshots inspected. Panel Relaunch changes client
PID1365069→1365682 in the same exact namespaced tmux session while the visible
name remains `a`; it is not a no-op command. These focused passes do not accept
the full product matrix. Resume automatically at the new Windows build and
focused GUI checks, then both full31-case Insiders matrices and remaining
audits/backports/Stable matrices/freestyle/personal handoff.
