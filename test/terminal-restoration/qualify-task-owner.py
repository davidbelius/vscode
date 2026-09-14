#!/usr/bin/env python3
"""One scoped 45-second Windows task and its durable observer qualification."""
import json
from pathlib import Path
import subprocess
import sys

root = Path(__file__).parent
evidence = root / 'h034-task-owner-real-20260914-r1'
evidence.mkdir()
manifest = root / 'harness-candidates/contributed-default-integration-gui.json'
started = subprocess.run([
    sys.executable, str(root / 'invoke-windows-helper.py'), str(manifest),
    str(root / 'harness-candidates/requests/h034-start-owner-fixture.json'),
    '--request-sha256', '48d1a2c8f5b56f436eced33c2970af53e0e5904530dc73d5f0f8113a7d6ad93d'],
    stdout=subprocess.PIPE, stderr=subprocess.PIPE)
(evidence / 'start.stdout').write_bytes(started.stdout)
(evidence / 'start.stderr').write_bytes(started.stderr)
if started.returncode:
    raise SystemExit(started.returncode)
identity = json.loads(started.stdout)
if identity['task'] != 'VSCodeRestoration-TaskOwnerFixture-20260914-r1':
    raise ValueError('Wrong fixture identity')
result = subprocess.run([
    sys.executable, str(root / 'watch-windows-task.py'), '--manifest', str(manifest),
    '--manifest-sha256', 'd7ab2007c2fbb159e5dfd5a045090050d8b810a8522be0fddd410ee4a8794859',
    '--task', identity['task'], '--last-run-time', identity['lastRunTime'],
    '--evidence', str(evidence / 'observations')])
raise SystemExit(result.returncode)
