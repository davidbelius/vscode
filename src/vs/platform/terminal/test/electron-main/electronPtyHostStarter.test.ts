/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { deepStrictEqual } from 'assert';
import { BrowserWindow, IpcMainEvent, MessagePortMain } from 'electron';
import { EventEmitter } from 'events';
import { createSandbox } from 'sinon';
import { Event } from '../../../../base/common/event.js';
import { URI } from '../../../../base/common/uri.js';
import { upcastPartial } from '../../../../base/test/common/mock.js';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../../base/test/common/utils.js';
import { validatedIpcMain } from '../../../../base/parts/ipc/electron-main/ipcMain.js';
import { IConfigurationService } from '../../../configuration/common/configuration.js';
import { IEnvironmentMainService } from '../../../environment/electron-main/environmentMainService.js';
import { ILifecycleMainService } from '../../../lifecycle/electron-main/lifecycleMainService.js';
import { NullLogService } from '../../../log/common/log.js';
import { ICodeWindow } from '../../../window/electron-main/window.js';
import { IWindowsMainService } from '../../../windows/electron-main/windows.js';
import { ElectronPtyHostStarter } from '../../electron-main/electronPtyHostStarter.js';

suite('ElectronPtyHostStarter main-derived port payload', () => {
	const store = ensureNoDisposablesAreLeakedInTestSuite();
	const sandbox = createSandbox();
	teardown(() => sandbox.restore());

	async function createConnection(destroyed: boolean, knownWindow = true, windowDestroyed = false, closesDuringConnect = false) {
		let onConnection: (event: IpcMainEvent, nonce: string) => void;
		sandbox.stub(validatedIpcMain, 'on').callsFake((channel, listener) => {
			deepStrictEqual(channel, 'vscode:createPtyHostMessageChannel');
			onConnection = listener;
			return validatedIpcMain;
		});
		sandbox.stub(validatedIpcMain, 'removeHandler');
		const close = sandbox.spy();
		const port = upcastPartial<MessagePortMain>({ close });
		const connect = sandbox.stub().callsFake(() => { if (closesDuringConnect) { destroyed = true; } return port; });
		const postMessage = sandbox.spy();
		const contents = Object.assign(new EventEmitter(), { id: 123, isDestroyed: () => destroyed, isLoadingMainFrame: () => false, postMessage });
		const sender = upcastPartial<IpcMainEvent['sender']>(upcastPartial<Pick<IpcMainEvent['sender'], 'id' | 'isDestroyed' | 'isLoadingMainFrame'>>(contents));
		const nativeWindow = upcastPartial<BrowserWindow>({ id: 77, webContents: sender, isDestroyed: () => windowDestroyed });
		const window = upcastPartial<ICodeWindow>({ id: 77, win: nativeWindow, config: upcastPartial<NonNullable<ICodeWindow['config']>>({}),
			openedWorkspace: { id: 'workspace', uri: URI.file('/workspace') }, onWillLoad: Event.None, onDidClose: Event.None, onDidDestroy: Event.None });
		const event = upcastPartial<IpcMainEvent>({ sender });
		sandbox.stub(BrowserWindow, 'fromWebContents').withArgs(sender).returns(knownWindow ? nativeWindow : null);
		const starter = store.add(new ElectronPtyHostStarter(
			{ graceTime: 60000, shortGraceTime: 6000, scrollback: 100 },
			upcastPartial<IConfigurationService>({}), upcastPartial<IEnvironmentMainService>({}),
			upcastPartial<ILifecycleMainService>({ onWillShutdown: Event.None, onWillUnloadWindow: Event.None, onDidFailUnloadWindow: Event.None }), new NullLogService(),
			upcastPartial<IWindowsMainService>({ getWindowById: () => window })
		));
		Reflect.set(starter, 'utilityProcess', { connect, postMessage: sandbox.spy() });
		onConnection!(event, 'port-nonce');
		// The registered nonce callback awaits committed owner acquisition.
		await new Promise<void>(resolve => setImmediate(resolve));
		return { connect, close, postMessage, port };
	}

	test('connection supplies committed main window generation and workspace', async () => {
		const { connect } = await createConnection(false);
		deepStrictEqual(connect.firstCall.args, [{ kind: 'localPtyOwner', owner: { windowId: 77, generation: 1, workspaceId: 'workspace' } }]);
	});

	test('destroyed sender creates no connection and posts nothing', async () => {
		const { connect, close, postMessage } = await createConnection(true);
		deepStrictEqual({ connects: connect.callCount, closes: close.callCount, posts: postMessage.callCount }, { connects: 0, closes: 0, posts: 0 });
	});

	test('live sender receives exact nonce and port without closing it', async () => {
		const { close, postMessage, port } = await createConnection(false);
		deepStrictEqual({ closes: close.callCount, posts: postMessage.args }, { closes: 0, posts: [['vscode:createPtyHostMessageChannelResult', 'port-nonce', [port]]] });
	});

	test('unknown main window rejects the matching nonce before port creation', async () => {
		const { connect, close, postMessage } = await createConnection(false, false);
		deepStrictEqual({ connects: connect.callCount, closes: close.callCount, posts: postMessage.args }, { connects: 0, closes: 0,
			posts: [['vscode:createPtyHostMessageChannelResult', { nonce: 'port-nonce', error: 'Local terminal window is unavailable', fatal: true }]] });
	});

	test('destroyed main window rejects the matching nonce before port creation', async () => {
		const { connect, close, postMessage } = await createConnection(false, true, true);
		deepStrictEqual({ connects: connect.callCount, closes: close.callCount, posts: postMessage.args }, { connects: 0, closes: 0,
			posts: [['vscode:createPtyHostMessageChannelResult', { nonce: 'port-nonce', error: 'Local terminal window is unavailable', fatal: true }]] });
	});

	test('sender closing during connect closes port instead of transferring it', async () => {
		const { close, postMessage } = await createConnection(false, true, false, true);
		deepStrictEqual({ closes: close.callCount, posts: postMessage.callCount }, { closes: 1, posts: 0 });
	});
});
