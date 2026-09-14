#!/usr/bin/env python3
"""Read-only, durable owner for one exact Windows scheduled-task invocation.

Run on ArchSurface. The caller owns scoped intervention on resource alerts.
This observer never starts, stops, unregisters or retries a remote job.
"""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import subprocess
import time

from harness_runtime import digest, load_config, powershell_arguments, ps_quote


def now():
    return datetime.now(timezone.utc).isoformat()


def classify(value, task, last_run):
    if (not isinstance(value, dict)
            or not all(isinstance(value.get(key), str) and value[key]
                       for key in ('task', 'lastRunTime', 'state'))
            or type(value.get('lastTaskResult')) is not int):
        return 'unknown'
    if value.get('task') != task or value.get('lastRunTime') != last_run:
        return 'identity_changed'
    state = value.get('state')
    result = value.get('lastTaskResult')
    if state in ('Running', 'Queued'):
        return 'live'
    # Scheduler status codes are not completed process exit codes.
    if state in ('Ready', 'Disabled') and type(result) is int and not 267008 <= result <= 267014:
        return 'terminal'
    return 'unknown'


def query(task):
    return (
        '$t=Get-ScheduledTask -TaskName ' + ps_quote(task) + ' -ErrorAction Stop\n'
        '$i=Get-ScheduledTaskInfo -TaskName $t.TaskName -ErrorAction Stop\n'
        '$d=Get-CimInstance Win32_LogicalDisk -Filter "DeviceID=\'C:\'"\n'
        '$m=Get-CimInstance Win32_OperatingSystem\n'
        '@{task=$t.TaskName;state=[string]$t.State;lastTaskResult=$i.LastTaskResult;'
        "lastRunTime=$i.LastRunTime.ToUniversalTime().ToString('o');"
        'freeBytes=[long]$d.FreeSpace;freeMemoryKiB=[long]$m.FreePhysicalMemory}'
        ' | ConvertTo-Json -Compress\n'
    )


def sample(lane, task, last_run, destination, run=subprocess.run):
    began = now()
    try:
        result = run(powershell_arguments(lane, query(task)), timeout=20,
                     stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        out, err, code = result.stdout, result.stderr, result.returncode
    except subprocess.TimeoutExpired as error:
        out, err, code = error.stdout or b'', error.stderr or b'', None
    except OSError as error:
        out, err, code = b'', str(error).encode(), None
    destination.mkdir()
    (destination / 'stdout').write_bytes(out)
    (destination / 'stderr').write_bytes(err)
    value = None
    status = 'unknown'
    if code == 0:
        try:
            value = json.loads(out)
            if isinstance(value, dict):
                status = classify(value, task, last_run)
        except (ValueError, UnicodeError):
            pass
    disk = os.statvfs(destination)
    arch_free = disk.f_bavail * disk.f_frsize
    windows_free = value.get('freeBytes') if isinstance(value, dict) else None
    alerts = []
    if arch_free < 100_000_000_000:
        alerts.append('arch_disk_floor')
    if type(windows_free) is not int:
        alerts.append('windows_resources_unknown')
    elif windows_free < 10 * 1024 ** 3:
        alerts.append('windows_disk_floor')
    report = {'started': began, 'ended': now(), 'transport_exit': code,
              'task_state': status, 'observation': value, 'arch_free_bytes': arch_free,
              'alerts': alerts, 'automatic_job_action': False}
    (destination / 'result.json').write_text(json.dumps(report, indent=2) + '\n')
    return report


def watch(lane, task, last_run, evidence, interval=30, observe=sample, sleep=time.sleep):
    sequence = 0
    while True:
        began = time.monotonic()
        report = observe(lane, task, last_run, evidence / f'{sequence:06d}')
        print(json.dumps(report), flush=True)
        if report['task_state'] == 'terminal':
            return 0 if report['observation']['lastTaskResult'] == 0 else 1
        if report['task_state'] == 'identity_changed':
            # Never adopt a replacement invocation under the same task name.
            return 2
        sequence += 1
        sleep(max(0, interval - (time.monotonic() - began)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', type=Path, required=True)
    parser.add_argument('--manifest-sha256', required=True)
    parser.add_argument('--task', required=True)
    parser.add_argument('--last-run-time', required=True)
    parser.add_argument('--evidence', type=Path, required=True)
    args = parser.parse_args()
    if not re.fullmatch(r'VSCodeRestoration-[a-zA-Z0-9_-]+', args.task):
        raise ValueError('Require an exact scoped task name')
    if digest(args.manifest) != args.manifest_sha256:
        raise ValueError('Manifest checksum mismatch')
    parsed = datetime.fromisoformat(args.last_run_time)
    if parsed.tzinfo is None or parsed.year < 2026:
        raise ValueError('Require the observed UTC LastRunTime of the actual invocation')
    if not args.evidence.is_absolute() or args.evidence.exists():
        raise ValueError('Require a fresh absolute evidence path')
    lane = load_config(args.manifest)['lanes']['windows-remote']
    args.evidence.mkdir(parents=True)
    (args.evidence / 'owner.json').write_text(json.dumps({
        'pid': os.getpid(), 'proc_stat': Path('/proc/self/stat').read_text(),
        'started': now(), 'task': args.task, 'lastRunTime': args.last_run_time,
        'manifest_sha256': args.manifest_sha256}, indent=2) + '\n')
    return watch(lane, args.task, args.last_run_time, args.evidence)


if __name__ == '__main__':
    raise SystemExit(main())
