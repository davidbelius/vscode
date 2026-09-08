# Reopened dependency-cache repair — 2026-09-08 14:50 UTC

At14:50:28, source-stable-nonpersistent-neighbor-red-20260908-r1 failed
the original resource guard before compilation:8,174,985,216 bytes charged
after destination-only cache advice, insufficient for4096MiB heap plus native
headroom under10GiB. The exact pinned source/Node checks passed. Controller
1796258 exited; no compiler, GUI or unrelated process was terminated.

This repeats the cache-coverage mechanism repaired at07:41, so reopen
immediately under the recurrence rule. It also follows retained~14:46 tooling
failures; do not erase them after the separate14:47 repair qualified.

## Missed boundary and repair

The new source-only archive linked root/build dependencies to the inactive
Stable build cache but omitted that donor from its manifest. The release helper
correctly refuses to traverse symlinks, so it advised the archive's files but
not dependency pages. Post-failure memory.stat showed about5.5GB file cache
and1.2GB anonymous memory. This was not justification to raise the memory cap.

The source manifest now explicitly declares the inspected, inactive donor
~/src/vscode-stable-complete-current-server/src. All eight root/build/remote
dependency inputs have matching SHA256s. The generic preflight additionally
checks linked root/build/remote dependency directories against the explicitly
declared exact donor paths before importing dependency code; unknown links are
refused, not followed automatically. Existing lockfile checks and bounded
owned-file-only cache advice are unchanged.

80 runtime tests pass here and on ArchSurface, including undeclared links,
exact declared links, and links pointing at the wrong dependency subtree.
Qualificationr2 nevertheless failed the resource guard at14:53:44 after
bounded donor+destination advice:8,310,575,104 bytes still charged. No compile
ran. Retain this additional qualification failure in the open cycle. The
cache omission correction alone has not qualified; investigate remaining
resident pages instead of repeatedly retrying or loosening the resource guard.
Product source is unchanged and no personal install is modified.

## Qualification —14:59:19UTC

Further owned inactive Insiders source/package advice did not reclaim enough
pages either; its exact roots/result are retained inr2/inactive-insiders-cache-release.json.
The account had about4.8GB inactive file pages and1.7GB reclaimable slab, not
an equivalent active heap. Privileged memory.reclaim is not writable; no host
sysctl/cgroup limit was changed and no global cache was dropped. The kernel's
[cgroup documentation](https://docs.kernel.org/admin-guide/cgroup-v2.html)
distinguishes these counters from anonymous/application memory.

Source-only checks were then given a smaller1024MiB JavaScript heap, retaining
the same additional1024MiB native-headroom check and10GiB hard cap. R3 passed
preflight, typechecking, layers and transpilation and executed the complete
Electron suite:1213PASS/15pending, precisely the intended new product RED.
Finished14:59:19; controller/child gone. No OOM/max events occurred. Charged
memory afterward was about1.7GB; normal work reclaimed the inactive cache.
This qualifies the corrected source preparation/guard path, not the failing
product candidate or future packaging with a larger heap. The original1024MiB
minimum was already supported; no assertion or headroom allowance was relaxed.
Resume the product diagnosis/control workflow automatically and keep both
failed qualification attempts in the history.
