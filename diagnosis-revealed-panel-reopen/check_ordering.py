"""Read and validate the controlled ordering experiment's settled evidence."""
import argparse
import hashlib
import json
from pathlib import Path

OLD_SPLIT = ['panel-A, split 1 of 2', 'panel-B, split 2 of 2']
COMMIT = '9ac14952213b3152c94ee1199a997b4b73c24a8e'


def read(folder):
    raw = (folder / 'trial/result.json').read_bytes()
    result = json.loads(raw)
    disposal = json.loads((folder / 'server-finished.json').read_text())
    retirement = json.loads((folder / 'removed.json').read_text())
    if (result['status'] != 'assertion' or result['sourceCommit'] != COMMIT
            or not result['cleanup']['removed'] or not disposal['disposed'] or not retirement['removed']):
        raise ValueError(f'Unverified product assertion or cleanup at {folder}')
    events = [json.loads(line) for line in (folder / 'trial/events.jsonl').read_text().splitlines()]
    armed, = [event for event in events if event.get('stage') == 'split-ordering-armed']
    before, = [event for event in events if event.get('stage') == 'split-ordering-before']
    after, = [event for event in events if event.get('stage') == 'split-ordering-after']
    comparison, = result['comparisons']
    if (comparison['assertion'], comparison['lifecycle'], before['panel']) != ('revealed-panel', 'close-reopen', ['bash']):
        raise ValueError(f'Unexpected comparison at {folder}')
    if (comparison['before']['panel'], comparison['after']['panel']) != (before['panel'], after['panel']):
        raise ValueError(f'Observation differs from the comparison at {folder}')
    mode = armed['mode']
    if mode == 'hold-both':
        restore, = after['restore']
        ptys = {process['id']: process['title'] for process in restore['processes']}
        held_ids = {event['id'] for event in before['events'] if event['type'] == 'held-shutdown'}
        if (after['panel'] != OLD_SPLIT or result['passed'] or restore['layoutIds'] != armed['layoutIds']
                or [ptys.get(pid) for pid in restore['layoutIds']] != ['panel-A', 'panel-B']
                or set(armed['layoutIds']) != held_ids
                or not any(event['type'] == 'held-layout' and len(event['layoutIds']) == 1
                           and event['layoutIds'][0] not in held_ids for event in before['events'])):
            raise ValueError(f'Old split reproduction not confirmed at {folder}')
    elif mode == 'flush-layout-on-close':
        restore, = after['restore']
        ptys = {process['id']: process['title'] for process in restore['processes']}
        held_ids = {event['id'] for event in before['events'] if event['type'] == 'held-shutdown'}
        current_layout = [event['layoutIds'] for event in before['events']
                          if event['type'] == 'held-layout'][-1]
        if (len(after['panel']) != 1 or len(current_layout) != 1
                or restore['layoutIds'] != current_layout
                or [ptys.get(pid) for pid in current_layout] != ['bash']
                or [ptys.get(pid) for pid in armed['layoutIds']] != ['panel-A', 'panel-B']
                or set(armed['layoutIds']) != held_ids):
            raise ValueError(f'Close-time layout publication did not isolate the cause at {folder}')
    elif mode == 'control':
        restore, = after['restore']
        ptys = {process['id']: process['title'] for process in restore['processes']}
        if (len(after['panel']) != 1 or len(restore['layoutIds']) != 1
                or set(restore['layoutIds']) & set(armed['layoutIds'])
                or [ptys.get(pid) for pid in restore['layoutIds']] != ['bash']
                or any(event['type'].startswith('held-') for event in before['events'])):
            raise ValueError(f'No-holds split control failed at {folder}')
    return dict(run=folder.name, mode=mode, sourceCommit=COMMIT, finishedAt=result['finishedAt'],
                oldLayoutIds=armed['layoutIds'], before=before['panel'], after=after['panel'],
                events=before['events'], restore=after['restore'], comparisonPassed=result['passed'],
                resultSHA256=hashlib.sha256(raw).hexdigest(), clientAndServerRemoved=True)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('folders', nargs='+', type=Path)
    args = cli.parse_args()
    print(json.dumps([read(folder) for folder in args.folders], indent=2))


if __name__ == '__main__':
    main()
