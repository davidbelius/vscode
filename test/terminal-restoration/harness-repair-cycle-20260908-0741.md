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
