# Vibe-coded Stable backport for an apparent VS Code terminal-list resize bug

Independent branch: `stable/fix-terminal-tab-list-transient-resize-current`,
directly based on raw Stable `08d4889f9ec4a1685d257b9b95de036c8e1ce1e5`.
Its preserved test-only branch is
`test/stable-terminal-tab-list-transient-resize-current`, revision
`4f3fe34c6778ed4234e03817cc806df02a202269`.

All six left/right/default/narrow/saved-width source regressions reproduced
the unnecessary equal-split resize on unchanged Stable production code.
Run `source-stable-tab-list-red-20260909-r1` completed September9,08:50:45UTC;
typecheck, layers and transpilation passed before the intended resize
assertions failed. This is expected product RED, not a harness failure.

The Insiders change `bea1e03ff38b1e09c1869432e83aac9bdc0a88b2` applied without
production or test adaptations. Both full34-check Insiders integration GUI
lanes passed before this backport. The underlying Readline defect, native
GUI reproducer, exact upstream PR head/base results and two research gates
remain documented in this branch's cursor regression/diagnosis/search files.
No system shell/library changes or other terminal-restoration fixes are included.

Stable source and both packaged focused GUI gates are pending. The combined
Stable suite, fresh Windows freestyle and exact personal installation tests
are separate requirements; this independent branch is not a release.

September9 update: source84b23ed04cae9c3f41160b4448a9305d4c3de62c passed
08:56:38UTC (1193Electron/15pending,10storage,2API checks, typecheck/layers/
transpile). Matching Linux desktop package passed09:15:38, and local focused
native cursor GUI passed09:18:14 with own smoke and cleanup,44→44, same
scale and complete prompt. Final original PNG SHA256
0b3e31f5f72528c813152ec15b01c62d877f3dc22e6a8d4db7fbdb1b5f774a1b.
Evidence directories: source-stable-tab-list-fix-20260909-r1,
build-stable-tab-list-independent-linux-20260909-r1,
stable-tab-list-independent-focused-local-20260909-r1. Windows is pending.
Separately, the profile backport exposed a known Stable disposal bug already
fixed by upstream PR333397 in Insiders; keep that investigation/backport
separate and do not remove any assertion to obtain green.
