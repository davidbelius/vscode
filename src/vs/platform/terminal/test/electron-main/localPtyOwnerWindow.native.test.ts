/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { deepStrictEqual } from 'assert';
import { BrowserWindow } from 'electron';
import { once } from 'events';
import { writeFileSync } from 'fs';
import { join } from 'path';
import { Emitter, Event } from '../../../../base/common/event.js';
import { toDisposable } from '../../../../base/common/lifecycle.js';
import { URI } from '../../../../base/common/uri.js';
import { upcastPartial } from '../../../../base/test/common/mock.js';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../../base/test/common/utils.js';
import { ICodeWindow, ILoadEvent, LoadReason } from '../../../window/electron-main/window.js';
import { LocalPtyOwnerWindow } from '../../electron-main/localPtyOwnerWindow.js';

suite('LocalPtyOwnerWindow native event ordering', () => {
	const store = ensureNoDisposablesAreLeakedInTestSuite();
	test('same-workspace native document reload opens the committed owner', async () => {
		const file = join(process.cwd(), '.build', 'owner-gate-native-document.html');
		writeFileSync(file, '<!doctype html><meta charset="utf-8"><title>Owned gate native event test</title><p>Workflow fixture</p>');
		const window = new BrowserWindow({ show: false, webPreferences: { sandbox: true, contextIsolation: true } });
		const contents = window.webContents;
		store.add(toDisposable(() => { if (!window.isDestroyed()) { window.destroy(); } }));
		const initialStop = once(contents, 'did-stop-loading');
		await window.loadFile(file); await initialStop;
		const load = store.add(new Emitter<ILoadEvent>());
		const workspace = { id: 'native-event-workspace', configPath: URI.file('/native-event-workspace.code-workspace') };
		const codeWindow = upcastPartial<ICodeWindow>({ id: window.id, win: window, config: upcastPartial<NonNullable<ICodeWindow['config']>>({}), openedWorkspace: workspace,
			onWillLoad: load.event, onDidClose: Event.fromNodeEventEmitter(window, 'closed'), onDidDestroy: Event.None, isExtensionDevelopmentHost: false });
		const epochs: number[] = []; const gate = store.add(new LocalPtyOwnerWindow(codeWindow, epoch => epochs.push(epoch.generation)));
		const events: object[] = [];
		for (const name of ['did-start-loading', 'did-start-navigation', 'did-navigate', 'did-frame-navigate', 'dom-ready', 'did-finish-load', 'did-stop-loading']) {
			const listener = () => events.push({ name, loading: contents.isLoadingMainFrame(), generation: Reflect.get(gate, 'generation'), workspace: Reflect.get(gate, 'workspaceId'), pending: Reflect.get(gate, 'preparing') });
			contents.on(name, listener);
			store.add(toDisposable(() => contents.removeListener(name, listener)));
		}
		load.fire({ workspace, reason: LoadReason.RELOAD });
		const stop = once(contents, 'did-stop-loading');
		await window.loadFile(file); await stop;
		const owner = await gate.acquire(20);
		console.log('GATE_NATIVE_EVENTS ' + JSON.stringify({ events, epochs, owner }));
		deepStrictEqual(owner, { windowId: window.id, generation: 2, workspaceId: workspace.id });
	});
});
