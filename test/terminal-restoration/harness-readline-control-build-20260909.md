# Isolated Readline control build qualification

This is supplemental diagnosis tooling, not a VS Code or Terminal Sessions fix.
It does not replace a test profile, system Bash or system Readline.

## Retained failed attempts

- September9 03:45:54UTC: `readline-cursor-base-20260909`, overall exit127.
  Compilation and installation into its private prefix succeeded, but loading
  the library into Arch's Bash failed on the undefined termcap symbolUP.
  Upstream's default shared build leaves termcap resolution to the caller;
  Arch Bash expects its shared Readline to declare libncursesw instead.
- September9 03:47:23UTC: `readline-cursor-base-20260909-r2`, overall exit1.
  The attempted option--with-shared-termcap was misspelled and configure only
  warned. The newly added ELF dependency check rejected the resulting library.
  This is a failed qualification, not a repaired/pass result.

Two actual failed attempts in one continuing isolated repair; no third failure
in30minutes or recurrence after a claimed qualified repair. September9 totals
at03:51UTC are8actual failed attempts and1formal trigger-driven repair activation.

## Corrected and qualified boundary

`build-readline-control.sh` now uses configure's documented
`--with-shared-termcap-library` and `--enable-option-checking=fatal`, verifies
an ELF NEEDED entry for ncursesw/tinfo, then verifies actual Bash loading. It
requires a fresh private prefix and pinned archive SHA/commit, logs the final
exit, builds at most2C compiler jobs under a1GiB per-process virtual-memory
cap, and performs no global installation.

Actual qualification:

- Base1e751bacbf82f14e921a74f8593cbd353ba24830, fresh r3, PASS03:48:31UTC.
  LibrarySHAed93de56bb371762063ffbf241b08be4774fa4d7a16b6a75cd948ed86cb856e7.
- Headb72c50e04af0988724c1595e7a2e9697f1ab6eeb, PASS03:49:14UTC.
  LibrarySHA295fda4aa85a724eca51ed4d4692f385989d4992ba3e91eaf064318440954eb8.

Both ELF checks resolve libncursesw.so.6, both Bash loader checks pass, and
the shell probe verifies `/proc/CHILD/maps` against the expected private
library. Its exact parent still reproduces the product cursor error; the
upstream head's24controls have no erroneous backspaces. That expected RED
is not a harness failure. GUI dependency qualification remains separate.

Original logs/results stay in the named private Arch directories and in
`evidence/cursor-resize-shell-20260909/`. No failed result is overwritten.
