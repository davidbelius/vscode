# Contributed-default fixture setup readiness

Full local integration run04a0ae stopped23:03:11UTC in its first dispatcher case,
before renaming or any restart. Smoke and the separate native cursor stage had
completed; the worker initially repeated that stale stage name but the actual
dispatcher log identifies native-contributed-default-restoration. Preserve that
correction rather than attributing the failure to cursor behavior.

The script waits for a visible xterm surface, then reads the label exactly once.
It saw a single empty label. Original pty log shows createProcess with
name regression-bash-1 at01:03:08.764 local time and updateTitle with that same
name at01:03:10.725. A rendered surface is not evidence that the asynchronous
profile/title initialization has completed. The initial assertion exits before
the unchanged restoration stimulus. No failure screenshot was captured at this
setup boundary; do not claim a sustained blank-label GUI defect from it.

Evidence: contributed-default-integration-local-full-20260913-r1. New unit
fixture calls the real scenario with observations empty then regression-bash-1;
it must establish the fixture and reach both restart calls. Correction should
observe only pending empty setup labels with a bounded deadline, retain every
observation and capture setup success/failure screenshots. Nonempty wrong names
must still fail. No GUI creation/restart retries or post-restart assertion changes.

This is the second unexpected harness/maintenance failure since H033 (the first
was the22:51 request staging destination). It does not yet reach the third-failure
trigger. It is distinct from the repaired nested-command collection bypass.

Qualification23:13:31UTC: unit REDexit2 on the old real scenario, then GREEN
with the bounded setup observer. Wrong nonempty label, extra terminal and
expired empty-label controls still refuse. Focused local GUI on04a0ae passed
both reload and full reopen. Parent reviewed original-resolution PNGs and
trace: empty → regression-bash-1 during setup, then retained-panel and marker
after each restart. No post-restart assertion or stimulus was weakened.
Evidence directories: contributed-default-fixture-readiness-red-20260913-r1,
contributed-default-fixture-readiness-green-20260913-r1,
contributed-default-integration-local-focused-20260913-r2.
