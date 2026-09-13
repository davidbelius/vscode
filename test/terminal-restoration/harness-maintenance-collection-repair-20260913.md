# H-033 — reopen H-031 maintenance collection boundary

Opened September13,22:25UTC after parent review of original TERRA082/083
collection errors. This is a recurrence of the already repaired nested-shell
transport mechanism, so the immediate-reopen rule applies independently of
the rolling thirty-minute count. It is a REPAIR, not a new product defect.

The primary pinned build and configuration succeeded. Supplemental collection
escaped that boundary: TERRA082's ad-hoc PowerShell foreach lost its variables
to shell expansion and then guessed Code.exe instead of the manifest's
Code - OSS.exe. TERRA083's extra root listing failed; TERRA084 initially guessed
a scripts/ subdirectory instead of the staged flat helper path. Original failed
outputs are retained in their respective evidence directories. These collection
mistakes are not erased by successful corrected observations.

No further product dispatch is permitted until qualification. TERRA084 was
already live when the parent identified the recurrence; keep its exact controller
178466 owned through normal completion and cleanup, without restarting or changing
its frozen inputs. Its evidence remains useful but does not qualify this repair.

## Repair scope

Provide one read-only, pinned Windows package-inspection helper and fixture tests.
Require the exact executable from the candidate manifest (compatibility metadata
may have a different product name), verify containment and actual file
existence, report explicit original receipts and payload hashes, and reject wrong
commit/version or incomplete output. Invoke it through the existing encoded JSON
dispatcher. No ad-hoc nested PowerShell or exploratory file listings are required
from a prescribed worker. Every future build handoff must include its pinned
inspection request and all exact Arch helper paths, not just the primary action.

Qualification requires actual Windows fixtures (including paths with spaces,
wrong commit, missing executable and escaped package entry point), one read-only
inspection of the just-built real package, and review of raw output. Preserve
all originals; do not rebuild or reconfigure the accepted package.
