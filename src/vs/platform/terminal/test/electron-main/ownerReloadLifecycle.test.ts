/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { deepStrictEqual, strictEqual } from 'assert';
import { EventEmitter } from 'events';
import { createSandbox } from 'sinon';
import { DeferredPromise } from '../../../../base/common/async.js';
import { Emitter, Event } from '../../../../base/common/event.js';
import { validatedIpcMain } from '../../../../base/parts/ipc/electron-main/ipcMain.js';
import { upcastPartial } from '../../../../base/test/common/mock.js';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../../base/test/common/utils.js';
import { IConfigurationService } from '../../../configuration/common/configuration.js';
import { IEnvironmentMainService } from '../../../environment/electron-main/environmentMainService.js';
import { LifecycleMainService } from '../../../lifecycle/electron-main/lifecycleMainService.js';
import { NullLogService } from '../../../log/common/log.js';
import { IStateService } from '../../../state/node/state.js';
import { ICodeWindow, ILoadEvent, UnloadReason } from '../../../window/electron-main/window.js';
import { IWindowsMainService } from '../../../windows/electron-main/windows.js';
import { ElectronPtyHostStarter } from '../../electron-main/electronPtyHostStarter.js';

suite('Local owner reload lifecycle', () => {
	const store = ensureNoDisposablesAreLeakedInTestSuite();
	const sandbox = createSandbox();
	teardown(() => sandbox.restore());
	function fixture() {
		sandbox.stub(validatedIpcMain, 'on').returns(validatedIpcMain);
		sandbox.stub(validatedIpcMain, 'removeHandler');
		const environment = upcastPartial<IEnvironmentMainService>({ args: { _: [] } });
		const lifecycle = store.add(new LifecycleMainService(new NullLogService(), upcastPartial<IStateService>({ getItem: () => undefined }), environment));
		const renderer = lifecycle as unknown as { onBeforeUnloadWindowInRenderer(window: ICodeWindow, reason: UnloadReason): Promise<boolean>; onWillUnloadWindowInRenderer(window: ICodeWindow, reason: UnloadReason): Promise<void> };
		const before = sandbox.stub(renderer, 'onBeforeUnloadWindowInRenderer').resolves(false);
		const unload = sandbox.stub(renderer, 'onWillUnloadWindowInRenderer').resolves();
		const close = store.add(new Emitter<void>()); const load = store.add(new Emitter<ILoadEvent>());
		const contents = Object.assign(new EventEmitter(), { isDestroyed: () => false });
		const window = upcastPartial<ICodeWindow>({ id: 77, isReady: true, onDidClose: close.event, onDidDestroy: Event.None, onWillLoad: load.event,
			win: upcastPartial<NonNullable<ICodeWindow['win']>>({ webContents: upcastPartial<NonNullable<ICodeWindow['win']>['webContents']>(upcastPartial<Pick<NonNullable<ICodeWindow['win']>['webContents'], 'isDestroyed'>>(contents)) }) });
		const starter = store.add(new ElectronPtyHostStarter({ graceTime: 60000, shortGraceTime: 6000, scrollback: 100 }, upcastPartial<IConfigurationService>({}), environment, lifecycle, new NullLogService(), upcastPartial<IWindowsMainService>({ getWindowById: () => window })));
		const owner = Object.freeze({ windowId: 77, generation: 4, workspaceId: 'workspace' });
		Reflect.get(starter, 'ownerWindows').set(77, { acquire: async () => owner, current: () => true, dispose: () => { } });
		const prepare = sandbox.stub().resolves(true); const renew = sandbox.stub().resolves(true); const release = sandbox.stub().resolves();
		Reflect.set(starter, 'reloadControl', { prepare, renew, release });
		Reflect.set(starter, 'utilityProcess', {});
		return { lifecycle, window, starter, owner, before, unload, prepare, renew, release, close };
	}

	test('post-veto prepare acknowledgement precedes real renderer unload', async () => {
		const { lifecycle, window, owner, unload, prepare } = fixture();
		const started = new DeferredPromise<void>(); const acknowledgement = new DeferredPromise<boolean>();
		prepare.callsFake(() => { started.complete(); return acknowledgement.p; });
		const result = lifecycle.unload(window, UnloadReason.RELOAD);
		await started.p;
		deepStrictEqual({ calls: unload.callCount, prepare: prepare.firstCall.args }, { calls: 0, prepare: [owner, 1] });
		await acknowledgement.complete(true);
		strictEqual(await result, false); strictEqual(unload.callCount, 1);
	});

	test('renderer veto never prepares a local lease', async () => {
		const { lifecycle, window, before, unload, prepare } = fixture(); before.resolves(true);
		deepStrictEqual({ veto: await lifecycle.unload(window, UnloadReason.RELOAD), prepare: prepare.callCount, unload: unload.callCount }, { veto: true, prepare: 0, unload: 0 });
	});

	test('prepare rejection cancels actual unload and releases matching transaction', async () => {
		const { lifecycle, window, unload, prepare, release, owner } = fixture(); prepare.rejects(new Error('prepare failed'));
		strictEqual(await lifecycle.unload(window, UnloadReason.RELOAD), true);
		deepStrictEqual({ unload: unload.callCount, releases: release.args }, { unload: 0, releases: [[owner, 1]] });
	});

	test('preparation timeout cancels and late acknowledgement cannot unload', async () => {
		const { lifecycle, window, unload, prepare, release, owner } = fixture();
		const clock = sandbox.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout', 'setInterval', 'clearInterval'] });
		const acknowledgement = new DeferredPromise<boolean>(); prepare.returns(acknowledgement.p);
		const result = lifecycle.unload(window, UnloadReason.RELOAD);
		await clock.tickAsync(5000); strictEqual(await result, true);
		await acknowledgement.complete(true); await clock.tickAsync(0);
		strictEqual(unload.callCount, 0);
		strictEqual(release.args.every(args => args[0] === owner && args[1] === 1), true);
		strictEqual(release.called, true);
	});

	test('close stops main renewal and releases matching generation', async () => {
		const { lifecycle, window, renew, release, owner, close } = fixture();
		const clock = sandbox.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout', 'setInterval', 'clearInterval'] });
		strictEqual(await lifecycle.unload(window, UnloadReason.RELOAD), false);
		await clock.tickAsync(10000); strictEqual(renew.callCount, 1);
		close.fire(); await clock.tickAsync(30000);
		deepStrictEqual({ renew: renew.callCount, releases: release.args }, { renew: 1, releases: [[owner, 1]] });
	});

	test('window without owned connection does not launch or prepare pty host', async () => {
		const { lifecycle, window, starter, prepare, unload } = fixture();
		Reflect.set(starter, 'utilityProcess', undefined); Reflect.get(starter, 'ownerWindows').clear();
		const launch = sandbox.spy(); store.add(starter.onRequestConnection(launch));
		deepStrictEqual({ veto: await lifecycle.unload(window, UnloadReason.RELOAD), prepare: prepare.callCount, unload: unload.callCount, launches: launch.callCount }, { veto: false, prepare: 0, unload: 1, launches: 0 });
	});
});
