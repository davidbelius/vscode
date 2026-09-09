# Recoverable inactive-package archival — September8, 2026

## Three inactive extension dependency trees removed — September 9, 11:03 UTC

Removed these exact directories from the same completed, inactive PR334344
source whose root/build/remote dependencies were already removed at10:39:

- `/home/vscode-patch-agent/src/vscode-upstream-pr334344/src/extensions/copilot/node_modules`
- `/home/vscode-patch-agent/src/vscode-upstream-pr334344/src/extensions/markdown-language-features/node_modules`
- `/home/vscode-patch-agent/src/vscode-upstream-pr334344/src/extensions/mermaid-markdown-features/node_modules`

They occupied approximately1.6GiB,289MiB and411MiB respectively. Exact physical
paths and ownership of every entry were checked. No tracked source lies under
these three paths in the canonical PR commit. The home-wide symlink search
found no links with targets naming this historical source; current candidate
references do not use it as an Arch dependency donor. No build/application
process was active, and a source-directory fuser check required status1 with
empty diagnostics. All three targets were independently confirmed absent.

One preliminary maintenance check incorrectly passed the source directory to
the regular-file-only `assert-file-unused.sh`. It correctly refused without
mutation. The subsequent directory check used fuser without `--`, captured
both its status and diagnostics, and required the unused-directory outcome.
This was a corrected maintenance invocation, not an executed regression/GUI
attempt or a weakened runtime guard.

All three package lockfiles remain byte-identical before/after removal:
Copilot `8a6592570322f5c160667fc8f896ebb944f7fc0e0e6f56d0ae3854ffb3db4913`,
Markdown `e39a382fc66e41f4d5fd4f24b4814c84a17dcac93fcbc2e8cbfd3d2e4214e987`,
Mermaid `5caa2361b5598650f855f92e85597c6e4097696d032f20eb7d67c225ef10998b`.
These dependency copies have no backup; restore through the original source's
lockfile-based installation before reusing that historical build tree. Source,
compiled package controls, current dependencies, profiles and evidence remain.

Final available bytes:11084480512 (about10.3GiB, or11.1GB; `df -h` rounds to11G).
This is up from786MiB before urgent reclamation, not a claim about exclusively
attributable freed bytes on a filesystem shared with other activity.

## Re-downloadable npm content cache removed — September 9, 10:59 UTC

Removed only `/home/vscode-patch-agent/.npm/_cacache` (approximately1.8GiB).
The exact physical directory and all entries were agent-owned; no Node/npm,
gulp, Electron or Code-OSS process was active during removal. The npm logs,
installed dependencies, lockfiles and all other cache directories remain.
There is no backup of this download cache: npm repopulates it on demand from
the package registry. Rebuilding dependencies may therefore require downloads.
The exact target was confirmed absent afterward. Free space at10:59:45UTC
was8.1GiB. This is maintenance, not a test or a product change.

## Obsolete September 5 package archived — September 9, 10:50–10:56 UTC

Removed only the inactive unpacked directory
`/home/vscode-patch-agent/src/VSCode-linux-x64.previous-20260905T195101`
after creating and twice comparing its full ACL/xattr-preserving archive.
The package identifies commit `ff52a0da2eeb3d4c590a85cf14ca13a9d6c1b2cd`,
version1.137.0-insider. Physical path, agent ownership, no portable data,
absence from current candidate references and the qualified executable-use
guard were checked before removal. Compression used one low-priority worker.

- Retained on ArchSurface: the same exact path with `.tar.zst` appended.
- Size:460934388 bytes; mode0400.
- SHA256:`cd339eaa7e23ba4f2d83a362f304d88284f5f70a0d6e8467b0cc3ef8f1fa4238`.
- Final read-only verification at10:56:26UTC found the original directory
  absent, the archive hash/size unchanged and **6.3GiB free**.

The removal command's terminal output was unavailable after conversation
compaction; it was not dispatched again. The absent original and retained
archive were verified independently. Restore only to the absent original
directory from its parent, using the hash/space checks and ACL/xattr extraction
procedure below. Current packages, source, history, profiles and logs remain.

## Urgent space recovery — September 9, 10:35–10:39 UTC

Six remaining inactive-package archives were copied to this new recovery folder:
`C:/Users/agentuser.DESKTOP-V977O7C/Downloads/archsurface-package-archives-20260909-1033/`.
Every Windows copy's exact size and SHA256 matched the original and was marked
read-only. After transfer completion, each Arch file was rechecked for physical
path, ownership, checksum and absence of readers with the qualified guard.
Only then were these six redundant Arch archive files removed:

| Archive basename | Bytes | SHA256 |
| --- | ---: | --- |
| VSCode-linux-x64-control-8ffbb3e4ba.tar.zst | 396277517 | dc04455cbdfd5da341d17708a616068ab9ceca763f923371e19b818186e7bc35 |
| VSCode-linux-x64-control-5c600f8a6f.tar.zst | 396244078 | bf5163e43e7a9d0539a4530a4181d478057d3b871c0db1cc1242bdb46c939f70 |
| vscode-reh-linux-x64.tar.zst | 208780487 | f10880b20f0d23fac6a33c1c4c20ef524b3ca50a7068870f60214aeaa3d9d03c |
| VSCode-linux-x64.tar.zst | 395470900 | 77128db29e94e5a090a2f3a7a6235e75f29e5010279c96eb6ec7e9b49b7d327c |
| vscode-reh-linux-x64-control-50faeb0d14.tar.zst | 214370356 | cdb2f34d5bec89b7238a75dce9b197d313599b11ed516d8113902fd7a541c993 |
| vscode-reh-linux-x64-control-0246ad5.tar.zst | 215808191 | 73960abc771d998943aa9c131144f2af53d3efea5f18aa9960077bc508f833b0 |

The first two originated beneath `~/src/vscode-hidden-client-integration-work`,
the next two beneath `~/src/vscode-revival-workspace-integration` (cd2813), and
the last two beneath `~/src/vscode-stable-complete-current-server`. These new
locations supersede older same-parent recovery instructions below. Copy back
the needed archive, verify its hash, then use the existing absent-target
ACL/xattr extraction procedure. Never extract over a current package.

Free-space observations did not immediately reflect the deleted archive bytes;
they first stayed below1GiB, then reached2.3GiB. Do not infer a cause or a fixed
reclaimed-space total from one sample. The user explicitly requested urgent
further reclamation. At10:39, removed only these reinstallable dependency trees
from the completed, inactive PR334344 build:

- `/home/vscode-patch-agent/src/vscode-upstream-pr334344/src/node_modules`
- `/home/vscode-patch-agent/src/vscode-upstream-pr334344/src/build/node_modules`
- `/home/vscode-patch-agent/src/vscode-upstream-pr334344/src/remote/node_modules`

Together they occupied approximately3.0GiB. All were physical agent-owned
directories, with no external symlink references found under the agent home
at the checked depth and no process using the source directory. No currently
enabled candidate declares this historical source as its dependency donor.
A supplementary broad `/proc` scan could not read the long-running user
systemd's cwd; it is not claimed as a successful whole-process-reference audit.
No active build or GUI controller existed during this removal.

The source, root/build/remote lockfiles, Git history, evidence, packaged-control
archives and all other dependencies remain. This source now requires its normal
lockfile-based dependency installation before another source test/build; it is
not a ready dependency cache. Root/build/remote lockfile hashes were respectively
`dcdfd4fcf203ca54d476fe03b63b923c2a7a27a60800fcd9c64f4dd2ff90fb2b`,
`a5817b2a610f8ca1aa485a58d0cfa38ad8151f42498d407ef2f03d87fdbaeccb`,
`148c848122d7f46a2f3fa485e5829678e5346bc5307100f1098682ee59bf739e`.
Available space was5.3GiB afterward; Terra independently rechecked
5,648,150,528 bytes at10:40:28UTC before dispatching fresh qualification.
No personal profile, installation or logs were removed.

## Recovery location and guard correction — September9,09:35UTC

The three archives named below now reside read-only on the Windows VM at
`C:/Users/agentuser.DESKTOP-V977O7C/Downloads/archsurface-package-archives-20260909/`:
`VSCode-linux-x64-control-50faeb0d14.tar.zst`,
`vscode-reh-linux-x64-control-f884968bbe.tar.zst`, and
`VSCode-linux-x64-control-bea1e03ff3.tar.zst`.
The full destination hashes and sizes match the original records below;
destination hashes were checked again before setting read-only. Source hashes,
physical-file and ownership checks also passed before removing those three
redundant Arch archive files, recovering about1GiB. Copy back the selected
verified archive before following the absent-target restoration procedure.

Correction: the supplementary no-reader check used `fuser -- PATH`, which this
host rejects with a usage diagnostic and status1. The inline guard incorrectly
treated that status as unused and continued. Thus a valid no-reader check is
NOT established for this removal. The archives were already fully copied and
verified; recovery copies are intact and no live package/profile was removed.
This is an actual isolated orchestration failure, not a product defect. The
new `assert-file-unused.sh` rejects any diagnostic output as well as active
readers; the real Arch fixture passed unused, live-reader, closed-reader and
injected-diagnostic-error controls. Use that guard for future file removals.

## Inactive Stable50fa server archived — September9,09:23UTC

The old default server packaging output was renamed to
`vscode-reh-linux-x64-control-50faeb0d14`, verified, archived and removed after
two full tar ACL/xattr comparisons and the recorded pre-removal checks.
Read-only recovery archive remains beneath
`~/src/vscode-stable-complete-current-server`:
`vscode-reh-linux-x64-control-50faeb0d14.tar.zst`,214370356bytes,
SHA256`cdb2f34d5bec89b7238a75dce9b197d313599b11ed516d8113902fd7a541c993`.
This archive was not among the three offloaded files. The installed50fa server
and user profiles are unchanged. The default packaging output is now the
independent Stable84b server built September9,09:35:43UTC.

## Inactive Insidersbea1 desktop archived — September9,09:09UTC

Removed only the inactive packaging control
`~/src/vscode-restored-terminal-relaunch-test/VSCode-linux-x64-control-bea1e03ff3`
after physical-directory/owner/no-portable-data guards, matchingbea1 product
identity, repeated executable fuser checks and two full tar ACL/xattr compares.
Its read-only recovery archive remains in that same parent:
`VSCode-linux-x64-control-bea1e03ff3.tar.zst`,395393392bytes,
SHA256`e4e81219e671e9b07fc8fa628eda50c02c97aeb5ab96bb1d1b1d53d6833e1b7d`.
Single-worker low-priority compression was used. Recover only into the absent
named control directory; the historical independent Insiders GUI manifest
requires that restoration before reuse. Currente2db packages/server, personal
profiles/installations and thebea1 server were not changed. About1.2GiB net
space was recovered; the archive has not been offloaded to Windows.

## Inactive Stable50fa desktop archived — September9,08:28UTC

The inactive desktop packaging output at
`/home/vscode-patch-agent/src/vscode-stable-complete-current-server/VSCode-linux-x64`
was verified as50faeb0d141850041688e5fc8f8f97bc05938517, renamed to
`VSCode-linux-x64-control-50faeb0d14`, and archived before removing only that
unpacked control. Physical path, owner, no portable data and repeated executable
`fuser` checks passed, plus two full tar ACL/xattr comparisons. Compression used
one low-priority/idle-I/O worker. The permanent personal launcher points to the
separate`.local/opt` installation and was not changed.

Read-only archive in the same parent:
`VSCode-linux-x64-control-50faeb0d14.tar.zst`,464776035bytes,
SHA256`4a347ed907cb99e4386a580d3b3f5e7b1460cbc3275ee0ad286574eb938a9c66`.
It contains the named control directory, not a replacement for a newer default
output. Restore only to an absent control directory after hash/space checks.
This freed about1.1GiB net; available space3.7GiB. Source/dependency caches,
matching server, Windows50fa control, current Insiders GUI and profiles remain.
Historical local50fa manifests require restoration/repointing to this exact
control before reuse; no historical evidence is relabeled as a new candidate.

## Inactivef884 server output archived — September9,08:03UTC

Removed only `vscode-reh-linux-x64-control-f884968bbe` beneath
`/home/vscode-patch-agent/src/vscode-restored-terminal-relaunch-test`.
Its product commit wasf884968bbeeffc1c7bc850ff14c5b2d1a0393ce7, and the exact
physical path, ownership, absence of portable data and repeated executable
`fuser` checks passed. Single-worker low-priority compression and repeated full
tar ACL/xattr comparisons passed before removal. An optional broader open-file
probe could not run: `lsof` is absent, and `/proc/8469/cwd` is protected (that
PID is the user's systemd). These observation limitations are not represented
as complete process-tree inspections; the executable-use guard passed.

The read-only recovery archive remains in that same parent:
`vscode-reh-linux-x64-control-f884968bbe.tar.zst`,239862368bytes,
SHA256`d99614a1c2d8353280583a6bf32451274457f7a601813098bedb59454bd428a9`.
It replaces778MiB of unpacked historical packaging output; free space is now
about2.7GiB. The installed servers, currente2db package, source and profiles
were untouched; the sole Windows matrix continued. Restore only to an absent
original target after hash/space checks, using the ACL/xattr tar procedure.

## Recovery-location update for966 controls — September9,07:07UTC

The two966 archives in the following sections now live on the Windows VM at
`C:/Users/agentuser.DESKTOP-V977O7C/Downloads/archsurface-package-archives-20260909/`:

- `VSCode-linux-x64-control-966d680564.tar.zst`,395616367bytes,
  SHA256`5ab1af6b38f28d56404d6912c7ac378e53ba2581db763bcc4f06dce48b86f486`.
- `vscode-reh-linux-x64-control-966d680564.tar.zst`,208735495bytes,
  SHA256`53405c46c356c993b37f6a13e11570d3aeb826bc21700bd743b8ebe4edfdac1c`.

Both full destination hashes and sizes matched, then the Windows copies were
made read-only. Exact Arch source ownership/physical regular-file/no-reader
checks and a second source hash comparison passed before unlinking only those
two redundant archive files. About576MiB recovered; available space2.4GiB.
No current package, installed server, source, profile or test evidence changed.
The same-parent locations below are now historical. Restore by copying back
the selected verified archive, then follow the absent-target extraction rules.

## Inactive966 desktop output archived — September9,06:24UTC

Removed only `VSCode-linux-x64-control-966d680564` beneath
`/home/vscode-patch-agent/src/vscode-restored-terminal-relaunch-test`. The same
physical path/owner/no-portable-data and executable-use checks passed, followed
by single-worker compression and two full tar ACL/xattr comparisons. Product
identity966d68056426fd743750419c9b876f13e4422486 was verified before archiving.

Read-only recovery archive in that parent:
`VSCode-linux-x64-control-966d680564.tar.zst`,395616367bytes,
SHA256`5ab1af6b38f28d56404d6912c7ac378e53ba2581db763bcc4f06dce48b86f486`.
The historical966 GUI manifest requires restoring this archive before reuse;
no existing evidence is relabeled. Currente2db/bea1/raw clients, Windows966
control, installed servers, source and all profiles remain untouched.
Restore only to an absent original directory after hash/space checks.

## Inactive966 server packaging output archived — September9,06:18UTC

Removed only `vscode-reh-linux-x64-control-966d680564` beneath
`/home/vscode-patch-agent/src/vscode-restored-terminal-relaunch-test` after
physical path/ownership/no-portable-data and executable-use checks, and two
full tar ACL/xattr comparisons. This is the inactive packaging output, not
the installed966 server or any source/profile/evidence. Product commit
966d68056426fd743750419c9b876f13e4422486 was verified first.

Read-only recovery archive remains in that same parent:
`vscode-reh-linux-x64-control-966d680564.tar.zst`,208735495bytes,
SHA256`53405c46c356c993b37f6a13e11570d3aeb826bc21700bd743b8ebe4edfdac1c`.
It replaces778MiB of unpacked output. Restore only to an absent original
directory after hash/space checks with the documented ACL/xattr tar procedure.

## Inactive f884 and8241 controls archived — September9,06:02–06:05UTC

Removed only these inactive desktop directories beneath
`/home/vscode-patch-agent/src/vscode-restored-terminal-relaunch-test` after
physical/owner/no-portable-data checks, executable fuser checks and two full
tar ACL/xattr comparisons. Compression used one low-priority worker.

| Removed directory | Archive bytes | Recovery archive SHA256 |
| --- | ---: | --- |
| `VSCode-linux-x64-control-f884968bbe` |395558276|`fa5d356360bc593dd36b59dfce1fb894ae54a734a1bd3b09c27dd49b16aae3a0`|
| `VSCode-linux-x64-control-8241f4027d` |395314589|`7571aa0964353796033bcfd60b885761bbbae8a036cf91d75708f8dd64a776ee`|

Both `.tar.zst` archives were transferred to the Windows VM at
`C:/Users/agentuser.DESKTOP-V977O7C/Downloads/archsurface-package-archives-20260909/`.
Full destination hashes/byte sizes were verified against the table and both
copies made read-only. After rechecking the original hashes, only those two
Arch archive files were removed; recovery copies now live on the VM.
Free space after initial directory removal3.4GiB. Existingbea1/966/raw controls, installed servers,
source history and user/test profiles were not removed. Restore only to an
absent original target after hash/space checks, using the documented ACL/xattr
tar extraction procedure. Do not overwrite newer package outputs.

## Completed PR334344 controls archived — September9,05:03–05:05UTC

Recovery-location update05:18UTC: both archives below were transferred to
`C:/Users/agentuser.DESKTOP-V977O7C/Downloads/archsurface-package-archives-20260909/`
on the Windows test VM. Both complete destination hashes matched the table;
the copies are read-only. The two exact Arch archive files were then removed
after ownership/physical-file/no-reader checks, recovering another754MiB.
Restore by copying back the selected hash-verified archive before extraction.
The previous same-parent recovery location below is historical, not current.

The two inactive Linux desktop controls under
`/home/vscode-patch-agent/src/vscode-upstream-pr334344` are now retained as
read-only archives in that same parent:

| Removed unpacked directory | Archive bytes | Archive SHA256 |
| --- | --- | --- |
| `VSCode-linux-x64-control-6343813675` |395533903|`aa1f08eb936596221207899959f102291872303423abb15d9adfdf51d5cb9213`|
| `VSCode-linux-x64-control-4e7455b077` |395619044|`f1a5da955c592140f50a8fc34c4302ebd1f66af5f9ef7893e51f31176ee7ba29`|

Each archive is named after the directory with `.tar.zst` appended. Both full
tar ACL/xattr comparisons passed twice; physical path, owner, no portable data,
and executable-use checks passed before exact-target removal. Source/history,
installed servers, profiles and completed negative-control evidence are intact.
Free disk increased from1.1GiB to3.7GiB. Restore using the hash-checked,
absent-target tar ACL/xattr extraction procedure below; never extract over a
newer package. The first archive's old monitoring handle had expired, so its
two comparisons were performed again before removal, not inferred from a log.

## Additional recovery location update — September9,02:57UTC

The historical `VSCode-linux-x64-control-2e6e8d3254.tar.zst` (396399542 bytes)
and `VSCode-linux-x64-control-4e2d5516a9.tar.zst` (396262227 bytes) also moved
from `~/src/vscode-hidden-client-integration-work` to the same Windows archive
directory below. Destination SHA256 values match the table in their historical
section (`cfb7e4c...` and `17a53011...`); full hashes were verified after completed
transfer. Copies are read-only. Ownership/physical-path/no-reader checks passed
before removing the two exact Arch archive files, recovering about756MiB.
Both remain recoverable; no active package, source, profile or evidence changed.

## Additional recovery location update — September9,02:43UTC

Two more historical archives moved to the same Windows directory below:

- `VSCode-linux-x64-invalid-packaging-r1.tar.zst`, SHA256
  `8889ca84ecd6048d104a177601d13ed5e4792208b79966b239d495631d364b4b`,
  718755084 bytes; original parent `~/src/vscode-stable-paired-revival-current-r2`.
- `VSCode-linux-x64-control-5c2e8e2.tar.zst`, SHA256
  `292c353d31e83b45dca4e1fb9573b02a9e4c3869258e5c13bbc30a573bfe3fea`,
  396914351 bytes; original parent `~/src/vscode-stable-complete-current-server`.

Transfer completed before checking both destination hashes and lengths and
making the Windows copies read-only. Exact Arch source ownership, physical
path/non-symlink and no-active-reader guards passed before removing only those
two archive files. About1.04GiB reclaimed; both remain recoverable from Windows.
The original-location statements in the historical sections below are superseded
for these two files. No current package, source, evidence or personal profile
was removed.

## Recovery location update — September9,02:01UTC

The two historical recovery archives named below have moved off ArchSurface
to the Windows test host `agentuser@10.73.42.138`, directory
`C:/Users/agentuser.DESKTOP-V977O7C/Downloads/archsurface-package-archives-20260909`:

- `VSCode-linux-x64-before-pending-persist-fix.tar.zst`, SHA256
  `87082859953dfa438e20f3898e9e891efc8ab5a19ba9cd84fc45c3c42c75a0b2`,
  1168365175bytes.
- `VSCode-linux-x64-before-layout-await.tar.zst`, SHA256
  `789d7c0d5e734bd2a656af85250ff593dbf49b3918ca295b2f4f3add0cb9b28e`,
  753387963bytes.

Both destination hashes and lengths were verified and the Windows copies made
read-only before the two exact Arch archive files were removed. Ownership,
non-symlink and no-active-reader guards passed. About1.79GiB was recovered;
no source checkout, installed package, test evidence or personal profile was
removed. All other archive locations below are unchanged. To recover either
package, copy its named archive back from this Windows directory, verify the
hash, then follow the original absent-target tar extraction procedure. The
historical paragraphs below retain the original packaging/evidence history.

ArchSurface's filesystem had approximately6.6GiB available. No active build,
current control, source checkout, Git history, personal profile or failure log
was removed. One inactive **failed packaging** output was compressed to keep
space available for continued validation and Stable packaging.

## Archived package

- Original directory, now removed:
  `/home/vscode-patch-agent/src/vscode-stable-paired-revival-current-r2/VSCode-linux-x64-invalid-packaging-r1`
- Recovery archive, retained read-only on ArchSurface:
  `/home/vscode-patch-agent/src/vscode-stable-paired-revival-current-r2/VSCode-linux-x64-invalid-packaging-r1.tar.zst`
- Archived product commit: `d22cd533be85f7e6be7dc7c034038fcb0fed792d`, version1.135.0.
- Archive SHA-256: `8889ca84ecd6048d104a177601d13ed5e4792208b79966b239d495631d364b4b`.
- Approximately2.7GiB unpacked became686MiB archived; free space afterward8.5GiB.

The target was resolved to that exact physical directory, owned by
`vscode-patch-agent`, with the expected packaged application files and no
portable user-data directory. No process command used this backup. A final
`fuser` check confirmed its executable was not in use before removal.

GNU tar archived the package with ACLs/xattrs using single-threaded zstd at
low scheduling priority. `tar --zstd --compare --acls --xattrs` compared the
complete archive with the original files and returned0 before removal. SHA-256
was recorded afterward. The archive was made read-only, then only the explicitly
named original directory was removed. Current f884 GUI testing continued with
its separate packaged application; no test snapshot was changed.

## Restore if that historical package is needed

Run as `vscode-patch-agent` on ArchSurface, after checking available space and
confirming the original destination does not already exist:

```bash
cd /home/vscode-patch-agent/src/vscode-stable-paired-revival-current-r2
test ! -e VSCode-linux-x64-invalid-packaging-r1 &&
tar --zstd --extract --acls --xattrs --file=VSCode-linux-x64-invalid-packaging-r1.tar.zst
```

The archive is a recovery copy of an invalid historical package, not a new
accepted build or a personal test installation.

## Two historical controls archived at 12:04–12:06 UTC

Two more inactive Linux package controls were archived while the full Windows
f884 GUI matrix continued. They are not selected by any current candidate
manifest. No source checkout, profile, evidence log or active package changed.
Both directories were physical, agent-owned package roots without portable
user-data directories. Process command-line and final executable `fuser` checks
found no users. Each full tar comparison returned zero before the exact named
unpacked directory was removed. Archives retain ACLs/xattrs and are read-only.

Parent directory on ArchSurface:
`/home/vscode-patch-agent/src/vscode-hidden-client-integration-work`.

| Removed unpacked directory | Retained recovery archive SHA-256 |
| --- | --- |
| `VSCode-linux-x64-control-2e6e8d3254` | `cfb7e4c296acba71ab7646cdb2d6b4dd27470274ab6664562958f371f1b88215` |
| `VSCode-linux-x64-control-4e2d5516a9` | `17a530112cc4f42eb4445dceba363a42d3b5188e90afd529511581eda281be2f` |

Each archive is named after its original directory with `.tar.zst` appended.
Their product commits are respectively
`2e6e8d3254163d76dc06ec1b2e00c3c2143cc6b2` and
`4e2d5516a9437cbff53d44e93d40d78101abfa85`, both version 1.138.0.
Each approximately 1.6 GiB unpacked package became approximately 379 MiB;
the two operations recovered approximately 2.3 GiB in total.

To restore one control, enter that parent directory, check its archive hash
and available disk space, confirm the original directory does not exist, then
use `tar --zstd --extract --acls --xattrs --file=ARCHIVE.tar.zst` with the exact
archive name above. Do not extract over an existing package.

## Inactive cd2813 Linux package archived —15:48UTC

With only about4GiB free before final Stable builds, archived the inactive
desktop package under `/home/vscode-patch-agent/src/vscode-revival-workspace-integration`.
Product commitcd2813d0f10dc65ea7c0dc4ffe336e53a8247eb9. Current f884 desktop,
its matching server, and the transport source remain unchanged. No source or
GUI test job was active during the archive/compare/removal operation.

- Removed exact unpacked directory: `VSCode-linux-x64`.
- Read-only recovery archive: `VSCode-linux-x64.tar.zst` in the same parent.
- SHA256: `77128db29e94e5a090a2f3a7a6235e75f29e5010279c96eb6ec7e9b49b7d327c`.
- Full tar ACL/xattr comparison succeeded before removal; executable fuser,
  physical path, owner and absence of portable data were checked again.
- About1.2GiB reclaimed; free space afterward5.3GiB.

Restore with the same tar extraction procedure above in this parent, only
after confirming that VSCode-linux-x64 does not already exist and enough space
is available. This historical control is not the current accepted candidate.

Three clean, completed container worktrees were also converted to sparse
checkouts (paired diagnosis, neighbor diagnosis and Stable RPC fix). Their
branches, commits, issue tests and documentation remain in the canonical repo;
`git sparse-checkout disable` in a worktree restores its omitted source files.
No dirty user checkout, profile, failure evidence or Git history was removed.

## Older Stable outputs preserved before rebuilding —16:13UTC

Parent `/home/vscode-patch-agent/src/vscode-stable-complete-current-server`:

| Exact removed unpacked directory | Retained archive | SHA256 |
| --- | --- | --- |
| `VSCode-linux-x64` | `VSCode-linux-x64-control-5c2e8e2.tar.zst` | `292c353d31e83b45dca4e1fb9573b02a9e4c3869258e5c13bbc30a573bfe3fea` |
| `vscode-reh-linux-x64` | `vscode-reh-linux-x64-control-0246ad5.tar.zst` | `73960abc771d998943aa9c131144f2af53d3efea5f18aa9960077bc508f833b0` |

The desktop reports5c2e8e2eb17082abeae7f45c689eb36ee9c9b8f1. The historical
server output reports0246ad523261932d8c26a2992a1d476fc093b486, **not5c2**;
the initial identity guard correctly refused to label/archive it as5c2.
That old output is not the installed5c2 GUI control server or the new50fa
candidate. Both actual identities are retained in these archive labels.

Full ACL/xattr tar comparisons succeeded before removing either exact unpacked
output. Each physical directory was agent-owned, had no portable data, and
final executable fuser/process checks found no users. Archives are read-only.
No source, installed server, profile, logs, Git history or personal installation
was removed. Restore from the corresponding archive in this parent only if
the original directory does not exist and enough space is available; do not
extract over the new candidate output. About2.4GiB of unpacked output was
removed, with both recovery archives retained.

At16:29UTC, four additional clean completed linked worktrees (independent
Stable paired, launch-metadata, live-process and pending-editor fixes) were
converted to sparse checkouts, retaining terminal source/tests, instructions
and issue docs. This reclaimed about1.1GiB without changing any branch/history.
`git sparse-checkout disable` restores their omitted working files. The canonical
dirty user checkout and active ArchSurface build/test sources were untouched.

## Inactive cd2813 server output archived after the full Stable local pass

Before the full Windows gate, available space fell to about1.4GiB. Archived
only the inactive server packaging output in
`/home/vscode-patch-agent/src/vscode-revival-workspace-integration`:

- Removed unpacked directory: `vscode-reh-linux-x64` (about778MiB).
- Read-only recovery archive: `vscode-reh-linux-x64.tar.zst` (about200MiB).
- Product commit: `cd2813d0f10dc65ea7c0dc4ffe336e53a8247eb9`, version1.138.0.
- SHA256: `f10880b20f0d23fac6a33c1c4c20ef524b3ca50a7068870f60214aeaa3d9d03c`.

Physical path, ownership, absence of portable data, executable fuser and
process-use checks were verified. Full tar ACL/xattr comparisons passed before
and again immediately before removal. The first process-name guard matched
its own search command and refused before any archive write; it was corrected
to a self-excluding process pattern. This was a maintenance guard, not a
failed GUI run or a product failure. Free space afterward was about2.0GiB.

The installed cd2813 server, current50fa/f884 packages and installed servers,
source trees, test profiles/evidence and personal installations were not
removed. Restore from this exact archive in its parent only after checking
its hash, available space and absence of the original destination, using the
tar ACL/xattr extraction procedure above. Do not extract over a newer output.

## Two inactive Insiders controls archived —19:28–19:30UTC

Before the final Windows cases, disk headroom was1.7GiB. Two inactive1.6GiB
desktop controls in
`/home/vscode-patch-agent/src/vscode-hidden-client-integration-work` were
archived sequentially using single-threaded zstd. These are neither current
f884/50fa packages nor source trees or installed servers.

| Removed unpacked directory | Retained `.tar.zst` archive SHA256 |
| --- | --- |
| `VSCode-linux-x64-control-5c600f8a6f` | `bf5163e43e7a9d0539a4530a4181d478057d3b871c0db1cc1242bdb46c939f70` |
| `VSCode-linux-x64-control-8ffbb3e4ba` | `dc04455cbdfd5da341d17708a616068ab9ceca763f923371e19b818186e7bc35` |

The read-only archives are in that same parent, each named after the exact
directory with `.tar.zst` appended. Product commits are respectively
5c600f8a6f101337444d519286c0e064b7c68422 and
8ffbb3e4ba4ba4a51318e4be0571ff7d153d1fb5, both1.138.0.
Physical directory/ownership/no-portable-data checks passed. Each full tar
ACL/xattr comparison passed twice before exact-path removal. Executable fuser
checks found no users. The supplementary5c600 process search printed its own
maintenance shell rather than an application; subsequent checks explicitly
exclude ancestors and use conditional refusal (shell `!` alone is not an
errexit guard). No test attempt or product assertion failed during this work.

Free space afterward4.0GiB, about2.3GiB recovered. Current clients/servers,
all source/history, personal profiles and failure artifacts are untouched.
Restore either archive with the documented tar ACL/xattr extraction procedure
in this parent, only after validating its hash, available space and absence
of the original destination. Do not extract over another package.

## Inactive pre-pending-persistence package archived —21:25UTC

- Parent: `/home/vscode-patch-agent/src/vscode-stable-paired-revival-current-r2`.
- Removed unpacked directory: `VSCode-linux-x64-before-pending-persist-fix`.
- Retained read-only archive: `VSCode-linux-x64-before-pending-persist-fix.tar.zst`.
- Product commit: `d22cd533be85f7e6be7dc7c034038fcb0fed792d`, version1.135.0.
- Archive SHA256: `87082859953dfa438e20f3898e9e891efc8ab5a19ba9cd84fc45c3c42c75a0b2`.
- Archive size:1,168,365,175 bytes, replacing about4.4GiB unpacked.

Physical path, ownership, no-portable-data and executable-use guards passed.
The full tar ACL/xattr comparison passed twice, including immediately before
exact-path removal. Archive compression used one low-priority worker. Current
packages, personal profiles, source worktrees and failure evidence were not
removed. Available disk afterward5.4GiB. Restore in this parent with the same
hash/absent-target/space checks and tar extraction procedure documented above.

## Inactive pre-layout-await package archived —21:55UTC

- Parent: `/home/vscode-patch-agent/src/vscode-stable-paired-revival-current-r2`.
- Removed unpacked directory: `VSCode-linux-x64-before-layout-await`.
- Retained read-only archive: `VSCode-linux-x64-before-layout-await.tar.zst`.
- Product commit: `dacc979dc17a4f729d6a5c00619d15ba4a7ad7c3`.
- Archive SHA256: `789d7c0d5e734bd2a656af85250ff593dbf49b3918ca295b2f4f3add0cb9b28e`.
- Archive size:753,387,963 bytes, replacing about2.8GiB unpacked.

Verified the explicit physical/owned directory, no portable data and no process
using its executable. Single-threaded low-priority compression and two full
tar ACL/xattr comparisons succeeded before exact-path removal. Free space
afterward4.2GiB. No active package, source tree or test/user profile removed.
The archive in the same parent is recoverable using the documented hash,
absent-target and space checks before tar extraction. Do not extract over a
newer output.
