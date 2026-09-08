#!/usr/bin/env python3
"""Bounded diagnostic tails from the dedicated test profile, before cleanup."""
import argparse
import json
from pathlib import Path
import re


def collect(profile):
    root = Path(profile) / "logs"
    if not root.is_dir(): return {"error": "test profile has no logs directory"}
    sessions = sorted((p for p in root.iterdir() if p.is_dir()), key=lambda p: p.stat().st_mtime, reverse=True)[:3]
    logs = {}
    for session in sessions:
        for path in session.rglob("*.log"):
            if path.name not in ("renderer.log", "exthost.log", "main.log", "terminal.log", "ptyhost.log") and "Remote - SSH" not in path.name: continue
            with path.open("rb") as stream:
                stream.seek(max(0, path.stat().st_size - 128 * 1024))
                lines = stream.read(128 * 1024).decode("utf-8", errors="replace").splitlines()
            if path.name in ("terminal.log", "ptyhost.log"):
                # Terminal trace records can contain a complete environment or
                # serialized buffer. Match logger severity/message prefixes,
                # never keywords occurring inside those payloads.
                record = r"^(?:\d{4}-\d{2}-\d{2} \S+ )?(?:\[(?:error|warn(?:ing)?)\] |\[info\] Revived process, old id )"
                lines = [line for line in lines if re.match(record, line)]
            elif "Remote - SSH" not in path.name:
                lines = [line for line in lines if re.search(r"error|warn|resolveAuthority|reconnect|Extension host", line, re.I)]
            lines = ["[credential-bearing log line omitted]" if re.search(r"connectionToken|token==|password|authorization", line, re.I) else line for line in lines]
            logs[str(path.relative_to(root))] = lines[-120:]
    return logs


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True)
    print(json.dumps(collect(parser.parse_args().profile), ensure_ascii=True))
