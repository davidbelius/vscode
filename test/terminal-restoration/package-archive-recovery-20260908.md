# Recoverable inactive-package archival — September8, 2026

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
