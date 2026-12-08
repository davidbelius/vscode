"""Reproduce a blank restored Bash title under a controlled startup order."""
import argparse
import json
import runpy
import tempfile
import uuid
from pathlib import Path
import subprocess
import sys


from reproduce import classify


def hold_until_observed(ui, gate):
    token = uuid.uuid4().hex
    key = 'vrt.blankTitleReopen'
    marker = json.dumps(token)
    armed = ui.evaluate(f"(() => {{ localStorage.setItem('{key}', {marker}); return localStorage.getItem('{key}'); }})()")
    if armed != token:
        raise RuntimeError('Could not arm the next reopen')

    last = None

    def observation():
        nonlocal last
        sample = ui.evaluate("""(() => {
            const gate = globalThis.__vrtBlankTitleGate;
            const rows = [...document.querySelectorAll('.part.panel .tabs-list .monaco-list-row')]
                .filter(row => row.offsetParent).map(row => row.getAttribute('aria-label'));
            return { token:gate?.token, phase:gate?.phase, instanceId:gate?.instanceId,
                persistentId:gate?.persistentId, savedTitle:gate?.savedTitle,
                executable:gate?.executable, rows, marker:localStorage.getItem('vrt.blankTitleReopen') };
        })()""")
        if sample != last:
            ui.record('deterministic-blank-title-gate-state', sample=sample)
            last = sample
        if sample and sample.get('token') == token and sample.get('phase') == 'held':
            raw_title = f"Terminal {sample['instanceId']} "
            if sample['rows'] == [raw_title]:
                return sample
        return None

    original_ready = ui.ready_snapshot

    def held_ready(*args, **kwargs):
        if kwargs.get('config') is None:
            ui.wait_for(lambda: ui.evaluate("!!document.querySelector('.monaco-workbench .editor-group-container') && !!document.title"),
                        'Workbench shell unavailable on reopen', 120)
        else:
            ui.wait_for(observation, 'The restored terminal did not render a blank title while startup was held', 100)
        return ui.inventory()

    ui.ready_snapshot = held_ready
    sample = None
    try:
        after = gate.transition('close-reopen', panel_rows=1)
        sample = observation()
        if not sample or after['panel'] != ['']:
            raise RuntimeError('The held title observation did not survive the restore snapshot')
        ui.record('deterministic-blank-title-held', **sample)
    finally:
        ui.ready_snapshot = original_ready
        if sample:
            release = ui.evaluate(f"globalThis.__vrtBlankTitleGate?.token === {marker} && globalThis.__vrtBlankTitleGate.release()")
            if release is not True:
                raise RuntimeError('Could not release the exact terminal start')
    reopened = ui.wait_for(
        lambda: ui.inventory()['panel'] == [f"Terminal {sample['instanceId']} bash"],
        'The same terminal did not recover its Bash title after release', 30)
    ui.record('deterministic-blank-title-recovered', instanceId=sample['instanceId'],
              persistentId=sample['persistentId'], recovered=reopened)
    return after


def worker(workspace, roles_path, launch_args, held_reopen):
    sys.path.insert(0, str(workspace / 'workflow'))
    import qualify_linux_issue as linux

    roles = json.loads(roles_path.read_text())
    if roles['clientSourceCommit'] != '9ac14952213b3152c94ee1199a997b4b73c24a8e':
        raise ValueError('Expected the exact combined client used in the four original runs')
    baseline_candidates = linux.qualification_candidates

    def candidates(row):
        return {**baseline_candidates(row), roles['clientSourceCommit']: 'Stable'} if row == 5 else baseline_candidates(row)

    linux.qualification_candidates = candidates

    def configure_startup(frame, event, _):
        if event != 'call' or frame.f_code.co_name != 'startup' or frame.f_globals.get('__name__') != 'qualify_linux_issue':
            return
        gate = frame.f_locals['gate']
        ui = linux.ui

        def close_only(label, rounds=2):
            if label == 'revealed-panel':
                for name in ('panel-A', 'panel-B'):
                    if ui.terminal_id_or_none(name, 'panel') is not None:
                        ui.focus_terminal(name, 'panel')
                        ui.command('Terminal: Kill the Active Terminal Instance')
                        ui.wait_for(lambda: ui.terminal_id_or_none(name, 'panel') is None,
                                    f'{name} did not close')
                if not ui.inventory()['panel']:
                    ui.command('Terminal: Create New Terminal')
                ui.wait_for(lambda: ui.shape(ui.inventory())['panel'] == ['bash'],
                            'Could not establish the single Bash panel')
            before = ui.shape(ui.ready_snapshot(config=gate.config))
            for iteration in range(rounds):
                if label == 'revealed-panel' and iteration + 1 == held_reopen:
                    after = hold_until_observed(ui, gate)
                    gate.compare(label, 'close-reopen', iteration, before, after)
                elif label == 'revealed-panel':
                    gate.transition('close-reopen', panel_rows=1)
                    after = ui.shape(ui.ready_snapshot(config=gate.config))
                    gate.compare(label, 'close-reopen', iteration, before, after)
                else:
                    after = gate.transition('close-reopen')
                    ui.record('diagnostic-prerequisite-comparison', label=label, matched=before == after)
            if gate.last_terminal_id is not None:
                editors = [t for g in ui.inventory()['groups'] for t in g['tabs']
                           if t['selected'] and (t['resource'] or '').isdecimal()]
                if len(editors) == 1:
                    gate.last_terminal_id = int(editors[0]['resource'])

        import unified_native_adapter as bounds

        def seed(panel):
            panel.command('View: Two Columns Editor Layout')
            panel.open('alpha.txt')
            panel.open('beta.txt')
            panel.command('View: Focus Next Editor Group')
            panel.open('gamma.txt')
            panel.command('Terminal: Create New Terminal in Editor Area')
            panel.rename('moved-twice 日本語')
            panel.command('Terminal: Create New Terminal')
            panel.rename('panel-A')
            panel.command('Terminal: Split Terminal')
            panel.rename('panel-B')
            panel.command('View: Hide Panel')
            panel.command('View: Toggle Panel Visibility')
            close_only('revealed-panel')

        bounds.startup_core = seed
        sys.setprofile(None)

    runner = workspace / 'workflow/qualify_remote.py'
    source = runner.read_text()
    for anchor, updated in [('if row == 13 else', 'if row in (5, 13) else'),
                            ('if args.row == 13 else', 'if args.row in (5, 13) else')]:
        if source.count(anchor) != 1:
            raise ValueError(f'Maintained runner changed at {anchor}')
        source = source.replace(anchor, updated)
    with tempfile.TemporaryDirectory(prefix='vrt-reopen-runner-') as scratch:
        private_runner = Path(scratch) / runner.name
        private_runner.write_text(source)
        sys.argv = [str(private_runner), *launch_args]
        sys.setprofile(configure_startup)
        runpy.run_path(str(private_runner), run_name='__main__')


def verify_gate(folder, outcomes, held_reopen):
    expected = ['pass'] * (held_reopen - 1) + ['blank-title']
    if [item['outcome'] for item in outcomes] != expected:
        return False
    if not json.loads((folder / 'removed.json').read_text())['removed']:
        return False
    stages = [json.loads(line) for line in (folder / 'trial/events.jsonl').read_text().splitlines()]
    held, = [event for event in stages if event.get('stage') == 'deterministic-blank-title-held']
    recovered, = [event for event in stages if event.get('stage') == 'deterministic-blank-title-recovered']
    return (held['phase'] == 'held' and held['rows'] == [f"Terminal {held['instanceId']} "]
            and recovered['recovered'] is True
            and all(held[key] == recovered[key] for key in ('instanceId', 'persistentId'))
            and held['time'] < recovered['time'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workspace', type=Path, default=Path.cwd())
    parser.add_argument('--roles', type=Path)
    parser.add_argument('--root')
    parser.add_argument('--stage')
    parser.add_argument('--output', type=Path)
    parser.add_argument('--attempts', type=int, default=1)
    parser.add_argument('--outcome', choices=('blank-title',), default='blank-title', help=argparse.SUPPRESS)
    parser.add_argument('--classify', type=Path, nargs='+')
    parser.add_argument('--hold-reopen', type=int, choices=(1, 2), default=1)
    parser.add_argument('--worker', action='store_true', help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.classify:
        for folder in args.classify:
            print(json.dumps(dict(folder=str(folder), outcomes=classify(folder))))
        return 0
    if not all((args.roles, args.root, args.stage, args.output)) or args.attempts < 1:
        parser.error('Live reproduction needs roles, root, stage, output and at least one attempt')
    workspace = args.workspace.resolve()
    roles = args.roles.resolve()
    output = args.output.resolve()
    if args.worker:
        worker(workspace, roles, ['ssh', '--row', '5', '--root', args.root, '--stage', args.stage,
                                  '--server-receipt', str(roles), '--output', str(output), '--full-startup'],
               args.hold_reopen)
        return 0
    output.mkdir(parents=True, exist_ok=False)
    for n in range(1, args.attempts + 1):
        folder = output / str(n)
        command = ['nice', '-n', '19', sys.executable, '-B', str(Path(__file__).resolve()),
                   '--worker', '--workspace', str(workspace), '--roles', str(roles), '--root', args.root,
                   '--stage', args.stage, '--output', str(folder)]
        command.extend(['--hold-reopen', str(args.hold_reopen)])
        with (output / f'{n}.log').open('w') as log:
            completed = subprocess.run(command, cwd=workspace, stdout=log, stderr=subprocess.STDOUT)
        try:
            outcomes = classify(folder)
        except (OSError, KeyError, ValueError, RuntimeError) as error:
            outcomes = [dict(outcome='harness-error', detail=str(error))]
        try:
            verified = completed.returncode == 0 and verify_gate(folder, outcomes, args.hold_reopen)
        except (OSError, KeyError, ValueError):
            verified = False
        receipt = json.dumps(dict(attempt=n, exit=completed.returncode, outcomes=outcomes, verified=verified))
        with (output / 'observations.jsonl').open('a') as log:
            log.write(receipt + '\n')
        print(receipt, flush=True)
        if verified:
            return 0
    return 1


if __name__ == '__main__':
    sys.exit(main())
