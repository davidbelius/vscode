# Direct child cleanup during the harness repair loop

The04:20:17 third-failure trigger was detected while guarded source run
`source-remote-revived-id-workspace-fix-20260908-r2` was progressing. Its scoped
stop request exposed another actual harness failure at approximately04:22 UTC:
run_stage's final child.wait(5) raised TimeoutExpired while handling SIGTERM,
masking RunInterrupted. The build controller did not catch that exception and
left a stale running result. The stop helper correctly refused to call this
successful cleanup. Count this failed cancellation attempt in the retained
history and remain in repair mode. Read-only process inspection afterward
confirmed the recorded controller, source-test child and GUI were gone.

Before interruption, typechecking, layer checks and transpilation passed.
The Electron log printed1198 passing/15 pending, but that is not completed
source acceptance: the final storage stage and clean completion receipt were
not reached. Preserve the original stale result and traceback as evidence.

The stage cleanup previously depended entirely on environment-marker scans
before waiting for its direct Popen child. A real-process regression re-execs
that child with a sanitized environment and reproduces the same uncaught
TimeoutExpired masking the original deadline failure. This demonstrates the
unsafe assumption; the historical Electron child's precise environment was
not captured, so do not claim that re-exec itself was observed there.

Cleanup now also terminates/reaps the directly owned Popen child, with bounded
SIGKILL escalation if necessary, while retaining scoped marker cleanup for
descendants. An unreapable direct child becomes a reportable InfrastructureError,
not an uncaught timeout that strands a running status. It never targets other
processes by executable name. The real-process test was RED before and GREEN
after the correction. All7 lifecycle tests,60 runner tests,4 palette tests and
15 observer fixtures pass. Live local and Windows GUI qualification and a
guarded source cancellation check are still required before leaving repair.
