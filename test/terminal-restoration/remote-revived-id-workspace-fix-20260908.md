# Vibe coded bug fix for an apparent VS Code remote revival bug

Independent branch: `fix/remote-revived-id-workspace-current`.
Direct upstream base: `1512d0c4bf14ee644cf3e8617930beae20999e00` (Insiders).
Regression commit: ce83adec0ef (same test as upstream-based RED2676994f6ac).
Production correction: `dae0b2f2f8f9517efcb0a9bab6938313aaad6543`.

RemoteTerminalChannelClient sent only the old PTY ID when resolving a revived
process. Both server forwarding layers expect `(workspaceId, id)`, and the
PTY service indexes revival mappings by workspace. The one-line correction
sends the workspace ID before the terminal ID. It does not change the server
signature, process lifetime, GUI layout or default profile selection.

The independent source regression was RED on unmodified upstream. A native
Windows GUI reduction reproduced loss of the original tmux attachment after
restoring a panel terminal, moving it to an editor and normally restarting
again. No Terminal Sessions commands were involved. That GUI reduction also
revealed inconsistent stored launch metadata; this correction is not yet
claimed to solve the separate actual-missing-PTY fallback question.

The regression and diagnosis branches are separate. Both required upstream
searches found no credible PR for the demonstrated two-argument mismatch.
[PR151852](https://github.com/microsoft/vscode/pull/151852) is the relevant
historical introduction, not a candidate fix for this later contract mismatch:

problem: Terminal editors did not revive after quitting and reopening VS Code.

similarity: It introduced the same remote old-to-new PTY lookup.

difference: Its client and server intentionally used a one-argument signature, before the workspace-scoped contract.

verdict: not same bug (historical introduction, merged July2022)

Exact inspected head:575c29b9def73055355f2022d3626c384ed7f913. No upstream PR
test pass is claimed. Detailed GUI evidence and both research gates are kept
in the workspace issue directory and test/diagnosis branches.

Guarded independent source validation r3 passed at2026-09-08T04:38:52Z:
typechecking, layers, transpilation,1198 Electron tests/15 pending and10 desktop
storage tests. It includes the previously RED workspace-ID regression, now
GREEN. Evidence: `evidence/source-remote-revived-id-workspace-fix-20260908-r3`.
This complete run supersedes the earlier interrupted attempts, whose original
failure/interruption records remain preserved.

The separate integration branch adds this correction and regression to08c61,
commitcd2813d0f10. Its validation remains separate. No integration GUI
acceptance, Stable backport, release package or personal handoff is claimed.
