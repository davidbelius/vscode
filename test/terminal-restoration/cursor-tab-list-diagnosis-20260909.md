# Vibe-coded diagnosis of an apparent VS Code cursor/resize bug

Branch: `diagnose/terminal-cursor-tab-list-resize-current`, direct base current
Insiders integration `966d68056426fd743750419c9b876f13e4422486`.
No production change or acceptance claim is included in this diagnosis.

## Established boundary

The cursor displacement is emitted by Bash/Readline, not invented by the
Windows canvas. Exact PR334344 head and base remote ptyhost traces both show
the original44-column prompt followed by eight literal backspace bytes after
the widths85→43→75. The original captured Windows GUI lands at column36.
The local passing control has89→45→79 and no eight-backspace suffix. The
intermediate43-column allocation crosses the prompt's wrap boundary;45 does not.

Source trace:

1. `TerminalTabbedView._refreshShowTabs()` adds the newly visible list.
2. `_addTabTree()` uses `Sizing.Distribute`; SplitView first allocates the
   minimum list width, then redistributes the available width equally.
3. `_refreshShowTabs()` immediately calls `resizeView()` with the intended
   stored/default list width. The half-width allocation was transient.
4. `TerminalResizeDebouncer.resize()` forwards each size immediately for the
   short normal buffer used by this fresh Bash. RemotePty/TerminalProcess pass
   the distinct85,43,75 sizes to the Linux PTY. PR334344 does not change these
   three distinct values or prevent the redraw.

Exact existing log locations on ArchSurface:

- Base remote: `.vscode-server-oss-upstream-pr334344-base/.vscode-server-oss/data/logs/20260909T052123/ptyhost.log`, lines1081–1089.
- Head remote: `.vscode-server-oss-upstream-pr334344/.vscode-server-oss/data/logs/20260909T044629/ptyhost.log`, lines1195–1204.
- Base local: `native-cursor-tab-list-pr334344-base-local-20260909-r2/operator-state/user-data/logs/20260909T050633/ptyhost.log`, lines56–72.

## Shell-only reduction

`probe-cursor-resize-shell.py` uses its own Bash PTY, no VS Code, xterm.js,
node-pty, SSH terminal, tmux, extension, user startup file or typed command.
It supplies a controlled44-column prompt with optional correctly bracketed
OSC633 A/B markers, then replays the observed width sequences. Each child is
closed/reaped by that probe; existing shells are untouched.

The first controls in localeC did not reproduce, including expanded Bash
prompt escapes and the real shell-integration init file. This negative result
is preserved, not hidden. The actual failing VS Code shell hasLANG=en_US.UTF-8.
Using that locale reproduces **exactly eight backspaces** with both simple
markers and the real integration script, after the transient43-column width.
Inter-resize delays0.1ms,1ms and50ms all reproduce; therefore this is not solely
a race requiring very fast resize calls. Zero-delay ioctl calls can coalesce
SIGWINCH and avoid the intermediate redraw. Plain prompts without markers,
the local widths, and the sequence without43 columns have no backspaces.

The last OSC633 B marker is eight bytes long. This quantitatively matches the
upstream report's invisible-suffix-length displacement. Actual Arch packages:
`bash5.3.15-1`, `readline8.3.003-1`; `ldd /usr/bin/bash` confirms dynamically
linked `/usr/lib/libreadline.so.8`, not a private bundled Readline.

System binary SHA256575e03ac834b739349a4484de481abcd06a6f7193cefc795260a32a1943f20a5;
system Readline SHA256e860c46c8ec8a37d9ade7cc5eb75e6973a3bb12c8cdc50f849887f88095da200.

Evidence: `evidence/cursor-resize-shell-20260909/` contains all recorded
expanded, integration, UTF-8 and integration+UTF-8 controls. These are causal
probes, not GUI acceptance or a substitute for either enabled test lane.

## Diagnosis-stage upstream research

Searched September9 for Bash/Readline SIGWINCH, invisible prompt runs and
terminal widening, and re-read VS CodePR334532's complete claims/limitations.

[Readline report, August10](https://www.mail-archive.com/bug-bash@gnu.org/msg36225.html):

problem: Widening a previously wrapped prompt with multiple invisible runs moves the cursor left by the last run's byte length.
similarity: Our shell-only UTF-8 reduction emits eight backspaces, exactly the length of its final invisible marker.
difference: The report uses a colored Readline prompt and tmux sizing, while ours uses Bash OSC633 markers and direct PTY ioctls.
verdict: same bug (matching boundary conditions and exact suffix-length displacement; upstream-fix shell and Windows GUI controls pass).

The [maintainer's reply](https://www.mail-archive.com/bug-bash@gnu.org/msg36226.html)
points to the May report and an existing development fix. The
[reporter's follow-up](https://www.mail-archive.com/bug-bash@gnu.org/msg36227.html)
confirms Bash commit1e9f5e10b2. Read the actual upstream code as well:
Readline devel commit`b72c50e04af0988724c1595e7a2e9697f1ab6eeb` removes the
width guard around `_rl_reset_prompt()` in `_rl_redisplay_after_sigwinch()`.
It refreshes cached prompt-line/invisible-character arrays even when widening
makes the prompt fit. Its exact parent is`1e751bacbf82f14e921a74f8593cbd353ba24830`.
Other changes in that upstream commit are retained for an exact-head control;
do not present the entire commit as an isolated one-line experiment.

The official source is `https://https.git.savannah.gnu.org/git/readline.git`.
Exact head/base private builds and the same shell probe are recorded below.
No global library replacement, shell change, system package install or personal
profile mutation was used.

Update03:50UTC: both private builds now pass, with the documented
`--with-shared-termcap-library` option and an ELF dependency check. Failed
base attempts03:45:54 (undeclared termcap symbols) and03:47:23 (misspelled
configure option) remain failed; fresh base r3 and head completed with exit0.
The loader and `/proc/CHILD/maps` verify the actual private library in each
probe, not just an environment intention.

- Parent1e751ba librarySHAed93de56bb371762063ffbf241b08be4774fa4d7a16b6a75cd948ed86cb856e7:
  same eight-backspace RED at1ms and50ms; zero-delay/some short-delay signals
  coalesced. Other controls do not emit backspaces.
- Headb72c50e librarySHA295fda4aa85a724eca51ed4d4692f385989d4992ba3e91eaf064318440954eb8:
  all24 controlled cases emit no erroneous backspaces, including the previously
  failing UTF-8 marked prompt with1ms and50ms delays.

Full results are `cursor-resize-shell-upstream-base-20260909-r1.jsonl` and
`cursor-resize-shell-upstream-head-20260909-r1.jsonl`. This verifies the
upstream dependency repair at the shell boundary. A fresh raw-production
Windows GUI control will select the private library only in its test workspace
through native Settings, then repeat the unchanged GUI regression. No system
library or test-harness assertion is replaced to turn the old result green.

## Actual Windows GUI dependency control —04:23UTC

Fresh native operator `native-cursor-readline-head-windows-20260909-r2`
passed its own four-cycle Windows mouse/keyboard smoke. After the shortcut
repair qualified in both enabled GUIs, the native Workspace Settings UI was
used to select the private fixed Readline prefix through
`terminal.integrated.env.linux.LD_LIBRARY_PATH`. The scope was visibly
Workspace, not User or Remote. No terminal existed before the experiment;
the default profile remained ordinary Bash. JSON edits were typed in the
visible editor, saved with native Ctrl+S, then both settings editors closed.

The unchanged cursor testSHAe0518419495ad056d94094fdfa67070f64e8de15931c691c2e2bc57ace31460b
passed at04:23:38: cursor44→44, prompt fits, display scale unchanged. The
existing system-library Windows control was44→36. Both new Bash processes,
2441258 and2441322, had this exact workspace as cwd and mapped
`readline-cursor-head-20260909/prefix/lib/libreadline.so.8.3`; their actual
`/proc/PID/maps` lines are retained. The loaded file has the already qualified
head hash295fda4aa85a724eca51ed4d4692f385989d4992ba3e91eaf064318440954eb8.
System Bash and Readline hashes are unchanged from the baseline above.

The original physical Windows screenshot from receipt
d373ebe52b044717b1df2fbfad536227 was reopened at original resolution:
the complete prompt ends in `$` followed by the cursor, not a cursor inside
the directory name. PNGSHA43ed94c716f20c6616971e3695ff865aded9d3ae4024b8f2eed44a19f3b1face.
Evidence is `evidence/native-cursor-readline-head-windows-20260909-r2/`,
including exact input receipts, observations and native screenshot metadata.
Scoped cleanup completed04:25:37; controller2435246/start39079634 and
operator2437576/start39093747 are gone. This is a dependency-control pass,
not a new accepted VS Code candidate or final freestyle pass.

[VS Code PR334532](https://github.com/microsoft/vscode/pull/334532) reduces
redundant dimensions and increases large-buffer horizontal debounce. It
explicitly does not claim to fix all wrapped/marked prompt cases. Our known
failure has three distinct sizes and a small buffer, and reproduces with50ms
between ioctls outside VS Code. Do not adopt this PR as a Readline fix or treat
its untested GUI effect as passing. PR334344's exact GUI head/base comparison
is already complete and negative; see the regression-stage search document.

Additional post-control searches on September9 used the exact terms
`site:github.com/microsoft/vscode "terminal" "tabs" "Sizing.Distribute"`
and `site:github.com/microsoft/vscode "terminal tabs" "cursor" "resize"`.
No credible issue/PR claiming the transient terminal-list allocation fix was
found; unrelated search hits were not added to the issue inventory. Re-read
PR334532 at head211fad5: its changes still concern unchanged dimensions and
large-buffer debounce, not this distinct-width/small-buffer path.

## Next decision

The existing upstream Readline fix has now passed the actual Windows GUI
regression. The remaining VS Code-side improvement is narrowly scoped:
revealing the terminal list should allocate its stored/default final width
directly, without briefly shrinking the live terminal to half the panel and
growing it again. Add a source regression for that invariant on the existing
isolated test branch before any independent production change. This avoids
the demonstrated trigger without requiring a private library in the user's
setup; it is not a general fix for Readline under arbitrary user resizes.
Any VS Code change still needs an independent Insiders fix, both GUI lanes
with the original system library, full integration gates and Stable backport
gates. No release, new personal setup or goal completion is established.
