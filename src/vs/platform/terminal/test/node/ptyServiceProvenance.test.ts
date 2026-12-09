/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { deepStrictEqual, strictEqual } from 'assert';
import pkg from '@xterm/headless';
import { createSandbox } from 'sinon';
import { Emitter, Event } from '../../../../base/common/event.js';
import { DisposableStore } from '../../../../base/common/lifecycle.js';
import { upcastPartial } from '../../../../base/test/common/mock.js';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../../base/test/common/utils.js';
import { NullLogService } from '../../../log/common/log.js';
import { IProductService } from '../../../product/common/productService.js';
import { IRemoteTerminalRestoreRequest, ISerializedTerminalState, ITerminalProcessOptions, TitleEventSource } from '../../common/terminal.js';
import { PtyService } from '../../node/ptyService.js';

interface ITestPty {
	readonly pid: number;
	readonly isDisposed: boolean;
	attach(): void;
	dispose(): void;
}

suite('PtyService atomic saved provenance', () => {
	const store = ensureNoDisposablesAreLeakedInTestSuite();
	const sandbox = createSandbox();
	let owned: DisposableStore;
	let subscriptions: DisposableStore;
	let service: PtyService;
	let ptys: Map<number, ITestPty>;
	const request: IRemoteTerminalRestoreRequest = { version: 1, workspaceId: 'workspace', id: 21, pid: 72265, nonce: 'saved-history' };
	const options = { shellIntegration: { enabled: false, suggestEnabled: false, nonce: request.nonce } };

	setup(() => {
		owned = store.add(new DisposableStore());
		subscriptions = store.add(new DisposableStore());
		service = owned.add(new PtyService(new NullLogService(), upcastPartial<IProductService>({}), { graceTime: 60000, shortGraceTime: 6000, scrollback: 100 }, 0));
		ptys = Reflect.get(service, '_ptys');
		const loadAddon = pkg.Terminal.prototype.loadAddon;
		sandbox.stub(pkg.Terminal.prototype, 'loadAddon').callsFake(function (this: pkg.Terminal, ...args) {
			owned.add(this);
			return loadAddon.apply(this, args);
		});
		// Keep actual callbacks/handles while owning subscriptions omitted by baseline createProcess.
		const descriptor = Object.getOwnPropertyDescriptor(Emitter.prototype, 'event')!;
		const realGetEvent: (this: Emitter<never>) => Event<never> = descriptor.get!;
		sandbox.stub(Emitter.prototype, 'event').get(function (this: Emitter<never>) {
			const event = realGetEvent.call(this);
			return (...args: Parameters<Event<never>>) => subscriptions.add(event(...args));
		});
	});

	teardown(() => {
		try { owned.clear(); } finally { subscriptions.clear(); sandbox.restore(); }
	});

	async function current(pid = request.pid, nonce = request.nonce, workspaceId = request.workspaceId) {
		Reflect.set(service, '_lastPtyId', 20);
		const id = await service.createProcess({}, '/test', 80, 24, '6', {}, {}, upcastPartial<ITerminalProcessOptions>({ shellIntegration: { ...options.shellIntegration, nonce } }), true, workspaceId, 'Test');
		const process = ptys.get(id)!;
		owned.add(process);
		owned.add(Reflect.get(process, '_terminalProcess'));
		Reflect.set(process, '_pid', pid);
		return { id, process, attach: sandbox.spy(process, 'attach') };
	}

	async function revived(historyPid = request.pid, nonce = request.nonce, workspaceId = request.workspaceId) {
		Reflect.set(service, '_lastPtyId', 41);
		const state = upcastPartial<ISerializedTerminalState>({
			id: request.id, shellLaunchConfig: {},
			processDetails: upcastPartial<ISerializedTerminalState['processDetails']>({ pid: historyPid, shellIntegrationNonce: nonce, cwd: '/test', workspaceId, workspaceName: 'Test', title: 'saved', titleSource: TitleEventSource.Api }),
			processLaunchConfig: { env: {}, executableEnv: {}, options: upcastPartial<ITerminalProcessOptions>({ shellIntegration: { ...options.shellIntegration, nonce } }) },
			unicodeVersion: '6', replayEvent: upcastPartial<ISerializedTerminalState['replayEvent']>({ events: [{ cols: 80, rows: 24, data: '' }] })
		});
		await service.reviveTerminalProcesses(workspaceId, [state], 'en');
		const process = ptys.get(42)!;
		owned.add(process);
		owned.add(Reflect.get(process, '_terminalProcess'));
		return { process, attach: sandbox.spy(process, 'attach') };
	}

	test('true saved history beats an unrelated current PID collision and permits revived PID -1', async () => {
		const oldIdCollision = await current(request.pid, 'different-history');
		const target = await revived();
		strictEqual(target.process.pid, -1);
		const result = service.attachToRevivedProcess(request);
		// The mutation happened before a microtask could dispose/reuse the selected ID.
		strictEqual(target.attach.callCount, 1);
		strictEqual(oldIdCollision.attach.callCount, 0);
		deepStrictEqual(await result, { type: 'attached', protocolVersion: 1, id: 42, selection: 'revived' });
	});

	test('verified current identity wins over stale saved history', async () => {
		const live = await current();
		const stale = await revived(88888, 'stale-history');
		deepStrictEqual(await service.attachToRevivedProcess(request), { type: 'attached', protocolVersion: 1, id: 21, selection: 'current' });
		deepStrictEqual([live.attach.callCount, stale.attach.callCount], [1, 0]);
	});

	for (const bothMatch of [true, false]) {
		test(`${bothMatch ? 'BOTH' : 'NEITHER'} matches refuses without attachment`, async () => {
			const live = await current(bothMatch ? request.pid : 99999);
			const target = await revived(bothMatch ? request.pid : 88888);
			deepStrictEqual(await service.attachToRevivedProcess(request), { type: 'refused', protocolVersion: 1, reason: bothMatch ? 'ambiguousIdentity' : 'identityNotFound' });
			deepStrictEqual([live.attach.callCount, target.attach.callCount], [0, 0]);
		});
	}

	test('same saved ID/PID/nonce in a different workspace is not a match', async () => {
		const live = await current(request.pid, request.nonce, 'foreign');
		const target = await revived(request.pid, request.nonce, 'foreign');
		deepStrictEqual(await service.attachToRevivedProcess(request), { type: 'refused', protocolVersion: 1, reason: 'identityNotFound' });
		deepStrictEqual([live.attach.callCount, target.attach.callCount], [0, 0]);
	});

	for (const stale of ['disposed', 'replaced']) {
		test(`matched saved history with ${stale} retained target refuses even when current also matches`, async () => {
			const live = await current();
			const target = await revived();
			if (stale === 'disposed') { target.process.dispose(); }
			else { ptys.set(42, live.process); }
			deepStrictEqual(await service.attachToRevivedProcess(request), { type: 'refused', protocolVersion: 1, reason: 'ownerChanged' });
			deepStrictEqual([live.attach.callCount, target.attach.callCount], [0, 0]);
		});
	}

	test('replacing the mapped PTY object at its numeric ID refuses instead of attaching the replacement', async () => {
		const oldTarget = await revived();
		const replacement = await current(1, 'unrelated');
		ptys.set(42, replacement.process);
		deepStrictEqual(await service.attachToRevivedProcess(request), { type: 'refused', protocolVersion: 1, reason: 'ownerChanged' });
		deepStrictEqual([oldTarget.attach.callCount, replacement.attach.callCount], [0, 0]);
	});

	test('disposing a retained target before selection refuses without mutation', async () => {
		const target = await revived();
		target.process.dispose();
		deepStrictEqual(await service.attachToRevivedProcess(request), { type: 'refused', protocolVersion: 1, reason: 'ownerChanged' });
		strictEqual(target.attach.callCount, 0);
	});

	test('owner replacement during attach is refused and never attaches the replacement', async () => {
		const target = await revived();
		const replacement = await current(1, 'unrelated');
		target.attach.restore();
		const attach = sandbox.stub(target.process, 'attach').callsFake(() => ptys.set(42, replacement.process));
		deepStrictEqual(await service.attachToRevivedProcess(request), { type: 'refused', protocolVersion: 1, reason: 'ownerChanged' });
		deepStrictEqual([attach.callCount, replacement.attach.callCount], [1, 0]);
	});

	test('failed attach refuses without trying another process', async () => {
		const target = await revived();
		target.attach.restore();
		const attach = sandbox.stub(target.process, 'attach').throws(new Error('attach failed'));
		deepStrictEqual(await service.attachToRevivedProcess(request), { type: 'refused', protocolVersion: 1, reason: 'attachFailed' });
		strictEqual(attach.callCount, 1);
	});

	for (const malformed of [{ ...request, pid: 0 }, { ...request, nonce: '' }, { ...request, version: 2 }, { ...request, id: NaN }]) {
		test(`claimed modern malformed identity refuses: ${JSON.stringify(malformed)}`, async () => {
			const target = await revived();
			deepStrictEqual(await service.attachToRevivedProcess(malformed as IRemoteTerminalRestoreRequest), { type: 'refused', protocolVersion: 1, reason: 'invalidIdentity' });
			strictEqual(target.attach.callCount, 0);
		});
	}
});
