# Vibe coded Stable integration of apparent terminal-restoration bug fixes

Candidate: `50faeb0d141850041688e5fc8f8f97bc05938517`, branch
`stable/integration-terminal-restoration-verified-backports-current` in the
canonical `/workspace/vscode_repo` (linked worktree under `/home/dev`).
This document records source and partial GUI qualification, not release acceptance.
No user fork was pushed to GitHub; the ArchSurface build mirror has the branches.

## Composition and independent backports

The base is the previously accepted twenty-fix Stable integration6129346e66b019488298d302166b9c32ed292259.
The following independent branches each base on unmodified Stable08d4889f9ec4a1685d257b9b95de036c8e1ce1e5,
not on another terminal fix. They retain already-validated Insiders behavior:

| Independent Stable branch | Source commit | Latest full source result (UTC) |
| --- | --- | --- |
| `stable/fix-terminal-revive-live-process-current` | `3c540d7b02a7e192b27838f354df367697b55348` | September8 16:08:44:1194 Electron/15pending +10storage |
| `stable/fix-terminal-editor-pending-attachment-current` | `ecc7477920a4a3e975f4c681caa9a2b29fd3faa0` | September8 16:10:46:1195 Electron/15pending +10storage |
| `stable/fix-terminal-panel-incomplete-revival-paired-current` | `3a4f4d2c825674b8d2e8702fa8479826daf619b8` | September8 15:38:31:1200 Electron/15pending +10storage |
| `stable/fix-remote-revived-id-workspace-current` | `8b689c1eb5079280f601ba483846dae8705b3a64` | September8 15:41:17:1188 Electron/15pending +10storage |
| `stable/fix-restored-terminal-launch-metadata-current` | `6f6df950064cd3e343b0773b847ffe35d49d4bca` | September8 15:44:11:1198 Electron/15pending +10storage |

Each run also passed typechecking, layer checks and transpilation. Full logs,
source identities, start/exit receipts and preserved failures are under the
workspace `evidence/source-stable-*-20260908-r*` directories. Completed source
controllers/children were independently observed gone. The integration50fa
passed the same stages at16:05:57,1250 Electron/15pending +11storage, in
`source-stable-verified-backports-20260908-r2`. R1 failed staging and remains
counted as harness evidence; repair1601 was qualified by r2.

The live-process and pending-editor branches previously omitted their Insiders
source tests. Those exact tests are now retained on each independent Stable
branch, including real child-process lifetime/collision coverage and pending
editor disposal/task/readiness cases. The integration also retains the existing
remote shell-launch-details and static-title serialization assertions; a large
test count alone was not used to infer that these tests were present.

## Backport/composition corrections, not new upstream bugs

The old unaccepted5c2 integration included broad ordinary-terminal readiness
experiments. Real local and Windows GUI controls proved that an intentionally
nonpersistent neighbor could then suppress the valid persistent layout.
The new combination excludes those experiments while retaining the original
narrow restored-attachment guard and adds the neighbor regression alongside
the existing pending-attachment assertions. Stock Stable and Insiders controls
and both research gates are documented in the neighbor diagnosis/research notes.

The old independent Stable paired-state backport separately published layout
before cancellable process serialization. It omitted the optional-layout API
and the real remote-backend source tests despite identical upstream interfaces.
Independent RED0a15, diagnosisfe39, unchanged Insiders control8996 and corrected
backport3a4 establish that cause and the faithful repair. Both upstream research
gates found no credible solving PR; no competing Insiders fix was invented.

These are two confirmed defects in our downstream backport/composition, not
two additional upstream VS Code bugs or Terminal Sessions issues.

## Production parity audit

Compared every production path changed by accepted Insidersf884 against this
Stable integration, accounting for unmodified1512d0c4bf14ee644cf3e8617930beae20999e00
versus08d. All terminal/storage/extension-service/workspace-service fix paths
match exactly or contain only the upstream release delta. In particular,
TerminalService, RemoteTerminalBackend, TerminalEditorSerializer and both
platform terminal process implementations match the validated combination.
Insiders' generated Monaco DiffEditorViewMode declaration is unrelated to
terminal restoration and is not required by Stable's unmodified editor API.

The serializer static-title name line was initially omitted in an unfinished
merge and restored before committing. The old5c2 package already had that
line: this was not another observed package defect. Preserve this correction
rather than inflating the issue count.

## Remaining acceptance gates

Matching Linux desktop/server and Windows packaging now pass. All11 focused
GUI cases and the native nonpersistent-neighbor control pass in both enabled
lanes. Windows focused r1 completed17:48:48UTC,1673.7seconds, with clean
process exit and inspected final frames. The immediate-close first/no-input5s
images match SHA256c5cebc43af7e86ce00b945e9be4fa0c733cc768378729c31b02196cd80f43cd9
and show complete panel/editor prompts. Evidence is retained under the
same-named workspace directories. Windows setup repair1645 is qualified; its
failed attempts and corrected bootstrap/signing checks remain documented.

The full local32-case suite plus its own GUI smoke passed18:22:19UTC in
`~/stable-verified-backports-full-local-20260908-r1` (1951.0seconds). All run
processes exited, with no new harness/product failure. Final evidence is copied
to workspace; relevant final screenshots were inspected, including matching
first/no-input5s early-close frames showing complete editor and panel prompts.

The full Windows-to-SSH r1 is live under
`~/stable-verified-backports-full-windows-20260908-r1`; its GUI smoke passed
18:30:29UTC. This is not yet comprehensive Windows acceptance. Remaining:
complete that suite, then fresh Windows freestyle with Terminal Sessions0.22.2;
then exact personal installation testing and recoverable handoff.
Linux-to-SSH is skipped by the user's override.
No current personal installation/profile has been replaced.

The initial panel-paint allegation was withdrawn16:25UTC after reopening the
unchanged original screenshot, verifying its hash on both machines and seeing
the complete prompt. It is not an unresolved rendering bug or another fix.
