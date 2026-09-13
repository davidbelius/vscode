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

## Qualified September13,22:32UTC

TERRA085's original Windows fixture stdout passes all stated controls; both
dispatcher calls exit0 with empty stderr. The original real-package inspection
at22:30:45UTC confirms77f331e/1.138.0, the exact spaced executable, all five
payload hashes, and original build/configuration receipts. Parent read the
original selected JSON fields and fixture output from
`evidence/h033-package-inspection-20260913-r1`, not merely the worker summary.
The full JSON is retained on disk; reviewers should select relevant fields
instead of dumping the large compatibility product metadata into chat.
No GUI, build or configuration was retried. No dispatcher implementation changed.
The already-live TERRA084 completed and cleaned up normally. Product dispatch
may resume. Count one reopened repair session (H033); H032 and H033 are two
global cycles since I017, in different subsystems, so the IMPROVE threshold
has not yet been reached.
