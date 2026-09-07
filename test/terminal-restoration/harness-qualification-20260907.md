# Vibe coded GUI regression harness hardening — 2026-09-07

Tooling branch: `tooling/terminal-restoration-harness`, owned by
`/workspace/vscode_repo`; worktree `/home/dev/vscode-harness-runtime`.
No VS Code production source is changed on this branch. It also carries
forward the current workspace scenarios into the canonical repository; the
diff against the older branch base is not solely today's runner changes.

## Verified results

- 29 shared-runner tests passed locally and on ArchSurface.
- 7 Windows input tests, 3 scoped local-helper cleanup tests, 7 desktop
  observer tests, 6 Windows process-scope tests passed. Shell checks passed:
  graceful close 4 cases, scoped stop 6 cases, topology matching 9 cases.
- The real Windows build wrapper passed four small PowerShell fixtures
  (documented in `master-workflow-progress.md`); this is not a VS Code build.
- Local GUI smoke passed in `~/harness-local-smoke-20260907-r3`.
  It used the explicitly pinned older Stable 6129346 package solely to
  qualify the local adapter. The newer 5c2e8e2 local package is still missing.
- Windows → Remote SSH GUI smoke passed in
  `~/harness-windows-smoke-20260907-r4`, with matching 5c2e8e2 client/server
  and checked remote extension code. The native smoke disables Terminal
  Sessions and asserts only input/lifecycle behavior.
- Both smoke tests used native keyboard and mouse input to open README.md,
  inspected the GUI, captured screenshots, closed the original desktop
  normally, reopened, and repeated. Screenshots were visually inspected.
- The preceding old Windows suite passed all 26 cases in
  `~/vscode-windows-remote-full-5c2e-r2-20260907-185305`. It is separate
  evidence, not a full-suite pass through the new controller.

Workspace smoke screenshots and metadata:
`evidence/harness-qualification-20260907/`.

## Infrastructure failures preserved and corrected

1. Windows r1: script execution was blocked. The runner now supplies a
   process-local PowerShell execution-policy flag, without changing the
   account or machine policy.
2. Windows r2: cmd.exe parsed a forward-slash result-file path as syntax.
   Result polling now asks the same Python helper to read its own JSON file,
   eliminating the additional shell/path interpretation.
3. Local r1: resolving the virtualenv Python symlink chose system Python,
   losing X11 dependencies. Configuration retains the requested executable
   path; a real temporary virtualenv test guards this.
4. Local r2: an orphaned dconf watcher retained the debug-port listener after
   a proven normal desktop exit. The harness now captures only same-user
   watchers parented by the scoped desktop and holding that listener, then
   retires those recorded processes after normal exit. It verifies process
   identity and uses pidfds; it never forces a live desktop to make the
   graceful-close assertion pass.

The r2 runs were deliberately interrupted after preserving their diagnosed
harness failures; none was counted as a product failure or a passing run.

## Remaining gates

Basic harness qualification passed. A full comprehensive matrix through the
new frozen runner remains to be completed. Existing native and extension
regression invariants remain required; smoke checks do not replace them.
The newer local product package, all remaining Insiders/Stable acceptance
gates, and the outer Windows freestyle round are not complete. No personal
installation has been replaced. Linux → Remote SSH remains user-disabled.
