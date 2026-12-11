import hashlib, json, os, shutil, sys, tempfile
from pathlib import Path

roles = json.load(sys.stdin)
source = Path(roles['server']).resolve(strict=True)
oldroot = Path(roles['installPath']).resolve(strict=True)
assert oldroot.is_relative_to(Path.home()) and oldroot.stat().st_uid == os.getuid()
assert shutil.disk_usage(Path.home()).free >= 50_000_000_000
root = Path(tempfile.mkdtemp(prefix='vrt-direct-pty-trace-', dir=Path.home()))
dest = root/'server-root'
shutil.copytree(oldroot, dest, symlinks=True, copy_function=os.link)
server = dest/source.relative_to(oldroot)
rel='vs/platform/terminal/node/ptyService.js'
p = server/'out'/rel
raw = p.read_bytes()
assert hashlib.sha256(raw).hexdigest() == roles['outputHashes'][rel]
s = raw.decode()
def log(needle, suffix):
    global s
    assert s.count(needle) == 1, needle
    s = s.replace(needle, needle + '\n    this._logService.info("VRT-DIRECT-TRACE " + JSON.stringify(' + suffix + '));')
log('async serializeTerminalState(ids) {',
    '{event:"serialize-request", ids, ptys:[...this._ptys].map(([id,p])=>({id,pid:p.pid,written:p.hasWrittenData}))}')
log('const serialized = {\n      version: 1,\n      state: await Promise.all(promises)\n    };',
    '{event:"serialize-result", state:serialized.state.map(x=>({id:x.id,title:x.processDetails.title,pid:x.processDetails.pid}))}')
log('async setTerminalLayoutInfo(args) {', '{event:"layout-set", workspace:args.workspaceId, tabs:args.tabs}')
log('const layout = this._workspaceLayoutInfos.get(args.workspaceId);',
    '{event:"layout-get", workspace:args.workspaceId, tabs:layout?.tabs, present:[...this._ptys.keys()]}')
log('const tabs = expandedTabs.filter((t) => t.terminals.length > 0);',
    '{event:"layout-return", workspace:args.workspaceId, tabs:tabs.map(t=>t.terminals.map(x=>({id:x.terminal.id,title:x.terminal.title,pid:x.terminal.pid,orphan:x.terminal.isOrphan}))) }')
log('this._logService.info(`Revived process, old id ${oldId} -> new id ${newId}`);',
    '{event:"revive",workspace:workspaceId,old:terminal.id,new:newId,title:terminal.processDetails.title}')
tmp = p.with_suffix('.trace-new')
tmp.write_text(s)
tmp.replace(p)
roles['server']=str(server)
roles['installPath']=str(dest)
roles['outputHashes'][rel]=hashlib.sha256(p.read_bytes()).hexdigest()
print(json.dumps(roles,indent=2))
