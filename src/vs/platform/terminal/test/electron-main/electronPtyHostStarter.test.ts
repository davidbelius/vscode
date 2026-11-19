/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { deepStrictEqual } from 'assert';
import { BrowserWindow, IpcMainEvent, MessagePortMain } from 'electron';
import { createSandbox } from 'sinon';
import { Event } from '../../../../base/common/event.js';
import { upcastPartial } from '../../../../base/test/common/mock.js';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../../base/test/common/utils.js';
import { validatedIpcMain } from '../../../../base/parts/ipc/electron-main/ipcMain.js';
import { IConfigurationService } from '../../../configuration/common/configuration.js';
import { IEnvironmentMainService } from '../../../environment/electron-main/environmentMainService.js';
import { ILifecycleMainService } from '../../../lifecycle/electron-main/lifecycleMainService.js';
import { NullLogService } from '../../../log/common/log.js';
import { ElectronPtyHostStarter } from '../../electron-main/electronPtyHostStarter.js';

suite('ElectronPtyHostStarter main-derived port payload', () => {
	const store = ensureNoDisposablesAreLeakedInTestSuite();
	const sandbox = createSandbox();
	teardown(() => sandbox.restore());

	function createConnection(destroyed: boolean, knownWindow = true, windowDestroyed = false, closesDuringConnect = false) {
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
		const event = upcastPartial<IpcMainEvent>({ sender: { id: 123, isDestroyed: () => destroyed, postMessage } });
		sandbox.stub(BrowserWindow, 'fromWebContents').withArgs(event.sender).returns(knownWindow ? upcastPartial<BrowserWindow>({ id: 77, isDestroyed: () => windowDestroyed }) : null);
		const starter = store.add(new ElectronPtyHostStarter(
			{ graceTime: 60000, shortGraceTime: 6000, scrollback: 100 },
			upcastPartial<IConfigurationService>({}), upcastPartial<IEnvironmentMainService>({}),
			upcastPartial<ILifecycleMainService>({ onWillShutdown: Event.None }), new NullLogService()
		));
		// Mock only the existing connect dependency; execute the actual registered callback.
		Reflect.set(starter, 'utilityProcess', { connect });
		onConnection!(event, 'port-nonce');
		return { connect, close, postMessage, port };
	}

	test('connection supplies main-derived window identity instead of undefined payload', () => {
		const { connect } = createConnection(false);
		deepStrictEqual(connect.firstCall.args[0]?.owner?.windowId, 77);
	});

	test('destroyed sender closes transferred port without posting it', () => {
		const { connect, close, postMessage } = createConnection(true);
		deepStrictEqual({ connects: connect.callCount, closes: close.callCount, posts: postMessage.callCount }, { connects: 1, closes: 1, posts: 0 });
	});

	test('live sender receives exact nonce and port without closing it', () => {
		const { close, postMessage, port } = createConnection(false);
		deepStrictEqual({ closes: close.callCount, posts: postMessage.args }, { closes: 0, posts: [['vscode:createPtyHostMessageChannelResult', 'port-nonce', [port]]] });
	});

	test('unknown main window closes unbound port without metadata transfer', () => {
		const { connect, close, postMessage } = createConnection(false, false);
		deepStrictEqual({ payload: connect.firstCall.args[0], closes: close.callCount, posts: postMessage.callCount }, { payload: undefined, closes: 1, posts: 0 });
	});

	test('destroyed main window closes unbound port without metadata transfer', () => {
		const { connect, close, postMessage } = createConnection(false, true, true);
		deepStrictEqual({ payload: connect.firstCall.args[0], closes: close.callCount, posts: postMessage.callCount }, { payload: undefined, closes: 1, posts: 0 });
	});

	test('sender closing during connect closes port instead of transferring it', () => {
		const { close, postMessage } = createConnection(false, true, false, true);
		deepStrictEqual({ closes: close.callCount, posts: postMessage.callCount }, { closes: 1, posts: 0 });
	});
});
