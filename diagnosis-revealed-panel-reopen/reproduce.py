"""Run fresh Row 5 Remote SSH fixtures and classify the revealed-panel oracle."""
import argparse
import json
import runpy
import tempfile
from pathlib import Path
import subprocess
import sys


def classify(folder):
    result = json.loads((folder / 'trial/result.json').read_text())
    server = json.loads((folder / 'server-finished.json').read_text())
    if not result.get('cleanup', {}).get('removed') or not server['disposed']:
        raise RuntimeError(f'Incomplete cleanup in {folder}')
    outcomes = []
    for comparison in result.get('comparisons', []):
        if comparison['assertion'] != 'revealed-panel':
            continue
        before = comparison['before']['panel']
        after = comparison['after']['panel']
        if before != ['bash']:
            outcome = 'unexpected-baseline'
        elif after == [''] and comparison['before'] == {**comparison['after'], 'panel': before}:
            outcome = 'blank-title'
        elif after == ['panel-A, split 1 of 2', 'panel-B, split 2 of 2']:
            outcome = 'restored-old-split'
        elif comparison['passed']:
            outcome = 'pass'
        else:
            outcome = 'other-mismatch'
        outcomes.append(dict(iteration=comparison['iteration'], outcome=outcome,
                             before=before, after=after))
    if result['status'] != 'assertion':
        outcomes.append(dict(outcome='harness-error', detail=result.get('error', result['status']).splitlines()[0]))
    return outcomes


def worker(workspace, roles_path, launch_args, immediate_close):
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
                def bash_panel():
                    shape = ui.shape(ui.inventory())
                    return shape if shape['panel'] == ['bash'] else None

                seeded = ui.wait_for(bash_panel, 'Could not establish the single Bash panel')
            before = (seeded if label == 'revealed-panel' and immediate_close
                      else ui.shape(ui.ready_snapshot(config=gate.config)))
            for iteration in range(rounds):
                after = gate.transition('close-reopen', panel_rows=1 if label == 'revealed-panel' else 0)
                if label == 'revealed-panel':
                    gate.compare(label, 'close-reopen', iteration, before, after)
                else:
                    ui.record('diagnostic-prerequisite-comparison', label=label, matched=before == after)
            if gate.last_terminal_id is not None:
                editors = [t for g in ui.inventory()['groups'] for t in g['tabs']
                           if t['selected'] and (t['resource'] or '').isdecimal()]
                if len(editors) == 1:
                    gate.last_terminal_id = int(editors[0]['resource'])

        original_command = gate.command

        def command(label):
            if label == 'Terminal: Move Terminal into Panel' and gate.last_terminal_id is not None:
                editors = [t for group in ui.inventory()['groups'] for t in group['tabs']
                           if t['resource'] == str(gate.last_terminal_id)]
                if len(editors) == 1:
                    ui.focus_terminal(editors[0]['label'], 'editor')
            original_command(label)

        gate.command = command
        gate.both = close_only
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workspace', type=Path, default=Path.cwd())
    parser.add_argument('--roles', type=Path)
    parser.add_argument('--root')
    parser.add_argument('--stage')
    parser.add_argument('--output', type=Path)
    parser.add_argument('--attempts', type=int, default=12)
    parser.add_argument('--outcome', choices=('both', 'blank-title', 'restored-old-split'), default='both')
    parser.add_argument('--classify', type=Path, nargs='+')
    parser.add_argument('--immediate-close', action='store_true',
                        help='Close on the first inventory that shows one Bash terminal')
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
               args.immediate_close)
        return 0
    output.mkdir(parents=True, exist_ok=False)
    wanted = {'blank-title', 'restored-old-split'} if args.outcome == 'both' else {args.outcome}
    seen = set()
    for n in range(1, args.attempts + 1):
        folder = output / str(n)
        command = ['nice', '-n', '19', sys.executable, '-B', str(Path(__file__).resolve()),
                   '--worker', '--workspace', str(workspace), '--roles', str(roles), '--root', args.root,
                   '--stage', args.stage, '--output', str(folder)]
        if args.immediate_close:
            command.append('--immediate-close')
        with (output / f'{n}.log').open('w') as log:
            completed = subprocess.run(command, cwd=workspace, stdout=log, stderr=subprocess.STDOUT)
        try:
            outcomes = classify(folder)
        except (OSError, KeyError, ValueError, RuntimeError) as error:
            outcomes = [dict(outcome='harness-error', detail=str(error))]
        seen.update(item['outcome'] for item in outcomes)
        receipt = json.dumps(dict(attempt=n, exit=completed.returncode, outcomes=outcomes))
        with (output / 'observations.jsonl').open('a') as log:
            log.write(receipt + '\n')
        print(receipt, flush=True)
        if wanted <= seen:
            return 0
    return 1


if __name__ == '__main__':
    sys.exit(main())
