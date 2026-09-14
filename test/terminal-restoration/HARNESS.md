# Reproducible GUI harness

The canonical entry point is `scripts/run-restoration-matrix.py`. Local and
Windows → Remote SSH use the same existing GUI scenarios. Release lines and
builds are data in a candidate manifest, not copied shell environments. Linux
→ Remote SSH remains disabled at the user's request.

Prescribed execution is delegated to a **GPT-5.6 Terra / medium** worker under
the standing September9 user instruction in `AGENT.md`. The parent owns test
design, diagnosis/repairs, research, freestyle and final acceptance. Supply
exact pins, commands, evidence paths and expected results; one worker owns a
run's launch/monitoring/cleanup. It escalates unexpected failures without edits
or blind retries. Parent reviews decisive evidence and maintains the existing
failure ledger and resource/GUI safeguards. Do not duplicate the worker's
controller or reset a running job merely to transfer ownership.

The pending candidate gates and historical personal-installer safeguards are
listed in `current-candidate-release-checklist-20260908.md`. A passing harness
qualification is not product acceptance or permission to advertise an older
payload installer as installing a newer candidate.

Remote server installation must satisfy the actual desktop product used by
Remote-SSH, not merely contain a matching `product.commit`. The bootstrap
looks up the desktop's `serverApplicationName` beneath its
`serverDataFolderName`; an OSS package may need a relative branded launcher
alias. Preflight verifies that the bootstrap and declared CLI resolve to the
same installed payload and that the client data folder matches the manifest.
It also uses the packaged server's Node to load `vsda` and validate a fresh
signed challenge. A bare copy of a source-built server omits compatibility
steps performed by `install-stable-matrix-server.sh` / its Insiders counterpart
and is not a qualified Remote-SSH installation. Do not run those historical
copying installers over a live installation; stop only scoped test processes,
preserve existing payloads and verify identities before replacement. Neither a
connected status label nor a successful CLI version check proves the signed
remote filesystem connection; the real GUI smoke must pass as well.

Run these on ArchSurface as `vscode-patch-agent`, using the staged workspace
scripts. Always choose a fresh evidence directory:

The workspace stores scripts under `scripts/`; the current ArchSurface staging
directory is flat. On ArchSurface run
`python3 ~/vscode-terminal-editor-restoration-issue/run-restoration-matrix.py`,
without inserting `scripts/`. Invoke staged shell helpers as
`bash ~/vscode-terminal-editor-restoration-issue/install-insiders-matrix-server.sh ...`;
do not assume a previous file transfer preserved executable permissions.
Copy scripts with their modes when staging, and inspect the resolved entry
point before invoking a long-running job. Do not create a second controller
because an observation command failed.

For new container-originated maintenance handoffs, use
`scripts/archsurface-maintenance.py` with absolute pinned `--config`,
`--request` and fresh `--evidence-dir` arguments. The driver selects SSH,
checks the actual Arch hostname/user, verifies helpers and retains raw stdout
and stderr. Do not ask a worker to choose between a container command and an
Arch absolute path. The workspace sample configuration contains key *paths*,
never key material. Supply imported dependencies explicitly in the request.

For detached Windows build/copy work, assign a live
`watch-windows-task.py --manifest ... --manifest-sha256 ... --task ...
--last-run-time ... --evidence ...` process on Arch, using the exact observed
LastRunTime. Its thirty-second observations survive transient query failures;
its PID/start identity and raw samples are retained. It does not stop jobs:
the assigned worker must act on resource alerts under the existing scoped
intervention rules. Do not use an invocation timeout as proof of job exit.
GUI matrices retain their existing controller, not this scheduled-task watcher.

For standalone Linux preparation/installer actions, explicitly deploy the
workspace helper and use `run-verified-helper.py --script ABSOLUTE_PATH
--sha256 WORKSPACE_SHA --interpreter /usr/bin/bash -- ARGUMENTS`. Add each
imported helper with `--dependency SHA ABSOLUTE_PATH`. Missing or changed
staged files must prevent dispatch, not be discovered after other mutations.
Use `assert-file-unused.sh` for read-only file-use checks: never interpret
fuser status1 alone as unused, because usage/inspection errors can share it.
See the retained preparation repair0940 and their failure-injection fixtures.

For Windows build/copy tasks, use `query-windows-build-task.ps1 -TaskName ...
-Log ...`. It obtains actual task state first and reads only a bounded shared
log tail. Missing/exclusively locked logs produce a separate `logWarning`,
not a fictitious stopped build. Its plain-string JSON avoids PowerShell
provider-metadata expansion. Run `test-query-windows-build-task.ps1` on Windows
when changing this observation boundary.

Background build/copy tasks use `start-windows-build-task.ps1` with S4U logon
on a non-interactive desktop. A hidden elevated console can still take
foreground ownership on an interactive desktop and prevent both input and
scoped GUI cleanup; hiding alone was insufficient. GUI launch/input tasks
remain interactive. Preserve failed attempts; do not replay input blindly.
Use `inspect-windows-input-desktop.py` in a one-shot interactive pythonw task
for input-free ownership diagnosis. See `harness-background-console-20260909.md`
for the original evidence and `harness-repair-cycle-20260909-0535.md` for
the recurrence and real Session0/cache/subprocess/HTTPS plus GUI qualification.
S4U does not establish authenticated network or encrypted-file access.
Recheck free disk space after copying/installing packages and before starting
a GUI run; an older pre-install sample does not satisfy the evidence-space gate.
Latest September 9 override: if ArchSurface has **less than 100 GB available
(100,000,000,000 bytes)**, stop scoped workflow jobs and let the parent reclaim
space autonomously from verified unused workflow artifacts/caches. Preserve
unique source, dependencies in use, profiles and irreplaceable evidence. If
safe cleanup still leaves less than 100 GB, poll every 60 seconds and resume
automatically once the threshold and the next job's budget are satisfied;
do not wait for routine user confirmation. Log recovery and interrupted runs.
Before space-growing work, budget the threshold plus peak additional writes
and a 10 GiB safety margin; warn at 120 GB. Check actual destination filesystems
before each phase, after copies/installs and every 60 seconds during active
jobs. Include these checks in Terra handoffs. Legacy smaller helper limits do
not satisfy this workflow gate. See `WORKFLOW.md`, "Host disk-space floor".

In the canonical Git repo these files live directly in
`test/terminal-restoration`; from that directory omit the `scripts/` prefix
in the examples. The workspace/staged copy retains its `scripts/` directory.

```bash
python3 scripts/run-restoration-matrix.py harness-candidates/stable-complete-current.json \
  --lane windows-remote --mode preflight --run-root "$HOME/harness-check-$(date +%Y%m%d-%H%M%S)"

python3 scripts/run-restoration-matrix.py harness-candidates/stable-complete-current.json \
  --lane windows-remote --mode smoke --run-root "$HOME/harness-smoke-$(date +%Y%m%d-%H%M%S)"

python3 scripts/run-restoration-matrix.py harness-candidates/stable-complete-current.json \
  --lane windows-remote --mode full --run-root "$HOME/restoration-windows-$(date +%Y%m%d-%H%M%S)"
```

Use `--lane local` for the local matrix. Full mode requires its own fresh smoke
pass before it runs the existing comprehensive suite. A smoke pass is **not** a
restoration acceptance pass. The inner Insiders/Stable gates and the outer
Windows freestyle gate in `AGENT.md` still apply. A manifest describes a
candidate; its presence does not mean that candidate passed.

Full mode also requires an explicit `server_probe` with `root` and
`transport_source_repository`. This wires the packaged pty-host regression
into the dispatcher for both lanes, covering ordinary creation and the
persistent-profile recovery payload. The transport repository supplies only
the compiled IPC caller under `out`; it is not the server under test. Pin and
record that caller's provenance/hashes separately from the candidate server
product identity. A missing probe cannot silently omit this full-suite gate.

For a focused regression run, use `--mode focused --case native-drag-location-race`
(repeat `--case` for additional exact names). It uses the same preflight,
frozen inputs, GUI smoke, dispatcher and cleanup as full mode. Unselected cases
are explicitly skipped, unknown names fail, and `acceptance_passed` remains
false even if all selected cases pass. Full mode does not accept case filters.

Native-only focused runs, native operators and GUI-smoke runs do not read,
validate, copy, export or require an installed Terminal Sessions payload.
The manifest can retain the shared full-suite extension pin, but these modes
record `terminal_sessions_required: false` and `extension: null`, omit
`extension.vsix` from the run snapshot, and omit `VSCODE_TEST_EXTENSION_VSIX`
from the adapter. Full/preflight mode and focused runs containing extension
cases retain all VSIX/installed-code checks. This removes a former setup-only
dependency: older native runs disabled the extension in VS Code but still
validated/copied its package during common preflight. Four boundary tests and
real native GUI requalification cover the corrected separation.

For long runs use the runner's `--detach` option, not an ad-hoc `nohup`/PID-file
wrapper. It allocates a sibling `<run-root>.controller.log` before starting
the controller and waits for its identity-checked preflight receipt. The
controller alone creates the fresh run root. Immediate preflight failure is
returned to the caller; a started receipt means only that preflight passed,
not that smoke or acceptance passed. Reusing a run root or log is rejected.

Windows runs also get distinct user data under
`<state_root>/runs/<run-name>/user-data`; keep it through that run's restarts.
The legacy dedicated profile supplies only the VM SSH-settings template, not
workspace/global storage. Shared helper mailboxes and extension binaries are
test fixtures, not the new user-data directory. New staged cases retain only
VM transport/compatibility settings and their explicitly supplied settings,
with dark theme and a large editor-title scrollbar. This prevents native
terminal defaults from leaking into a subsequent extension case. Restarts
without a staged case preserve existing settings exactly.

Visible profile menus may be in open shadow DOM. Inspect their rendered
labels/geometry recursively, but activate through native mouse input.
Session-index creation alone is not GUI readiness: wait for and click the
new visible terminal row before renaming it. Hidden list templates are not
terminals; visible blank names remain assertion failures.

When reporting a visual failure, identify the exact screenshot and hash, and
reopen it at original resolution before relying on a prior prose summary.
For a claim of absent terminal output, also run `screenshot_region.py IMAGE
--rect x,y,width,height` on the inspection host (Pillow required). Coordinates
are ORIGINAL image pixels, not resized chat-image or CSS coordinates. Record
the region, contrast threshold, foreground bounds/count and region hash;
the optional `--output NEW_JSON` never overwrites existing evidence. This
read-only check performs no OCR and deliberately returns `product_assertion:
null`: foreground pixels do not prove correct text or product acceptance.
With the JavaScript tool wrapper, preserve the native-resolution output hint
explicitly: `image(result.image_url, 'original')` after loading with
`view_image({path, detail: 'original'})`. Forwarding only the URL permits another
downscale in the output layer. On September9 a preliminary suspicion of two
rows in the three-terminal early-close frame was resolved by this explicit
forwarding: all three original rows are present. No test assertion or harness
attempt failed, and no missing-terminal defect was established. Keep such
preliminary uncertainty separate from confirmed failures; recheck original
frames before classification rather than adjusting the product or its oracle.
`document.body.innerText` omits terminal canvas text and cannot prove blankness.
Both the earlier r2 and23:07/23:19 descriptions on September8 misread full
prompts. Merely reopening at default resolution did not prevent recurrence.
See `harness-repair-cycle-20260908-2329.md`; preserve original errors/times and
explicit corrections. Do not modify a product to repair an inspection error.

```bash
python3 scripts/run-restoration-matrix.py harness-candidates/stable-complete-current.json \
  --lane local --mode full --run-root "$HOME/restoration-local-new-run" --detach
python3 scripts/harness-status.py "$HOME/restoration-local-new-run"
python3 scripts/harness-status.py "$HOME/restoration-local-new-run" --stop
```

`--stop` verifies PID and kernel process start time before requesting SIGTERM,
then observes cleanup and a terminal result. SIGTERM/SIGINT are recorded as
interruption, never a pass. Per-stage random ownership markers and pidfds
allow cleanup of owned descendants that escaped the original process group.
Shared tmux servers and their descendants are excluded from generic process
cleanup; scenario traps retain responsibility for their exact session names.
Windows uses the run-specific native stop hook before unregistering both
interactive helper tasks. A failed stop cannot skip the task cleanup attempts
or be hidden by a preceding test pass. If cleanup is still live at the stop
deadline, inspect that same controller instead of launching another run.

Native tmux session names also include the fresh case workspace's digest.
Ports alone are not an isolation boundary: a deliberately surviving remote
PTY from an interrupted run can remain attached while the next lane reuses
that port. Preserve the initial namespace in staged launch settings across
restarts and Save Workspace As, record it in the artifacts, and retain exact
per-session client-count checks. Never detach or kill an unrelated client to
make that assertion pass. Run `test-native-tmux-namespace.py` and
`test-tmux-client-counts.py` when changing this boundary.

Resolve a server CLI from its product metadata before moving or changing any
extension installation:

```bash
python3 scripts/resolve-server-cli.py /absolute/path/to/server/commit
```

Stable, Insiders and OSS can declare different `serverApplicationName` values.
The resolver, preflight and build-output validator use that exact name, require
an executable inside the package and never silently substitute a Stable CLI.
Validate the candidate/VSIX first and keep previous extensions recoverable.

A newly installed server is not automatically ready for a full Windows matrix.
After resolving its CLI, install the manifest-pinned modified Terminal Sessions
VSIX explicitly into `<server_data_dir>/extensions`, then verify the installed
code against that VSIX before full/preflight mode. A native-only focused pass
does not establish this extension prerequisite. Never add a TS requirement to
native-only regressions or silently auto-install from the read-only preflight.
See `harness-remote-extension-prerequisite-20260909.md` for the retained omission.

For a packaged Windows OSS client, `configure-packaged-windows-test.ps1`
disables copied `win32VersionedUpdate` branding: stock Electron cannot accept
the proprietary `appUpdate` path, even with normal updates disabled. Supply
the explicit test executable and full expected commit. The script refuses
official executables, mismatched commits and a running target, preserves
original product metadata, writes UTF-8 without BOM and is idempotent. It does
not change production JavaScript or the user's profile. Windows preflight
rejects an OSS package with this unsupported flag still enabled. The companion
PowerShell fixture tests run on the Windows test host.

For maintained Stable package compatibility, use the staged
`configure-stable-windows-remote-package.ps1` with its explicit RootName,
ExpectedCommit and official template path/hash. Do not inline the whole
configuration operation into the SSH command: even compressed encoded commands
have a finite safe limit. This helper verifies the actual completed package,
preserves original metadata, and records unchanged production payload hashes.
Run `test-configure-stable-windows-remote-package.ps1` on Windows when changing
it. See `harness-repair-cycle-20260908-1645.md`; a configured package still needs
real GUI smoke/focused/full acceptance and does not replace personal installs.

The same configurer also accepts explicit `-Quality insider` for the maintained
1.138.0 source line; Stable1.135.0 remains its unchanged default. Both modes use
the pinned official compatibility template and verify the actual package's
commit/version before mutation. Insiders declares `.vscode-server-oss` and
`code-server-insiders`, matching its installed Remote-SSH bootstrap. The fixture
suite checks both release lines and rejects an implicit Stable/Insiders mismatch.
Do not substitute unverified inline product edits for this shared configurer.

For an upstream PR on an older Insiders revision, pass `-ExpectedVersion` read
from that exact source commit (for example `1.137.0` for PR334344). Omission
retains the maintained release defaults; a wrong explicit version is rejected
before any metadata backup or mutation. The real Windows fixtures cover this
control. It does not authorize reusing dependencies from a different revision:
install the PR's lockfiles, test its exact head and base, and record both results.

## Build-output qualification

Before scheduling a large build, use the same runner with `--plan`, an explicit
task/source/manifest and proposed `--heap-mb`, omitting `--run-root`/`--detach`.
It only reports the current memory budget: it does not validate source, acquire
the build lock, release caches, start a process or pass a gate. Require its
512MiB advisory planning margin before scheduling; the real preflight remains
authoritative and can still refuse changed resource conditions. Requested heaps
are never silently clamped. A smaller explicit heap retains the same1GiB native
reserve and must pass a real build before being treated as qualified. Preserve
failed preflights and do not repeatedly retry an unchanged rejected budget.
See `harness-repair-cycle-20260909-0210.md`.

Build manifests must point to the actual generated `VSCode-linux-x64` output,
not a future archived-control path. Use a separate GUI manifest if retaining
the completed output under another name. Agreement is checked before starting
compilation, while final payload/hash validation still runs after packaging.

For a new test-only sparse linked worktree in the canonical workspace repo,
use `scripts/create_test_worktree.py REPOSITORY TARGET test/BRANCH FULL_BASE_SHA`.
It refuses existing targets/branches, initializes and materializes the index,
and verifies the exact clean upstream tree before task files are copied. A raw
`git worktree add --no-checkout` followed only by sparse patterns leaves an
empty index and can produce a first commit deleting upstream source objects.
Inspect the staged diff before committing. See repair1109 and
`test-create-test-worktree.py`; this does not authorize source branches in the
ArchSurface build mirror instead of the canonical repository.

Use `scripts/run-vscode-build.py` for pinned ArchSurface packages; it also
supports `--detach`. It checks actual core sources and lockfiles against the
manifest commit even for an archive tree with a synthetic Git HEAD (the
checked scope is recorded in `source-inputs.json`; this is not a whole-tree
attestation). Existing Node, cwd, memory-headroom and single-build guards apply.
Build environments discard inherited release/Electron overrides, pin quality
and source commit, and reserve `VSCODE_PUBLISH_COUNTER=0` for private Insiders
packages (never Marketplace publication). The counter satisfies the pinned
Copilot build's 0–99 prerelease contract. Only allowlisted nonsecret build
values are recorded in `build-environment.json`.
After the task exits successfully it requires the expected output directory,
client/server entry points, and matching product commit/release, recording
their hashes in `build-output.json`. Exit zero from gulp alone is not enough.
Local preflight reports a missing pinned desktop with the build command to
use; it never substitutes an older package. OSS packaging can omit branding
quality on either source line. Preflight verifies the exact commit plus the
version read from that pinned commit's `package.json`, and rejects an explicitly
wrong quality. An absent quality cannot establish Insiders identity without
that source-version evidence. Raw quality is retained separately. The actual
source files are compared using a temporary Git index populated from the
pinned commit, not the mirror's currently checked-out release-line index.

Harness boundary tests (intentional injected failures are not reliability
counter events): `python3 scripts/test-harness-runtime.py` and
`python3 scripts/test-harness-lifecycle.py`. These do not replace real GUI
smoke or matrix tests.

For source gates, the same guarded build runner supports `--task source-checks
--electron /path/to/bare-electron/code-oss`. It checks Electron's version
against the pinned source `.npmrc`, then runs typechecking, layer checks,
transpilation, the terminal/storage/extensions desktop Electron unit suites and
the Electron-only storage regression. Native shutdown intentionally bypasses
revival in the web runtime, so Chromium web tests cannot replace this desktop
gate. Each stage has a log/deadline and uses the
same ownership cleanup. This is supplemental source validation, not GUI
acceptance. Do not run its Electron window alongside a local GUI matrix on
the same display; run it while the GUI lanes are idle or while only the
Windows GUI lane is active, and keep the account's memory headroom guard.

Source diagnosis must respect Electron's no-unexpected-console-output rule.
Put captured facts in assertion messages, not console.log/warn/error calls
inside test modules: an afterEach failure can abort the rest of the suite.
Source preflight compares changed `src/**/*.test.ts` files to the manifest's
first `required_commits` ancestor using the pinned TypeScript parser, rejecting
new direct console calls while leaving comments, string literals, unchanged
upstream calls and standalone child fixtures alone. `test-diagnostics.json`
records the inspected scope; this does not replace the runtime output gate.

An archive checkout needs generated `.build/typings/electron.d.ts` as well as
both dependency trees and a matching bare Electron executable. Source preflight
verifies those declarations against the pinned `build/checksums/electron.txt`
and records their hash. Copy a checksum-matching cached declaration or use the
repository's normal preparation step; the preflight itself does not download
or install it. See `harness-electron-typings-repair-20260908.md`.

For reused/archive source trees, pass `--electron-typings-from /exact/cached/electron.d.ts`
to the source-check runner. It restores a missing declaration under the build
lock only after verifying its bytes against the pinned source checksum, records
the donor, and retains a matching existing declaration without rewriting it.
Unexpected existing contents and symlinked destinations are rejected; there is
no network download or automatic release/cache fallback. This removes the
manual copy that was omitted during the16:01 recurrence; see
`harness-repair-cycle-20260908-1601.md`.

Source-only checks may use a symlinked dependency cache; packaging must use
materialized dependency roots. Declare every linked root/build/remote dependency
donor in `inactive_build_cache_sources` even for source-only checks; the runner
validates the exact target before importing dependency code. Never assume
destination cache advice traverses external links. Package preflight invokes the real dependency
enumerator and rejects paths resolving outside the source tree before ASAR
packaging can fail. After staging large caches, check cgroup memory and release
only explicitly scoped inactive file-cache pages if needed; never raise the
memory limit. If headroom is insufficient, preflight performs one bounded
cache-advice pass over owned regular files in that source and its two exact
package outputs, skipping links/nonregular files. It records
`file-cache-release.json` and reapplies the original guard; persistent memory
pressure still fails. No global caches, file bytes, permissions or unrelated
processes are changed. A candidate that copies dependencies from another
inactive build tree must declare that exact absolute `src` path in
`inactive_build_cache_sources`. The runner verifies matching root/build/remote
dependency inputs and advises only the donor's dependency/generated-cache
directories before the destination, within the same overall deadline. It does
not follow links, discover arbitrary donors, evict their packaged controls,
or lower the original memory-headroom requirement. Verify those donors are
inactive before declaring them. The receipt records all advised roots.
See `harness-repair-cycle-20260908-0741.md`,
`harness-repair-cycle-20260908-0506.md` and
`harness-repair-cycle-20260908-0526.md`.

The shared PowerShell helper compresses larger encoded commands to stay below
Windows' command-line limit while retaining Unicode and error propagation.
If a payload still exceeds the bound, stage a scoped script file and invoke
its path. Do not inline arbitrarily large scripts or depend on stdin/EOF.
`prepare-cached-windows-source.ps1` supports this for verified build-cache
staging, using a separate explicit source-input manifest.

Windows cache copies must exclude root outputs by their absolute paths, never
bare names such as `out` that also match installed dependency runtime folders.
Use `copy-windows-build-cache.ps1`; its real Windows fixture reproduces that
failure and checks exact exclusions, success-code normalization and overlap
rejection. Reapply the pinned source archive after copying a baseline cache.

For exact Windows source staging, `stage-windows-core-archive.ps1` uses the
pinned embedded Python and `windows-source-archive.py`, not native tar's OEM
path decoding. It verifies the complete core inventory, including upstream
Unicode fixtures, and preserves old core/output trees before extraction.
The inventory crosses PowerShell5 as ASCII-escaped JSON; decode into a variable
before piping the array to Sort-Object. The real Windows multi-file/Unicode
fixture and traversal checks cover both boundaries. Keep failed staging trees
and receipts; do not overwrite them on a retry. See repair0954 for evidence.

Pin hashes for archived build inputs to the canonical `git archive` bytes,
not automatically to `git show` blob bytes: committed `.gitattributes` can
materialize batch files with CRLF. `git_archive_input_hashes.py` independently
compares the checksummed source archive with an export of the exact commit
and reports mismatches without modifying anything. Keep the runtime hash
checks byte-exact; do not normalize live files or update expected hashes merely
to whatever happens to exist on the test machine. See repair1023 and its three
fixture tests, including rejection of a real command change.

Stage cleanup retains direct Popen-child ownership even if that executable
sanitizes its environment, with bounded terminate/reap/escalation alongside
the existing descendant-marker checks. Cancellation must produce a final
interrupted or failure result, not leave a stale running status. See
`harness-direct-child-cleanup-repair-20260908.md`.

`harness-candidates/stable-source-fixture-checks.json` is for `--task
source-checks` only: it pins test-only revision ce33698d564 over package
candidate 5c2e8e2. Its diff contains two test files and their documentation,
with no production changes. The GUI package remains 5c2e8e2; do not relabel
it as the test revision or use this source-only manifest for GUI acceptance.

## Configuration and preflight

The JSON manifest pins the full commit, the commits expected in its ancestry,
Node executable, VSIX checksum, and explicit paths for each enabled lane.
The runner rejects unknown keys, missing tools/hooks, wrong Node versions,
incomplete integration ancestry, mismatched client/server product identities,
ambiguous or mismatched installed remote extension code, and invalid paths.
It does not silently fall back to a different executable, server, or newest
workspace database. Product labels and hashes are recorded as identity
evidence; they do not replace the source/build and regression gates.

Workspace database lookup requires exact identity, not a newest-file fallback.
For saved remote workspaces whose optional `workspace.json` is absent, it may
use VS Code's exact platform-specific workspace-ID calculation. Preserve the
Windows snapshot's JSON identity receipt separately and do not fabricate a
VS Code descriptor. Conflicting descriptors and ambiguous matches still fail.
The explicit native-profile-menu case checks panel names and session identity
after both Reload Window and GUI close/reopen; palette creation is separate
coverage, not a substitute for selecting `Persistent Session` in the dropdown.

Preflight is read-only apart from its fresh local evidence directory, so it can
inspect a candidate while another run is active. Smoke/full take the existing
shared matrix lock before changing any remote tasks or test state. A collision
reports infrastructure failure without stopping the other run.

The current Stable manifest expects a local client at the specified path. If
that client has not yet been built, local preflight must fail. Do not substitute
an old client to make that candidate's gate pass.

`harness-candidates/stable-local-harness-baseline.json` explicitly selects the
older, already packaged 6129346 local client for **harness smoke qualification
only**. Its result validates the local input/lifecycle adapter, not the newer
5c2e8e2 candidate or any pending product-restoration gate. Do not report a
baseline smoke pass as completion of that candidate's local matrix.

## Frozen runs

Every smoke/full run copies the scripts and VSIX into its own evidence root,
records SHA-256 checksums, and runs the copied scenarios. Script permissions
are read-only. Windows receives the same scripts in a new directory, verifies
the checksums, and gets new interactive task names that point into that
directory. The launch/input adapters, their imported Python modules, and the
task trampoline all come from that snapshot.

Never deploy into a snapshot or update shared Windows helper paths to repair an
active run. Preserve the failed run, fix the workspace sources, and start a
fresh run. Checksums are checked again before the matrix and after it ends.
Legacy Stable/Insiders main wrappers delegate to the common runner and require
the same manifest arguments; their former environment-only invocation is no
longer supported. Other generation-specific scripts remain historical evidence,
not entry points for new acceptance runs.

## Results and failure handling

Each run writes `candidate.json`, `preflight.json`, `adapter.json`, `events.jsonl`,
`status.json`, stage logs, the frozen harness, smoke screenshots, and the
existing matrix artifacts. The controller reports its live child PID and
current matrix case every 30 seconds. `passed`, `infrastructure_failure`,
`unresolved_failure`, and `interrupted` are distinct outcomes. A scenario exit
code alone does not establish whether VS Code or the harness failed.

Keep `master-workflow-log.md` as the compact UTC session ledger. On start and
verified completion, record every harness-improvement session, reopened cycle
and Terra assignment, plus major workflow stages. One short outcome and a
detailed-evidence link suffice; do not duplicate chat or raw logs. Separate
formal activations from isolated improvements and retries, retain failures,
and label uncertain backfilled times. The parent reviews and synchronizes it
with workspace/canonical/ArchSurface copies; see `WORKFLOW.md` for full rules.
Use one fully chronological table across all categories, with columns Type,
Start, Stop, Duration (mins), Outcome / evidence, ID. Put `REPAIR`, `STAGE`, etc.
first and ID last; use `MM-DD HH:MM` times without seconds, UTC/year stated once,
and precise times in evidence. Mark estimated durations and unknown/bounded
times; never invent missing intervals. Use embedded HTML for whole-row colors:
REPAIR red, IMPROVE amber, RETRO pink, TERRA blue, STAGE green, POLICY purple.
Retain readable text labels and usable table structure without styles. Keep
entries consecutive without empty rows; retain blank lines around sections.

User-approved connectivity wait loop: after goal resume, wait between 30-minute
Windows probe deadlines and resume pending gates when the host returns. Read
the existing timer's actual result to avoid duplicate probes. Expected offline
readings are monitoring, not new harness failures. This requires a live agent
session; see WORKFLOW.md and windows-connectivity-monitor.md.

Standalone Windows maintenance uses `scripts/invoke-windows-helper.py` with
the existing candidate manifest and a checksum-pinned JSON request. The request
contains the absolute staged `.ps1` path, helper SHA256, an explicit pinned
dependency list (empty for standalone helpers) and literal typed parameters,
including bounded hashtables for scheduled-build arguments. All private helper
dependencies are checked before the entry point can mutate state. Invoke its
absolute Arch path directly; do not reconstruct nested
Python/PowerShell strings, expand `$HOME`, add a `cd` step or invent timing tools.
The helper checks input pins before execution and preserves failure status;
it never retries. Keep full original stdout/stderr, not only summary receipts.
The literal-argument fixture tests quotes, dollar signs, parentheses, booleans
and integers through real Windows transport; wrong-helper pins must refuse
before invocation. See `harness-repair-cycle-20260909-1301.md` for qualification.

The master workflow has an **outermost harness-improvement loop**, surrounding
both the regression-first workflow and its Windows GUI freestyle loop:

1. Run the current master workflow until it passes or the harness trigger fires.
2. On the third harness failure within any rolling 30-minute period, pause
   scoped test execution, preserve evidence and report the failures. Diagnose
   and improve the harness, add focused regression/failure-injection coverage,
   and qualify the repair with affected environment smoke checks.
3. Complete any due comprehensive IMPROVE session below, then resume the master
   workflow automatically, rerunning interrupted/invalidated
   checks, and repeat. No routine user confirmation is required. Successful
   completion still requires all existing gates and a fresh freestyle pass
   on the same accepted candidate; harness repair is not product acceptance.

Continue normally with zero, one or two failures. Count actual failed attempts across
all enabled settings, including failed retries, using their timestamps.
Duplicate messages about one attempt count once; expected injected failures
and established product defects do not count. New runs, harness edits and
later passes do not reset the window. Preserve history across repair cycles;
do not wait for failures to age out. A qualified repair consumes its already
handled trigger, not its history: evaluate each new failed attempt against
that history, without repeatedly triggering on the old attempts alone.
Unexpected qualification failures count and keep the workflow in repair until
qualified. Preserve product assertions, exact GUI interactions, resource
limits and user-profile safeguards. Pause for the user only if necessary input
or authority is genuinely missing. This replaces the earlier pre-refactor
frequency comparison and stop-and-await-user rule.
See `AGENT.md` (the repository copy is `WORKFLOW.md`) for the full rule.
This loop is executed by the agent under the workflow instructions; the runner
does not itself diagnose, edit or autonomously retry the harness.

Separate preventive IMPROVE trigger (September 9): **two repair cycles in the
same subsystem, even with different mechanisms, or three repair cycles since
the last qualified comprehensive improvement**. Start at the next safe checkpoint.
The immediate REPAIR trigger remains unchanged and takes precedence; it does
not cancel a due improvement. Count cycles, not retries within them.

An IMPROVE session audits related paths and whole failure classes, standardizes
fragile shared interfaces, adds failure-injection coverage, and qualifies the
affected real environments before automatic resumption. Minor incident fixes
belong in repair records, not new comprehensive IMPROVE rows. Keep historical
labels but do not retrospectively count them as comprehensive qualifications.
Reset the overall counter only after qualification, and per-subsystem counters
only where actually covered. Retain the independent rolling failure history.

Compare actual harness failures per completed comparable run/attempt before
and after, stating sample sizes and separating lane/run type; track maintenance
failures separately. Exclude deliberate injections and known product REDs from
the failure numerator, retain failed retries, and do not use a growing unit-test
count or the number of repair sessions as proof of robustness. Recent cycles
H-029/H-030/H-031 already make the first comprehensive session due; H-031 is
still open pending Windows qualification. Full details are in WORKFLOW.md.

### Manual GUI operator mode

The native and extension scenarios share `gui-command-palette.sh`. It matches
one exact visible label, clicks that row with OS input, and never repeats an
activation after dispatch. Known aliases are explicit, not fuzzy matches.
Lookup is bounded and records the current query and visible labels in
`*-command-palette-state.json`; ambiguous/missing targets and observation
errors remain harness failures. See `harness-command-palette-repair-20260908.md`
for the automatic repair-cycle evidence and qualification status.

### Terminal-list cursor regression in full runs

The common runner now schedules `native-cursor-tab-list` before the existing
comprehensive dispatcher in every full run. It is also selectable with
`--mode focused --case native-cursor-tab-list`. Full acceptance therefore
requires this native GUI gate as well as all33 existing dispatcher cases.
The action sequence and cursor oracle remain byte-identical to the independently
established regression (`cursor-tab-list-regression.py`, SHA256e0518419495ad056d94094fdfa67070f64e8de15931c691c2e2bc57ace31460b).

It uses the existing operator actor, frozen mouse/keyboard helpers and scoped
cleanup. A nested case directory retains real native-only preflight facts,
without overwriting the parent's extension-dependent full-matrix preflight.
No Terminal Sessions payload is read or exported for this case. A clean actor
exit cannot erase a regression RED; input/cleanup failures cannot count as a
pass. The parent controller retains the same shared matrix lock and Windows
tasks; no second runner, mutable snapshot or concurrent GUI is created.

Boundary tests now total106 and pass in Docker/ArchSurface; cursor-oracle5 and
operator-protocol11 tests also pass. Automatic local qualification
`cursor-automatic-fix-local-20260909-r1` passed05:30:36UTC, including its own
smoke, unchanged44→44 cursor assertion and cleanup. Original final image was
inspected, SHA256f7fd0e64b85b3df3cacc879483a2cec213d2569f22cb7f34769231376973f215.
Parent/native preflight separation and absence of a TS adapter payload are
verified in the real run. Windows raw r2 reproduced44→36 and cleaned up05:47:51;
independent fix r1 passed44→44 and cleaned up05:53:04, both with their own smoke.
Original physical PNGs were inspected: raw SHA256d0501d8b27537282c0c015b7664e554b97ef23618dc1a669de46bdcdf67bfab8,
fixed SHA256f1f724663ac58a263c90177ef345b35a8d2736d17087027e656b56df85875cfb.
The first Windows attempt's foreground failure remains recorded in repair0535;
it is not a cursor result. These focused gates are not full product acceptance.

Single-terminal toolbar text, panel-list labels and editor labels have
different DOM structures. `visibleTerminalLabels` reads the actual renderer,
using innerText for the toolbar's collapsed whitespace. Exact scenario
expectations must include only the description that is actually rendered in
that fixture/environment, not assume identical local/remote descriptions.
`test-restored-panel-to-editor.py` covers the observed local/remote forms and
rejects wrong/blank/missing/duplicate names. See
`harness-single-toolbar-label-repair-20260908.md` for retained failures and
qualification; the native regression remains Terminal Sessions independent.

For a new observed workflow or a fresh freestyle round, reuse the same runner
with `--mode operator --operator-kind native` (or `terminal-sessions`). This
still verifies candidate identity, acquires the shared matrix lock, freezes
the harness, and passes the ordinary GUI smoke gate first. Do not overlap it
with a matrix. It opens an empty isolated workbench on port 19527, without
creating terminals or scripting an exploration in advance.

```bash
python3 run-restoration-matrix.py harness-candidates/insiders-complete-current.json \
  --lane local --mode operator --operator-kind native \
  --run-root "$HOME/native-operator-example" --detach
python3 harness-status.py "$HOME/native-operator-example"
python3 "$HOME/native-operator-example/harness/operator_workbench.py" \
  send "$HOME/native-operator-example" command 'View: Toggle Terminal'
python3 "$HOME/native-operator-example/harness/operator_workbench.py" \
  send "$HOME/native-operator-example" capture
```

Wait for the `operator` stage and `operator/state.json` before submitting
actions. The allowlist is `command`, `shortcut`, `type`, `click`, `drag`, `workspace-setting`,
`wait-ready`, `capture`, `capture-os`, `close`, `reopen`, `crash`, and `finish`.
Input goes through the existing OS-input helpers, not DOM activation; read-only
DevTools may locate controls and inspect/capture the result. Inspect after
every action. Before `type`, explicitly verify the intended input has focus;
after reopening an editor, the active element can still be BODY. Click the
intended visible terminal/editor/input with OS mouse input and verify its
textarea/input focus before typing. A successful keystroke receipt alone does
not establish that the intended field received text. See native r3's retained
supplementary focus miss in `remote-revived-id-workspace-failure-20260908.md`.
`type` means keystrokes, not clipboard paste: editor auto-closing
and indentation still apply. For changing settings, prefer the settings GUI or
a targeted edit to typing a whole JSON document. The native operator fixture
starts with ordinary bash as default and three explicit independent tmux
profiles, so restoring the default by mistake is not hidden by a tmux default.
For exact terminal names/counts, use `operator_terminal_observation.py` against
the live run. It calls the frozen shared `visibleTerminalLabels` observer;
do not compare whole panel-row `innerText` with a title. Icons/descriptions and
the single-terminal toolbar have different structures. Example:

```bash
python3 "$HOME/native-operator-example/harness/operator_terminal_observation.py" \
  "$HOME/native-operator-example" \
  --expected '[{"kind":"panel","label":"a"},{"kind":"panel","label":"b"}]'
```

The shared command wrapper returns a string, not a CompletedProcess. Preserve
failed supplementary checks even if the operator later exits cleanly. The
reusable `persistence-neighbor-control.py RUN_ROOT` drives the native
Settings→ordinary bash→enable persistence→tmux a/b→Reload→normal-close audit
inside a fresh native operator. It records exact GUI labels, captures and tmux
identities and leaves the final window available for inspection. It is a
controlled check, not a substitute for Windows freestyle acceptance.

For a boolean setting, use the recorded request
`workspace-setting terminal.integrated.enablePersistentSessions=false` (or
`=true`). The shared helper opens native Settings, verifies its search text,
selects the unique visible Workspace tab, and changes the exact checkbox only
when necessary. It verifies the selected scope and final checkbox state, and
leaves Settings open for screenshot inspection. Unacknowledged clicks are not
replayed. Read-only DOM geometry supplies browser/client coordinates; never
derive native input from a resized chat image or assume screenshot pixels
equal client coordinates (the Windows screenshots currently have DPR2).
The observer lives in a syntax-tested module; do not recreate nested shell,
Python and JavaScript strings for this operation. The failed attempt and
qualification are documented in `harness-repair-cycle-20260908-0948.md`.
For a Windows rendering/capture discrepancy, `capture-os` independently reads
the foreground test window's physical screen pixels through the existing
interactive pythonw worker. It does not focus, restore, resize, redraw or send
input to the window. The scoped process token's PID, creation time and executable
must still match, and the foreground window must belong to that process; it
refuses other windows rather than activating the test to obtain an image.
PNG and receipt are copied into the operator artifacts with a hash check.
Keep these frames separate from CDP `capture` frames. This is an observation
tool, not by itself a product assertion; its initial real-Windows qualification
is tracked in `missing-pty-initial-output-observation-20260908.md`.
`reopen` retains the initial workspace unless given an existing
path within this isolated case (for example a workspace file saved via GUI).
Use `close` for an observed normal GUI close, then `reopen`; `crash` is only an
explicit diagnostic hard-stop stimulus and does not replace a normal close.
`finish` exits the operator session and performs scoped infrastructure cleanup.

Each request has a unique matching receipt, log and verified live process
identity. An outstanding/timed-out request is never silently replayed. An
operator shortcut is normalized and validated before queueing: `esc` becomes
`escape`; malformed/unsupported chords never reach the GUI worker. Other
canonical examples are `ctrl+s`, `ctrl+w`, `ctrl+shift+p`, `enter` and `escape`.
Check the supported vocabulary before dispatching input, not in parallel with
that dispatch. See `harness-repair-cycle-20260909-0358.md` for retained evidence.
An
unexpected input/lifecycle failure preserves its receipt and stops that attempt
for diagnosis and the ordinary harness-failure accounting. This mode always
records `acceptance_passed: false`: the operator must separately document the
explored actions, observations and evidence before any freestyle acceptance.
No prewritten script or manual-mode exit code alone certifies a product pass.

`test-operator-workbench.py` exercises the protocol with fake GUI helpers;
these checks do not replace live qualification on either enabled environment.

Use `python3 scripts/harness-status.py /path/to/run` to check status. It verifies
the controller PID **and process start time** against the live kernel state;
a stale `running` file or a reused PID does not count as an active job.

The runner does not retry whole launches until a test passes. Original
intentional startup/shutdown timing remains in the scenarios; the smoke test
adds no delay inside those race stimuli. Normal native and extension launches
share `workbench_readiness.py`; the hidden-client reload checkpoint uses the
same gate and verifies a changed renderer generation. This observes the actual
remote status indicator without bringing the window forward, records each
sample with a monotonic deadline, and reports progress every thirty seconds.
It does not wait for terminal counts or relaunch the client. A remote-readiness
failure requires log diagnosis before assigning its cause. Failed Windows runs
automatically preserve scoped client-log tails before task cleanup.
The separate panel-focus prerequisite waits at most thirty seconds for a
visible tab before native mouse input. Missing tabs remain failures with
screenshots and observations; the helper cannot create a replacement terminal.
Deadlines bound orchestration and DevTools transports. The exact-process
observer still verifies normal GUI close; forced cleanup remains separate.
On Linux a captured dconf proxy watcher can retain the DevTools listening
socket after its parent exits. Post-close cleanup retires only the recorded
same-user child after the desktop's normal exit is proven, checking executable
and process start time and using a pidfd. It cannot substitute a forced close
for a failed GUI-close assertion.

The Windows build/finalizer normalize Robocopy's documented success range
before returning to their caller. `run-vscode-build.py` supplies explicit Node,
working directory, commit, memory cap and logs for Linux package tasks; it
rejects insufficient memory headroom before starting compilation.

## Harness checks

```bash
python3 scripts/test-harness-runtime.py -v
python3 scripts/test-workbench-readiness.py -v
bash scripts/test-graceful-window-close.sh
bash scripts/test-windows-scoped-stop.sh
bash scripts/test-layout-matches.sh
python3 scripts/test-windows-process-scope.py
python3 scripts/test-windows-input-replacement.py
python3 scripts/test-local-debug-listener-cleanup.py
python3 scripts/test-gui-settings.py
node --test scripts/test-gui-settings-observation.mjs
python3 scripts/test-operator-workbench.py
python3 scripts/test-windows-window-capture.py
python3 scripts/test-screenshot-region.py
```

The Windows-only `scripts/test-windows-build-wrapper.ps1` runs tiny success and
failure fixtures through the real PowerShell wrapper, including native copy
success codes and thrown/nonzero child failures. It does not rebuild VS Code.

These inject setup/transport failures and check scope, failure propagation,
workspace identity, and frozen-input behavior. They supplement the real GUI
smoke tests on both enabled platforms; they do not replace them.
