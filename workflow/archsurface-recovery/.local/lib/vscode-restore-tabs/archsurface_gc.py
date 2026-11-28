"""Collect disposable Chromium caches in inactive ArchSurface test profiles."""
import os
import shutil
import time
from pathlib import Path

home = Path.home()
if home != Path('/home/vscode-patch-agent') or os.getuid() != home.stat().st_uid:
    raise SystemExit('Expected the ArchSurface workflow account')
os.nice(max(0, 19 - os.nice(0)))
cutoff = time.time() - 7 * 86400
commands = []
for cmd in Path('/proc').glob('[0-9]*/cmdline'):
    try:
        if cmd.stat().st_uid == os.getuid():
            commands.append(cmd.read_bytes())
    except FileNotFoundError:
        continue
count = size = 0
for profile in home.glob('*/user-data'):
    if profile.resolve() != profile or any(os.fsencode(profile.parent) in cmd for cmd in commands):
        continue
    for name in ('Cache', 'Code Cache', 'GPUCache', 'DawnGraphiteCache', 'DawnWebGPUCache'):
        cache = profile / name
        if cache.is_symlink() or not cache.is_dir() or cache.stat().st_mtime > cutoff:
            continue
        stats = [p.lstat() for p in cache.rglob('*')]
        if any(s.st_mtime > cutoff for s in stats):
            continue
        shutil.rmtree(cache)
        size += sum(s.st_blocks * 512 for s in stats)
        count += 1
print(f'Removed {count} stale cache directories ({size:,} allocated bytes before collection)')
