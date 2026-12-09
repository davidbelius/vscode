"""Control the ordering of real terminal persistence RPCs during one Remote SSH reopen."""
import argparse
import json
import runpy
import sys
import tempfile
import types
from pathlib import Path

COMMIT = '9ac14952213b3152c94ee1199a997b4b73c24a8e'
MODES = ('control', 'hold-layout', 'hold-shutdown', 'hold-both', 'flush-layout-on-close')
OLD_SPLIT = ['panel-A, split 1 of 2', 'panel-B, split 2 of 2']


def worker(workspace, args):
    workflow = workspace / 'workflow'
    sys.path.insert(0, str(workflow))
    source_path = workflow / 'qualify_linux_issue.py'
    roles = json.loads(args.roles.read_text())
    if roles['clientSourceCommit'] != COMMIT:
        raise ValueError('Expected the exact combined client commit')
    linux = types.ModuleType('qualify_linux_issue')
    linux.__file__ = str(source_path)
    sys.modules[linux.__name__] = linux

    def scenario(gate):
        ui = linux.ui
        gate.open('alpha.txt')
        gate.command('Terminal: Create New Terminal')
        gate.rename('panel-A')
        gate.command('Terminal: Split Terminal')
        gate.rename('panel-B')
        ui.wait_for(lambda: ui.shape(ui.inventory())['panel'] == OLD_SPLIT,
                    'The exact named split did not appear')
        ui.wait_for(lambda: ui.evaluate(
            'globalThis.__vrtSplit?.lastLayout?.tabs?.some(tab => tab.terminals.length === 2) ?? false'
        ), 'Remote backend did not acknowledge the actual split layout')
        mode = json.dumps(args.mode)
        armed = ui.evaluate(f'globalThis.__vrtSplit.capture({mode})')
        ui.record('split-ordering-armed', **armed)

        for title in OLD_SPLIT:
            name = title.split(', split ')[0]
            ui.focus_terminal(name, 'panel')
            ui.command('Terminal: Kill the Active Terminal Instance')
            ui.wait_for(lambda: ui.terminal_id_or_none(name, 'panel') is None, f'{name} remains in panel')
        gate.command('Terminal: Create New Terminal')
        ui.wait_for(lambda: ui.shape(ui.inventory())['panel'] == ['bash'],
                    'The live panel did not switch to one Bash terminal')

        def pending():
            return ui.evaluate('globalThis.__vrtSplit.events')

        if args.mode in ('hold-layout', 'hold-both', 'flush-layout-on-close'):
            ui.wait_for(lambda: any(e['type'] == 'held-layout' and len(e['layoutIds']) == 1
                                        for e in pending()), 'Did not intercept the outgoing Bash layout')
        if args.mode in ('hold-shutdown', 'hold-both', 'flush-layout-on-close'):
            ui.wait_for(lambda: {e['id'] for e in pending() if e['type'] == 'held-shutdown'}
                        == set(armed['layoutIds']), 'Did not intercept the exact two old shutdowns')
        before = ui.shape(ui.ready_snapshot(config=gate.config))
        ui.record('split-ordering-before', panel=before['panel'], events=pending())
        if before['panel'] != ['bash']:
            raise AssertionError('The pre-close snapshot must contain only Bash')

        after = gate.transition('close-reopen', panel_rows=1)
        disk_restore = ui.evaluate('globalThis.__vrtSplitRestore ?? []')
        ui.record('split-ordering-after', panel=after['panel'], restore=disk_restore)
        gate.compare('revealed-panel', 'close-reopen', 0, before, after)

    source = source_path.read_text()
    anchor = '            def startup(gate):\n'
    if source.count(anchor) != 1:
        raise ValueError('Row 5 startup entry point differs')
    source = source.replace(anchor, anchor + '                return _split_ordering_scenario(gate)\n')
    suite = "5: (startup, 'startup layout')"
    if source.count(suite) != 1:
        raise ValueError('Row 5 suite label differs')
    source = source.replace(suite, "5: (startup, 'focused revealed-panel ordering control')")
    linux._split_ordering_scenario = scenario
    exec(compile(source, str(source_path), 'exec'), vars(linux))
    candidates = linux.qualification_candidates
    linux.qualification_candidates = lambda row: {**candidates(row), COMMIT: 'Stable'} if row == 5 else candidates(row)

    runner = workflow / 'qualify_remote.py'
    source = runner.read_text()
    for anchor, updated in [('if row == 13 else', 'if row in (5, 13) else'),
                            ('if args.row == 13 else', 'if args.row in (5, 13) else')]:
        if source.count(anchor) != 1:
            raise ValueError(f'Maintained runner changed at {anchor}')
        source = source.replace(anchor, updated)
    with tempfile.TemporaryDirectory(prefix='vrt-split-ordering-') as scratch:
        private_runner = Path(scratch) / runner.name
        private_runner.write_text(source)
        sys.argv = [str(private_runner), 'ssh', '--row', '5', '--root', args.root,
                    '--stage', args.stage, '--server-receipt', str(args.roles.resolve()),
                    '--output', str(args.output.resolve()), '--full-startup',
                    '--display', args.display, '--xauthority', args.xauthority]
        runpy.run_path(str(private_runner), run_name='__main__')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workspace', type=Path, default=Path.cwd())
    cli.add_argument('--roles', type=Path, required=True)
    cli.add_argument('--root', required=True)
    cli.add_argument('--stage', required=True)
    cli.add_argument('--display', required=True)
    cli.add_argument('--xauthority', required=True)
    cli.add_argument('--output', type=Path, required=True)
    cli.add_argument('--mode', choices=MODES, required=True)
    args = cli.parse_args()
    worker(args.workspace.resolve(), args)


if __name__ == '__main__':
    main()
