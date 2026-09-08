# Original launch metadata after successful terminal reattachment

Vibe coded bug fix for an apparent VS Code bug. Insiders-only candidate;
not yet GUI-accepted, backported, or installed for personal use.

Independent branch: `fix/restored-terminal-launch-metadata-current`, direct
upstream base1512d0c4bf14ee644cf3e8617930beae20999e00.
Production fix commit: `48c8f985e1132fd2ab7a42e97052a6ed185a8f05`.
Regression branch: `test/restored-terminal-relaunch-profile-current`.
Diagnosis branch: `diagnose/restored-terminal-relaunch-profile-current`.

See the accompanying regression and diagnosis notes for GUI screenshots,
the complete action sequence and both upstream issue/PR research gates.
Diagnosis notes describe the pre-fix investigation, not current fix status.

## Change

- Native TerminalProcess answers the existing ResolvedShellLaunchConfig
  property with its original launch configuration rather than shellType.
- Successful attachment refreshes that property over the existing local or
  remote channel and publishes it before starting/replaying the attached PTY.
  The healthy process is not recreated. URI-valued cwd is revived across IPC.
- TerminalInstance adopts the command and environment policy without changing
  the user's name, icon or color. Existing process ownership/layout fixes remain
  independent; no new Terminal Sessions dependency is introduced.
- Disposal during the metadata request cannot start/publish the old process.
  Unavailable legacy metadata does not tear down an otherwise valid attachment;
  this compatibility path is not a substitute for matching-server acceptance.

This corrects the successful-attachment path. The previously implemented
missing-PTY fallback fixes remain separate and still require their own tests.

## Source evidence

Unmodified-upstream production code plus tests at8f69ea88c04:
`~/source-restored-terminal-relaunch-red-20260908-r5`, completed07:22:13 UTC.
Compilation/layers/transpilation pass; 1197 Electron tests pass, 15 pending,
four new assertions fail: backend property, local/remote consumer transfer,
and environment-policy adoption without changing a renamed tab.

Independent fix48c8f985e11:
`~/source-restored-terminal-launch-metadata-fix-20260908-r1`, completed07:27:06.
Compilation, layers, transpilation, 1208 Electron tests (15 pending) and
10 desktop-storage tests PASS. Added controls cover four unavailable-metadata
responses, ordinary new-process creation, metadata/start ordering with URI cwd,
and disposal during the request. No harness/cleanup failure; controller/child
identities verified gone. Workspace evidence contains both complete run logs.

These are Terminal Sessions-free source checks. Required packaged GUI tests
remain: native panel-only Reload→Relaunch and the original editor round trip,
all existing regression/stress gates on local and Windows→SSH, Stable
backport/full matrices, fresh Windows freestyle, and exact personal handoff.
Linux→SSH remains SKIPPED (user-disabled). The missing-PTY coverage audit and
Stable-only readiness-guard composition audit remain OPEN.

## Integration/package checkpoint

Integration `f884968bbeeffc1c7bc850ff14c5b2d1a0393ce7` retains cd2813 and the
independent fix48c8. Source validation passed07:33:46:1256 Electron tests,
15pending,11 storage tests plus compilation/layers/transpilation.
Linux desktop packaging passed07:50:04
(`~/build-launch-metadata-linux-20260908-r3`); matching server packaging
passed07:54:35 (`~/build-launch-metadata-server-20260908-r1`). Both have exact
product/runtime hash receipts in workspace evidence. The matching isolated
server is installed with verified Terminal Sessions0.22.2; native GUI cases
disable the extension.

New local GUI smoke passed07:57:10. The three focused native cases are in
progress under `~/launch-metadata-focused-local-20260908-r1`; check controller
identity/status, not this timestamp, before acting. No focused/full GUI pass
or Stable backport is claimed. Windows source cache copy passed09:56:03+0200
(07:56:03UTC), with zero failed files; canonical archive application is the
next preparation task, not yet a Windows package.
