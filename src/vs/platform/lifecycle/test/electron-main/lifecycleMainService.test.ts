/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { deepStrictEqual, strictEqual } from 'assert';
import { createSandbox } from 'sinon';
import { DeferredPromise } from '../../../../base/common/async.js';
import { upcastPartial } from '../../../../base/test/common/mock.js';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../../base/test/common/utils.js';
import { IEnvironmentMainService } from '../../../environment/electron-main/environmentMainService.js';
import { NullLogService } from '../../../log/common/log.js';
import { IStateService } from '../../../state/node/state.js';
import { ICodeWindow, UnloadReason } from '../../../window/electron-main/window.js';
import { FailedUnloadWindowEvent, LifecycleMainService } from '../../electron-main/lifecycleMainService.js';

suite('LifecycleMainService awaited unload preparation', () => {
	const store = ensureNoDisposablesAreLeakedInTestSuite();
	const sandbox = createSandbox();
	teardown(() => sandbox.restore());

	function createFixture(ready = true) {
		const service = store.add(new LifecycleMainService(new NullLogService(),
			upcastPartial<IStateService>({ getItem: () => undefined }), upcastPartial<IEnvironmentMainService>({ args: { _: [] } })));
		const renderer = service as unknown as {
			onBeforeUnloadWindowInRenderer(window: ICodeWindow, reason: UnloadReason): Promise<boolean>;
			onWillUnloadWindowInRenderer(window: ICodeWindow, reason: UnloadReason): Promise<void>;
		};
		const before = sandbox.stub(renderer, 'onBeforeUnloadWindowInRenderer').resolves(false);
		const will = sandbox.stub(renderer, 'onWillUnloadWindowInRenderer').resolves();
		const window = upcastPartial<ICodeWindow>({ id: 77, isReady: ready });
		const pending: Map<number, Promise<boolean>> = Reflect.get(service, 'mapWindowIdToPendingUnload');
		return { service, before, will, window, pending };
	}

	test('joined preparation resolves before renderer will-unload', async () => {
		const { service, before, will, window, pending } = createFixture();
		const preparation = new DeferredPromise<void>();
		const order: string[] = [];
		before.callsFake(async () => { order.push('veto-resolved'); return false; });
		will.callsFake(async () => { order.push('renderer-unload'); });
		store.add(service.onWillUnloadWindow(event => { order.push('main-prepare'); event.join(preparation.p); }));
		const result = service.unload(window, UnloadReason.RELOAD);
		await Promise.resolve();
		deepStrictEqual({ order, rendererCalls: will.callCount, pending: pending.size }, { order: ['veto-resolved', 'main-prepare'], rendererCalls: 0, pending: 1 });
		await preparation.complete();
		strictEqual(await result, false);
		deepStrictEqual({ order, pending: pending.size }, { order: ['veto-resolved', 'main-prepare', 'renderer-unload'], pending: 0 });
	});

	test('renderer veto creates no preparation or usable unload identity', async () => {
		const { service, before, will, window, pending } = createFixture();
		const ids: number[] = [];
		store.add(service.onWillUnloadWindow(event => ids.push(event.unloadId)));
		before.resolves(true);
		deepStrictEqual({ veto: await service.unload(window, UnloadReason.RELOAD), ids, calls: will.callCount, pending: pending.size }, { veto: true, ids: [], calls: 0, pending: 0 });
		before.resolves(false);
		strictEqual(await service.unload(window, UnloadReason.RELOAD), false);
		deepStrictEqual(ids, [1]);
	});

	test('rejected preparation cancels quit and cleans pending before next transaction', async () => {
		const { service, will, window, pending } = createFixture();
		Reflect.set(service, '_quitRequested', true);
		const quitVeto = sandbox.spy();
		Reflect.set(service, 'pendingQuitPromiseResolve', quitVeto);
		const failures: FailedUnloadWindowEvent[] = [];
		store.add(service.onDidFailUnloadWindow(event => failures.push(event)));
		const joined = store.add(service.onWillUnloadWindow(event => event.join(Promise.reject(new Error('prepare rejected')))));
		strictEqual(await service.unload(window, UnloadReason.RELOAD), true);
		deepStrictEqual({ calls: will.callCount, pending: pending.size, quit: service.quitRequested, veto: quitVeto.args, failedId: failures[0].unloadId, reason: failures[0].reason }, { calls: 0, pending: 0, quit: false, veto: [[true]], failedId: 1, reason: UnloadReason.QUIT });
		joined.dispose();
		const ids: number[] = [];
		store.add(service.onWillUnloadWindow(event => ids.push(event.unloadId)));
		strictEqual(await service.unload(window, UnloadReason.RELOAD), false);
		deepStrictEqual(ids, [2]);
	});

	test('preparation deadline aborts and late completion cannot dispatch unload', async () => {
		const clock = sandbox.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout'] });
		const { service, will, window, pending } = createFixture();
		const preparation = new DeferredPromise<void>();
		const ids: number[] = [];
		store.add(service.onWillUnloadWindow(event => { ids.push(event.unloadId); event.join(preparation.p); }));
		const result = service.unload(window, UnloadReason.RELOAD);
		await clock.tickAsync(4999);
		deepStrictEqual({ calls: will.callCount, pending: pending.size }, { calls: 0, pending: 1 });
		await clock.tickAsync(1);
		strictEqual(await result, true);
		await preparation.complete();
		await Promise.resolve();
		deepStrictEqual({ calls: will.callCount, pending: pending.size }, { calls: 0, pending: 0 });
		strictEqual(await service.unload(window, UnloadReason.RELOAD), false);
		deepStrictEqual(ids, [1, 2]);
	});

	test('duplicate unload shares transaction and later reload has new identity', async () => {
		const { service, will, window } = createFixture();
		const preparation = new DeferredPromise<void>();
		const ids: number[] = [];
		store.add(service.onWillUnloadWindow(event => { ids.push(event.unloadId); event.join(preparation.p); }));
		const first = service.unload(window, UnloadReason.RELOAD);
		const duplicate = service.unload(window, UnloadReason.RELOAD);
		strictEqual(first, duplicate);
		await preparation.complete();
		deepStrictEqual(await Promise.all([first, duplicate]), [false, false]);
		strictEqual(will.callCount, 1);
		strictEqual(await service.unload(window, UnloadReason.RELOAD), false);
		deepStrictEqual(ids, [1, 2]);
	});

	test('effective quit reason reaches preparation and renderer', async () => {
		const { service, before, will, window } = createFixture();
		Reflect.set(service, '_quitRequested', true);
		const reasons: UnloadReason[] = [];
		store.add(service.onWillUnloadWindow(event => reasons.push(event.reason)));
		strictEqual(await service.unload(window, UnloadReason.RELOAD), false);
		deepStrictEqual({ before: before.firstCall.args[1], reasons, will: will.firstCall.args[1] }, { before: UnloadReason.QUIT, reasons: [UnloadReason.QUIT], will: UnloadReason.QUIT });
	});

	test('non-ready window preserves unprotected fast path', async () => {
		const { service, before, will, window } = createFixture(false);
		const prepare = sandbox.spy();
		store.add(service.onWillUnloadWindow(prepare));
		deepStrictEqual({ veto: await service.unload(window, UnloadReason.RELOAD), before: before.callCount, prepare: prepare.callCount, will: will.callCount }, { veto: false, before: 0, prepare: 0, will: 0 });
	});

	test('no subscriber preserves successful renderer unload', async () => {
		const { service, before, will, window, pending } = createFixture();
		deepStrictEqual({ veto: await service.unload(window, UnloadReason.RELOAD), before: before.callCount, will: will.callCount, pending: pending.size }, { veto: false, before: 1, will: 1, pending: 0 });
	});

	test('synchronous preparation failure aborts dispatch and cleans quit transaction', async () => {
		const { service, will, window, pending } = createFixture();
		Reflect.set(service, '_quitRequested', true);
		const failures: FailedUnloadWindowEvent[] = [];
		store.add(service.onDidFailUnloadWindow(event => failures.push(event)));
		store.add(service.onWillUnloadWindow(() => { throw new Error('synchronous prepare failed'); }));
		store.add(service.onWillUnloadWindow(event => event.join(Promise.reject(new Error('joined rejection after synchronous failure')))));
		strictEqual(await service.unload(window, UnloadReason.RELOAD), true);
		deepStrictEqual({ calls: will.callCount, pending: pending.size, quit: service.quitRequested, failures: failures.length, id: failures[0].unloadId, reason: failures[0].reason }, { calls: 0, pending: 0, quit: false, failures: 1, id: 1, reason: UnloadReason.QUIT });
	});
});
