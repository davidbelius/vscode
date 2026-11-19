/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import assert from 'assert';
import { EventEmitter } from 'events';
import { Emitter, Event } from '../../../../base/common/event.js';
import { URI } from '../../../../base/common/uri.js';
import { upcastPartial } from '../../../../base/test/common/mock.js';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../../base/test/common/utils.js';
import { ICodeWindow, ILoadEvent } from '../../../window/electron-main/window.js';
import { ILocalPtyOwnerEpoch } from '../../common/terminal.js';
import { LocalPtyOwnerWindow } from '../../electron-main/localPtyOwnerWindow.js';

suite('LocalPtyOwnerWindow', () => {
	const store = ensureNoDisposablesAreLeakedInTestSuite();
	function fixture(empty = false) {
		const state = { loading: false, destroyed: false, workspace: empty ? undefined : { id: 'old', configPath: URI.file('/old.code-workspace') } };
		const contents = Object.assign(new EventEmitter(), { isLoadingMainFrame: () => state.loading, isDestroyed: () => state.destroyed });
		const willLoad = store.add(new Emitter<ILoadEvent>());
		const close = store.add(new Emitter<void>());
		const window = upcastPartial<ICodeWindow>({
			id: 1,
			win: upcastPartial<NonNullable<ICodeWindow['win']>>({ webContents: upcastPartial<NonNullable<ICodeWindow['win']>['webContents']>(upcastPartial<Pick<NonNullable<ICodeWindow['win']>['webContents'], 'isDestroyed' | 'isLoadingMainFrame'>>(contents)) }),
			config: upcastPartial<NonNullable<ICodeWindow['config']>>({}),
			get openedWorkspace() { return state.workspace; },
			backupPath: '/backups/empty-identity', isExtensionDevelopmentHost: false,
			onWillLoad: willLoad.event, onDidClose: close.event, onDidDestroy: Event.None
		});
		const epochs: ILocalPtyOwnerEpoch[] = [];
		const gate = store.add(new LocalPtyOwnerWindow(window, epoch => epochs.push(epoch)));
		const prepare = (id = 'new') => willLoad.fire(upcastPartial<ILoadEvent>({ workspace: { id, configPath: URI.file('/' + id + '.code-workspace') } }));
		return { state, contents, close, gate, epochs, prepare };
	}

	test('initial loaded workspace and empty identity come from committed CodeWindow state', async () => {
		const regular = fixture(); const empty = fixture(true);
		assert.deepStrictEqual([await regular.gate.acquire(), await empty.gate.acquire()], [
			{ windowId: 1, generation: 1, workspaceId: 'old' }, { windowId: 1, generation: 1, workspaceId: 'empty-identity' }
		]);
	});

	test('preparation cancellation and in-page navigation retain the committed epoch', async () => {
		const { state, contents, gate, epochs, prepare } = fixture();
		prepare(); state.loading = true;
		contents.emit('did-navigate-in-page', {}, 'same-document', true);
		state.loading = false;
		contents.emit('did-fail-provisional-load', {}, -3, 'cancelled', '', true);
		assert.deepStrictEqual({ owner: await gate.acquire(), generations: epochs.map(e => e.generation) }, {
			owner: { windowId: 1, generation: 1, workspaceId: 'old' }, generations: [1]
		});
	});

	test('committed epoch is published before acquisition opens on actual finished workspace', async () => {
		const { state, contents, gate, epochs, prepare } = fixture();
		prepare(); state.loading = true;
		const acquiring = gate.acquire();
		contents.emit('did-navigate');
		assert.deepStrictEqual(epochs.map(e => e.generation), [1, 2]);
		state.workspace = { id: 'new', configPath: URI.file('/new.code-workspace') };
		state.loading = false; contents.emit('did-finish-load');
		assert.deepStrictEqual(await acquiring, { windowId: 1, generation: 2, workspaceId: 'new' });
	});

	test('stale finish before commit and wrong committed workspace never open acquisition', async () => {
		const { state, contents, gate, prepare } = fixture();
		prepare(); contents.emit('did-finish-load');
		assert.strictEqual(await gate.acquire(5), undefined);
		state.loading = true; contents.emit('did-navigate');
		state.loading = false; contents.emit('did-finish-load');
		assert.strictEqual(await gate.acquire(5), undefined);
	});

	test('overlapping load and post-commit failure fail closed without restoring previous document', async () => {
		const { state, contents, gate, epochs, prepare } = fixture();
		prepare(); state.loading = true; prepare('overlap'); contents.emit('did-navigate');
		state.workspace = { id: 'overlap', configPath: URI.file('/overlap.code-workspace') };
		state.loading = false; contents.emit('did-finish-load');
		contents.emit('did-fail-load', {}, -2, 'failed', '', true);
		assert.deepStrictEqual({ owner: await gate.acquire(5), generations: epochs.map(e => e.generation) }, { owner: undefined, generations: [1, 2] });
	});

	test('close invalidates epoch and disposes queued acquisition and native event listeners', async () => {
		const { contents, gate, epochs, prepare, close } = fixture();
		prepare(); const pending = gate.acquire(); close.fire();
		assert.deepStrictEqual({ owner: await pending, listeners: contents.eventNames(), generations: epochs.map(e => e.generation) }, { owner: undefined, listeners: [], generations: [1, 2] });
	});
});
