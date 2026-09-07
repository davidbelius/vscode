# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
"""Supported detached launch and scoped cancellation for Arch harness jobs."""
from contextlib import contextmanager
import os
from pathlib import Path
import signal
import subprocess
import time

from harness_runtime import InfrastructureError, process_identity, read_json, write_json

OWNER_ENV = 'RESTORATION_HARNESS_OWNER'
_detached_children = {}


class RunInterrupted(KeyboardInterrupt):
    def __init__(self, signum):
        self.signum = signum


@contextmanager
def controller_signals():
    def interrupt(signum, frame):
        # Repeated stop requests cannot interrupt the first request's cleanup.
        for sig in (signal.SIGINT, signal.SIGTERM):
            signal.signal(sig, signal.SIG_IGN)
        raise RunInterrupted(signum)

    previous = {sig: signal.signal(sig, interrupt) for sig in (signal.SIGINT, signal.SIGTERM)}
    try:
        yield
    finally:
        for sig, handler in previous.items():
            signal.signal(sig, handler)


def owned_processes(owner):
    marker = os.fsencode(OWNER_ENV + '=' + owner)
    result = {}
    parents, shared = {}, set()
    for entry in Path('/proc').iterdir():
        if not entry.name.isdigit():
            continue
        try:
            if entry.stat().st_uid != os.getuid():
                continue
            pid = int(entry.name)
            parents[pid] = int((entry / 'stat').read_text().rsplit(')', 1)[1].split()[1])
            if (entry / 'comm').read_text().strip() == 'tmux: server':
                # tmux may later host unrelated sessions even if this run
                # started the daemon. Its sessions need exact-name cleanup,
                # not inherited-environment process ownership.
                shared.add(pid)
            if marker not in (entry / 'environ').read_bytes().split(b'\0'):
                continue
            created = process_identity(int(entry.name))
            if created:
                result[int(entry.name)] = created
        except (OSError, ValueError):
            continue
    while True:
        descendants = {pid for pid, parent in parents.items() if parent in shared}
        if descendants <= shared:
            break
        shared.update(descendants)
    return {pid: created for pid, created in result.items() if pid not in shared}


def signal_process(pid, created, signum):
    try:
        handle = os.pidfd_open(pid)
    except ProcessLookupError:
        return False
    try:
        if process_identity(pid) != created:
            return False
        signal.pidfd_send_signal(handle, signum)
        return True
    except ProcessLookupError:
        return False
    finally:
        os.close(handle)


def terminate_owned(owner, timeout=10):
    # Descendants retain this unguessable per-stage marker even across setsid.
    # Re-scan to catch children forked during shutdown; never match image names,
    # broad profile substrings, or processes from previous runs.
    deadline = time.monotonic() + timeout
    escalate = deadline - min(2, timeout / 2)
    signalled = {}
    while True:
        live = owned_processes(owner)
        if not live:
            return
        if time.monotonic() >= deadline:
            raise InfrastructureError(f'Scoped cleanup timed out for processes {sorted(live)}')
        sig = signal.SIGKILL if time.monotonic() >= escalate else signal.SIGTERM
        for pid, created in live.items():
            if signalled.get((pid, created)) != sig:
                signal_process(pid, created, sig)
                signalled[pid, created] = sig
        time.sleep(.1)


def mark_started(root):
    write_json(Path(root) / 'launch-ready.json', {'controller_pid': os.getpid(),
               'controller_start_ticks': process_identity(os.getpid())})


def detached(argv, root, timeout=180):
    root = Path(root).expanduser().resolve()
    if root.exists():
        raise InfrastructureError(f'Refusing to reuse run root: {root}')
    root.parent.mkdir(parents=True, exist_ok=True)
    log_path = root.with_name(root.name + '.controller.log')
    # The sibling log is allocated before the child; only the runner creates
    # its fresh root. No shell redirect or external controller.pid write races.
    with log_path.open('x') as log:
        child = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=log, stderr=log,
                                 start_new_session=True)
    created = process_identity(child.pid)
    deadline = time.monotonic() + timeout
    print(f'Waiting for controller preflight; log: {log_path}', flush=True)
    try:
        while time.monotonic() < deadline:
            status = child.poll()
            if status is not None:
                print(log_path.read_text()[-4000:], end='', flush=True)
                return status if status >= 0 else 128 - status
            receipt = root / 'launch-ready.json'
            if receipt.exists():
                ready = read_json(receipt)
                if (ready.get('controller_pid') == child.pid and
                    ready.get('controller_start_ticks') == created and process_identity(child.pid) == created):
                    print(f'Started controller {child.pid}; run: {root}', flush=True)
                    _detached_children[child.pid] = child
                    return 0
            time.sleep(.1)
        raise InfrastructureError(f'Controller startup exceeded {timeout}s; inspect {log_path}')
    except BaseException:
        if child.poll() is None:
            signal_process(child.pid, created, signal.SIGTERM)
            # The controller is responsible for scoped child/GUI cleanup.
            try:
                child.wait(timeout=90)
            except subprocess.TimeoutExpired as error:
                raise InfrastructureError(f'Controller {child.pid} is still cleaning up; inspect {root}') from error
        raise


def stop_controller(root, timeout=90):
    root = Path(root).resolve()
    state = read_json(root / 'status.json')
    pid, created = state.get('controller_pid'), state.get('controller_start_ticks')
    if not pid or not created or process_identity(pid) != created:
        raise InfrastructureError('Controller identity is no longer live; inspect status, do not signal a reused PID')
    if not signal_process(pid, created, signal.SIGTERM):
        raise InfrastructureError('Controller identity changed before signalling')
    deadline = time.monotonic() + timeout
    while process_identity(pid) == created:
        if time.monotonic() >= deadline:
            raise InfrastructureError(f'Controller still cleaning up after {timeout}s; inspect {root}')
        time.sleep(.1)
    child = _detached_children.pop(pid, None)
    if child:
        child.wait(timeout=1)
    final = read_json(root / 'status.json')
    if final.get('status') not in ('interrupted', 'infrastructure_failure', 'unresolved_failure', 'passed'):
        raise InfrastructureError(f'Controller exited without a terminal result: {root}')
    return final
