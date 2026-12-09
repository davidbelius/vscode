"""Stage a private, instrumented copy of the combined Stable client."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil

PREFIX = Path('vs/workbench/contrib/terminal/browser')
BACKEND = PREFIX / 'remoteTerminalBackend.js'
PTY = PREFIX / 'remotePty.js'
COMMIT = '9ac14952213b3152c94ee1199a997b4b73c24a8e'


def replace_once(source, anchor, new):
    if source.count(anchor) != 1:
        raise ValueError(f'Expected one instrumentation anchor: {anchor}')
    return source.replace(anchor, new)


def backend(source):
    source = replace_once(source, '  async setTerminalLayoutInfo(layout) {', '''  async setTerminalLayoutInfo(layout) {
    const diagnostic = globalThis.__vrtSplit ??= {
      events: [],
      lastLayout: undefined,
      capture(mode) {
        if (this.armed || !['control', 'hold-layout', 'hold-shutdown', 'hold-both', 'flush-layout-on-close'].includes(mode)) {
          throw new Error('Unexpected ordering probe mode');
        }
        const tabs = this.lastLayout?.tabs?.filter(tab => tab.terminals.length);
        if (tabs?.length !== 1 || tabs[0].terminals.length !== 2) {
          throw new Error('Expected one acknowledged two-PTY split layout');
        }
        this.armed = { mode, layoutIds: tabs[0].terminals.map(t => t.terminal) };
        this.events.push({ type: 'armed', ...this.armed });
        return this.armed;
      }
    };
    const layoutIds = layout?.tabs?.flatMap(tab => tab.terminals.map(t => t.terminal)) ?? [];
    const mode = diagnostic.armed?.mode;
    if (['hold-layout', 'hold-both', 'flush-layout-on-close'].includes(mode) &&
        JSON.stringify(layoutIds) !== JSON.stringify(diagnostic.armed.layoutIds)) {
      diagnostic.pendingLayout = layout;
      diagnostic.events.push({ type: 'held-layout', layoutIds });
      return new Promise(() => {});
    }''')
    source = replace_once(source,
        '    await this._remoteTerminalChannel.setTerminalLayoutInfo(layout);',
        '''    await this._remoteTerminalChannel.setTerminalLayoutInfo(layout);
    diagnostic.lastLayout = layout;''')
    source = replace_once(source,
        '    const reviveBufferState = this._deserializeTerminalState(serializedState);',
        '''    const reviveBufferState = this._deserializeTerminalState(serializedState);
    const savedLayout = this._storageService.get(TerminalStorageKeys.TerminalLayoutInfo, StorageScope.WORKSPACE);
    (globalThis.__vrtSplitRestore ??= []).push({
      layoutIds: savedLayout ? JSON.parse(savedLayout).tabs.flatMap(tab => tab.terminals.map(t => t.terminal)) : [],
      processes: (reviveBufferState ?? []).map(state => ({ id: state.id, title: state.processDetails.title }))
    });''')
    source = replace_once(source, '    const ids = Array.from(this._ptys.keys());',
        '''    const diagnostic = globalThis.__vrtSplit;
    if (diagnostic?.armed?.mode === 'flush-layout-on-close') {
      const layout = diagnostic.pendingLayout;
      const layoutIds = layout?.tabs?.flatMap(tab => tab.terminals.map(t => t.terminal)) ?? [];
      if (layoutIds.length !== 1 || diagnostic.armed.layoutIds.includes(layoutIds[0])) {
        throw new Error('Expected the genuine replacement layout before shutdown serialization');
      }
      await this._remoteTerminalChannel.setTerminalLayoutInfo(layout);
      this._storageService.store(TerminalStorageKeys.TerminalLayoutInfo, JSON.stringify(layout), StorageScope.WORKSPACE, StorageTarget.MACHINE);
    }
    const ids = Array.from(this._ptys.keys());''')
    return source


def pty(source):
    return replace_once(source, '      this._remoteTerminalChannel.shutdown(this.id, immediate);',
        '''      const diagnostic = globalThis.__vrtSplit;
      const armed = diagnostic?.armed;
      if (['hold-shutdown', 'hold-both', 'flush-layout-on-close'].includes(armed?.mode) && armed.layoutIds.includes(this.id)) {
        diagnostic.events.push({ type: 'held-shutdown', id: this.id });
        return;
      }
      this._remoteTerminalChannel.shutdown(this.id, immediate);''')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ('source', 'donor', 'output'):
        cli.add_argument(name, type=Path)
    args = cli.parse_args()
    original, donor, output = args.source.resolve(strict=True), args.donor.resolve(strict=True), args.output.absolute()
    metadata = json.loads((original / 'qualification-stage.json').read_text())
    if metadata['sourceCommit'] != COMMIT or not (donor / 'minimist/package.json').is_file():
        raise ValueError('Expected the recorded client and extracted runtime dependencies')
    shutil.copytree(original, output, symlinks=True, copy_function=os.link,
                    ignore=lambda folder, names: ['node_modules'] if Path(folder) == original / 'resources/app' else [])
    app = output / 'resources/app'
    (app / 'node_modules').symlink_to(donor, target_is_directory=True)
    for relative, instrument in [(BACKEND, backend), (PTY, pty)]:
        path = app / 'out' / relative
        original_bytes = path.read_bytes()
        if relative.as_posix() in metadata['outputHashes']:
            if hashlib.sha256(original_bytes).hexdigest() != metadata['outputHashes'][relative.as_posix()]:
                raise ValueError(f'Original stage has drifted at {relative}')
        replacement = path.with_suffix('.diagnostic')
        replacement.write_text(instrument(original_bytes.decode()))
        replacement.replace(path)
        metadata['outputHashes'][relative.as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    metadata.update(stageRoot=str(output), executable=str(output / Path(metadata['executable']).name))
    replacement = output / 'qualification-stage.new'
    replacement.write_text(json.dumps(metadata))
    replacement.replace(output / 'qualification-stage.json')


if __name__ == '__main__':
    main()
