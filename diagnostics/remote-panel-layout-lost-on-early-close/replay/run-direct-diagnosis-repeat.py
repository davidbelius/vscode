from datetime import datetime, timezone
import json
from pathlib import Path
import runpy
import sys
import time

sys.path.insert(0, str(Path('workflow').resolve()))
import qualify_linux_issue as linux
linux.ui.CDP = Path('evidence/terminal-title-deterministic.D1BFLk/cdp/cdp_driver.py').resolve(strict=True)
import inspect
source = inspect.getsource(linux.exercise)
anchor = "for iteration in range(rounds):"
assert source.count(anchor)==1
source = source.replace(anchor, "for iteration in range(12 if mode == 'close-reopen' else rounds):")
scope = vars(linux).copy()
exec(compile(source, '<diagnostic repeated close/reopen>', 'exec'), scope)
original = scope['exercise']
original_remote = linux.remote

def private_shared_storage(argv, *, source=None):
    if source and argv[:2] == ['python', '-'] and argv[2] in ('launch','reopen'):
        anchor = "str(exe),str(stage/'resources/app'),'--user-data-dir='+str(user),"
        assert source.count(anchor) == 1
        source = source.replace(anchor, anchor + "'--shared-data-dir='+str(fixture/'shared-data'),")
    return original_remote(argv, source=source)

linux.remote = private_shared_storage

capture = r"""
import json, os, re, sqlite3, sys
from pathlib import Path
user, workspace, attempt = map(Path, sys.argv[1:])
assert user.resolve(strict=True) == user and user.stat().st_uid == os.getuid()
assert attempt.resolve(strict=True) == attempt and attempt.stat().st_uid == os.getuid()
rows = []
for db in sorted((user/'User/workspaceStorage').glob('*/state.vscdb')):
    identity = json.loads((db.parent/'workspace.json').read_bytes())
    if not str(identity.get('folder','')).endswith(str(workspace)):
        continue
    with sqlite3.connect(db.as_uri()+'?mode=ro', uri=True) as conn:
        selected = conn.execute("SELECT key,value FROM ItemTable WHERE key IN ('terminal.integrated.layoutInfo','terminal.integrated.bufferState')").fetchall()
    items = {}
    for key, payload in selected:
        value = json.loads(payload)
        if key.endswith('bufferState'):
            value = dict(version=value.get('version'), state=[dict(
                id=item.get('id'), details={k:item.get('processDetails',{}).get(k) for k in ('id','title','titleSource','pid','workspaceId','isOrphan')},
                replayedEvents=len(item.get('replayEvent',{}).get('events', []))
            ) for item in value['state']])
        items[key] = value
    rows.append(dict(workspaceId=db.parent.name, items=items))
events = []
pattern = re.compile(r"VRT-DIRECT-TRACE|Revived process|Expanding terminal instance|Couldn't get layout info|Reattach to wrong terminal debug info|RemoteTerminalBackend#getTerminalLayoutInfo|Exception occurred during terminal shutdown|\b(?:reviveTerminalProcesses|serializeTerminalState|setTerminalLayoutInfo|getTerminalLayoutInfo)\b")
for base in (user/'logs', attempt/'install/data/logs', attempt/'install/logs'):
    if not base.is_dir(): continue
    for log in sorted(base.rglob('*.log')):
        if log.name not in ('ptyhost.log','terminal.log','renderer.log','remoteagent.log','main.log'): continue
        with log.open(errors='replace') as stream:
            for line in stream:
                if pattern.search(line) and len(line) < 900:
                    events.append(dict(source=str(log.relative_to(base)),msg=line.strip()))
print(json.dumps(dict(workspaces=rows, logs=events)))
"""

def traced_exercise(row, launch, output, worker, **kwargs):
    reopen = kwargs['reopen']
    close_no = 0
    attempt = str(Path(launch['serverAttempt']['workspace']).parent)
    def save(label):
        path = output / (label+'.json')
        try:
            raw = linux.remote(['python','-c',capture,launch['userDataDir'],launch['serverAttempt']['workspace'],attempt])
            body = json.loads(raw)
        except Exception as exc:
            body = {'captureError': repr(exc)}
        body['capturedAt'] = datetime.now(timezone.utc).isoformat()
        path.write_text(json.dumps(body,indent=2)+'\n')
    def traced_reopen():
        nonlocal close_no
        close_no += 1
        kwargs['wait_for_close']()
        save(f'after-close-{close_no}')
        return reopen()
    kwargs['reopen'] = traced_reopen
    try:
        return original(row,launch,output,worker,**kwargs)
    finally:
        save('end-of-test')

linux.exercise = traced_exercise
sys.argv[0] = 'workflow/qualify_remote.py'
runpy.run_path(sys.argv[0],run_name='__main__')
