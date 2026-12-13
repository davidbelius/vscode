/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { deepStrictEqual, rejects, strictEqual } from 'assert';
import { SerializeAddon } from '@xterm/addon-serialize';
import pkg from '@xterm/headless';
import { createSandbox } from 'sinon';
import { Emitter, Event } from '../../../../base/common/event.js';
import { DisposableStore, toDisposable } from '../../../../base/common/lifecycle.js';
import { isLinux } from '../../../../base/common/platform.js';
import { findExecutable } from '../../../../base/node/processes.js';
import { upcastPartial } from '../../../../base/test/common/mock.js';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../../base/test/common/utils.js';
import { NullLogService } from '../../../log/common/log.js';
import { IProductService } from '../../../product/common/productService.js';
import { IProcessReadyEvent, ITerminalProcessOptions } from '../../common/terminal.js';
import { TerminalProcess } from '../../node/terminalProcess.js';
import { LocalPtyOwnerRegistry, PtyService, XtermSerializer } from '../../node/ptyService.js';

suite('XtermSerializer', () => {
	const store = ensureNoDisposablesAreLeakedInTestSuite();
	const sandbox = createSandbox();

	teardown(() => sandbox.restore());

	function createSerializer(rawReviveBuffer?: string) {
		const loadAddon = sandbox.spy(pkg.Terminal.prototype, 'loadAddon');
		const serializer = new XtermSerializer(80, 30, 100, '6', undefined, 'test-nonce', rawReviveBuffer, new NullLogService());
		const terminal: pkg.Terminal = loadAddon.firstCall.thisValue;
		store.add(toDisposable(() => terminal.dispose()));
		return { serializer, terminal };
	}

	test('releases each replay addon without changing the serialized screen', async () => {
		const { serializer, terminal } = createSerializer();
		const dispose = sandbox.spy(SerializeAddon.prototype, 'dispose');
		await new Promise<void>(resolve => terminal.write('replay-ready', resolve));
		const results = [];
		for (let index = 0; index < 3; index++) {
			const replay = await serializer.generateReplayEvent();
			results.push({ disposed: dispose.callCount, screen: replay.events[0].data });
		}
		deepStrictEqual(results, [
			{ disposed: 1, screen: 'replay-ready' },
			{ disposed: 2, screen: 'replay-ready' },
			{ disposed: 3, screen: 'replay-ready' }
		]);
	});

	test('releases each addon when serialization throws on repeated attempts', async () => {
		const { serializer } = createSerializer();
		const dispose = sandbox.spy(SerializeAddon.prototype, 'dispose');
		const failure = new Error('Serialization failed');
		sandbox.stub(SerializeAddon.prototype, 'serialize').throws(failure);
		const disposalCounts = [];
		for (let index = 0; index < 3; index++) {
			await rejects(serializer.generateReplayEvent(), error => error === failure);
			disposalCounts.push(dispose.callCount);
		}
		deepStrictEqual(disposalCounts, [1, 2, 3]);
	});

	test('releases the addon when reusing a saved screen', async () => {
		const { serializer } = createSerializer('saved screen');
		const dispose = sandbox.spy(SerializeAddon.prototype, 'dispose');
		const serialize = sandbox.spy(SerializeAddon.prototype, 'serialize');
		const replay = await serializer.generateReplayEvent(true, true);
		deepStrictEqual({ disposed: dispose.callCount, serialized: serialize.callCount, screen: replay.events[0].data }, { disposed: 1, serialized: 0, screen: 'saved screen' });
	});
});

suite('PtyService', () => {
	const store = ensureNoDisposablesAreLeakedInTestSuite();

	test('preserves the original drive path when wslpath is unavailable', async function () {
		if (!isLinux || await findExecutable('wslpath')) {
			this.skip();
		}
		const service = store.add(new PtyService(new NullLogService(), upcastPartial<IProductService>({}), { graceTime: 60000, shortGraceTime: 6000, scrollback: 100 }, 0));
		const original = 'c:/two words.txt';
		strictEqual(await service.getWslPath(original, 'win-to-unix'), original);
	});

	suite('local owner binding', () => {
		const sandbox = createSandbox();
		teardown(() => sandbox.restore());
		function fixture() {
			const service = store.add(new PtyService(new NullLogService(), upcastPartial<IProductService>({}), { graceTime: 60000, shortGraceTime: 6000, scrollback: 100 }, 0));
			const registry = new LocalPtyOwnerRegistry();
			for (const id of [1, 2, 3]) { registry.update(id, 1); }
			const source = store.add(registry.bind({ windowId: 1, generation: 1, workspaceId: 'workspace' }));
			const target = store.add(registry.bind({ windowId: 2, generation: 1, workspaceId: 'workspace' }));
			const other = store.add(registry.bind({ windowId: 3, generation: 1, workspaceId: 'workspace' }));
			let attaches = 0;
			const process = {
				pid: 1234, workspaceId: 'workspace', workspaceName: 'Workspace',
				attach: () => { attaches++; }, shutdown: () => { },
				getCwd: async () => '/cwd', isOrphaned: async () => true,
				processLaunchOptions: { options: { shellIntegration: { nonce: 'owner-test' } } }, shellLaunchConfig: {}
			};
			const ptys: Map<number, typeof process> = Reflect.get(service, '_ptys');
			ptys.set(1, process);
			const ids: number[] = [];
			store.add(service.onDidRequestDetach(event => ids.push(event.requestId)));
			return { service, registry, source, target, other, process, ids, attaches: () => attaches };
		}

		test('distinct requests reserve a process before asynchronous details lookup', async () => {
			const { service, source, target, other, process, ids } = fixture();
			await service.attachToProcess(1, 1234, source);
			const request1 = service.requestDetachInstance('workspace', 7, target);
			const request2 = service.requestDetachInstance('workspace', 7, other);
			const finish: ((cwd: string) => void)[] = [];
			process.getCwd = () => new Promise<string>(resolve => { finish.push(resolve); });
			const first = service.acceptDetachInstanceReply(ids[0], 1, source);
			const second = service.acceptDetachInstanceReply(ids[1], 1, source);
			// Let both initial lookups run in the broken implementation, then release them.
			const outcomes = second.then(() => 'accepted', () => 'rejected');
			const reservedWhilePending = Reflect.get(service, 'localTransfers').size;
			for (const resolve of finish) { resolve('/cwd'); }
			await first;
			const secondOutcome = await outcomes;
			await request1;
			Reflect.get(service, '_detachInstanceRequestStore').acceptReply(ids[1], undefined);
			await request2;
			service.assertLocalProcessAccess(source, 1);
			deepStrictEqual({ reservedWhilePending, secondOutcome }, { reservedWhilePending: 1, secondOutcome: 'rejected' });
		});

		test('failed attachment releases its reservation and preserves source ownership', async () => {
			const { service, source, target, process, ids } = fixture();
			await service.attachToProcess(1, 1234, source);
			const request = service.requestDetachInstance('workspace', 7, target);
			await service.acceptDetachInstanceReply(ids[0], 1, source);
			await request;
			const transfer = Reflect.get(service, 'localTransfers').get(1);
			const clear = sandbox.spy(globalThis, 'clearTimeout');
			process.attach = () => { throw new Error('attach failed'); };
			await rejects(service.attachToProcess(1, 1234, target), /attach failed/);
			service.assertLocalProcessAccess(source, 1);
			deepStrictEqual({ reserved: Reflect.get(service, 'localTransfers').size, timerCleared: clear.calledWith(transfer.timer) }, { reserved: 0, timerCleared: true });
		});

		test('local attachment commits synchronously with its timer side effects', async () => {
			const { service, source, registry, attaches } = fixture();
			const attaching = service.attachToProcess(1, 1234, source);
			// The real PersistentTerminalProcess.attach has no asynchronous work. A later
			// epoch notification must not reject an attachment whose timers already changed.
			registry.update(1, 2);
			await attaching;
			deepStrictEqual(attaches(), 1);
			deepStrictEqual(Reflect.get(service, 'localOwners').get(1).owner, source.owner);
		});

		test('stale or expired target cannot change attachment timers or ownership', async () => {
			const { service, source, target, registry, ids, attaches } = fixture();
			await service.attachToProcess(1, 1234, source);
			const clock = sandbox.useFakeTimers();
			const request = service.requestDetachInstance('workspace', 7, target);
			await service.acceptDetachInstanceReply(ids[0], 1, source);
			await request;
			clock.tick(15000);
			await rejects(service.attachToProcess(1, 1234, target), /Another local window/);
			registry.update(2, 2);
			await rejects(service.attachToProcess(1, 1234, target), /Stale local pty/);
			service.assertLocalProcessAccess(source, 1);
			deepStrictEqual(attaches(), 1);
		});

		test('successful transfer commits once and ordinary unbound attach remains available', async () => {
			const { service, source, target, ids, attaches } = fixture();
			await service.attachToProcess(1, 1234, source);
			const request = service.requestDetachInstance('workspace', 7, target);
			await service.acceptDetachInstanceReply(ids[0], 1, source);
			await request;
			await service.attachToProcess(1, 1234, target);
			service.assertLocalProcessAccess(target, 1);
			await rejects(service.attachToProcess(1, 1234, source), /Another local window/);
			await service.attachToProcess(1, 1234);
			deepStrictEqual(attaches(), 3);
		});
	});

	test('attachToProcess only attaches when the expected pid matches', async () => {
		const service = store.add(new PtyService(new NullLogService(), upcastPartial<IProductService>({}), { graceTime: 60000, shortGraceTime: 6000, scrollback: 100 }, 0));
		let attachCount = 0;
		// Stand in for a running persistent process to avoid spawning a pty
		const ptys: Map<number, { pid: number; attach(): Promise<void>; shutdown(): void }> = Reflect.get(service, '_ptys');
		ptys.set(1, { pid: 1234, attach: async () => { attachCount++; }, shutdown: () => { } });

		async function attach(pid?: number): Promise<string> {
			try {
				await service.attachToProcess(1, pid);
				return 'attached';
			} catch {
				return 'rejected';
			}
		}
		const results = { otherPid: await attach(4321), samePid: await attach(1234), noPid: await attach() };

		deepStrictEqual({ ...results, attachCount }, { otherPid: 'rejected', samePid: 'attached', noPid: 'attached', attachCount: 2 });
	});

	suite('persistent reload reconnect grace', () => {
		const sandbox = createSandbox();
		let processStore: DisposableStore;
		let subscriptionStore: DisposableStore;
		setup(() => {
			processStore = store.add(new DisposableStore());
			subscriptionStore = store.add(new DisposableStore());
		});
		teardown(() => {
			try {
				processStore.clear();
			} finally {
				try {
					subscriptionStore.clear();
				} finally {
					sandbox.restore();
				}
			}
		});

		async function createRunningTerminal() {
			const clock = sandbox.useFakeTimers({ now: 0, toFake: ['Date', 'setInterval', 'clearInterval'] });
			const shutdownAt: number[] = [];
			const loadAddon = sandbox.spy(pkg.Terminal.prototype, 'loadAddon');
			sandbox.stub(TerminalProcess.prototype, 'start').callsFake(async function (this: TerminalProcess) {
				processStore.add(this);
				const ready: Emitter<IProcessReadyEvent> = Reflect.get(this, '_onProcessReady');
				ready.fire({ pid: 1234, cwd: '/stub-cwd', windowsPty: undefined });
				return undefined;
			});
			sandbox.stub(TerminalProcess.prototype, 'input');
			sandbox.stub(TerminalProcess.prototype, 'shutdown').callsFake(function (this: TerminalProcess) {
				shutdownAt.push(clock.now);
				const exit: Emitter<number> = Reflect.get(this, '_onProcessExit');
				exit.fire(0);
			});
			const service = processStore.add(new PtyService(new NullLogService(), upcastPartial<IProductService>({}), { graceTime: 60000, shortGraceTime: 6000, scrollback: 100 }, 0));
			// Own the real forwarding handles omitted by baseline createProcess.
			// Keep real callbacks and handle identity, and restore before timer work.
			const descriptor = Object.getOwnPropertyDescriptor(Emitter.prototype, 'event');
			if (!descriptor?.get || !descriptor.configurable) {
				throw new Error('Emitter.event getter is unavailable or not configurable');
			}
			const realGetEvent: (this: Emitter<never>) => Event<never> = descriptor.get;
			const eventGetter = sandbox.stub(Emitter.prototype, 'event').get(function (this: Emitter<never>) {
				const realEvent = realGetEvent.call(this);
				return (...args: Parameters<Event<never>>) => {
					const handle = realEvent(...args);
					subscriptionStore.add(handle);
					return handle;
				};
			});
			let id: number;
			try {
			id = await service.createProcess(
				{ executable: '/stub-shell', name: 'reload-custom-name' }, '/stub-cwd', 80, 30, '6', {}, {},
				upcastPartial<ITerminalProcessOptions>({ shellIntegration: { enabled: false, suggestEnabled: false, nonce: 'reload-grace-test' } }),
				true, 'reload-workspace', 'Reload workspace'
			);
			} finally {
				eventGetter.restore();
			}
			const terminal: pkg.Terminal = loadAddon.firstCall.thisValue;
			processStore.add(toDisposable(() => terminal.dispose()));
			await service.start(id);
			await service.input(id, 'interactive-work');
			await service.detachFromProcess(id, false);
			return { service, id, clock, shutdownAt };
		}

		test('owned reload preserves process identity and custom title across 79 seconds', async () => {
			const { service, id, clock, shutdownAt } = await createRunningTerminal();
			const registry = new LocalPtyOwnerRegistry(); registry.update(1, 1);
			const owner = store.add(registry.bind({ windowId: 1, generation: 1, workspaceId: 'reload-workspace' }));
			await service.attachToProcess(id, 1234, owner);
			const original = Reflect.get(service, '_ptys').get(id);
			const control = service.createLocalReloadControl(registry);
			await control.prepare(owner.owner, 1);
			await service.detachFromProcess(id, false);
			for (let count = 0; count < 7; count++) { clock.tick(10000); await control.renew(owner.owner, 1); }
			clock.tick(9000);
			const live = Reflect.get(service, '_ptys').get(id);
			deepStrictEqual({ shutdownAt, sameProcess: live === original, pid: live?.pid, title: live?.title }, { shutdownAt: [], sameProcess: true, pid: 1234, title: 'reload-custom-name' });
			registry.update(1, 2); control.epoch(1, 2);
			const successor = store.add(registry.bind({ windowId: 1, generation: 2, workspaceId: 'reload-workspace' }));
			await service.attachToProcess(id, 1234, successor);
			clock.tick(120000);
			deepStrictEqual(shutdownAt, []);
		});

		test('finite reload expiry returns detached unclaimed process to ordinary 60 second cleanup', async () => {
			const { service, id, clock, shutdownAt } = await createRunningTerminal();
			const registry = new LocalPtyOwnerRegistry(); registry.update(1, 1);
			const owner = store.add(registry.bind({ windowId: 1, generation: 1, workspaceId: 'reload-workspace' }));
			await service.attachToProcess(id, 1234, owner);
			const control = service.createLocalReloadControl(registry);
			await control.prepare(owner.owner, 1); await service.detachFromProcess(id, false);
			clock.tick(89999); deepStrictEqual(shutdownAt, []);
			clock.tick(1); deepStrictEqual(shutdownAt, [90000]);
			deepStrictEqual(await control.renew(owner.owner, 1), false);
		});

		test('canceling an attached preparation never creates an abandonment timer', async () => {
			const { service, id, clock, shutdownAt } = await createRunningTerminal();
			const registry = new LocalPtyOwnerRegistry(); registry.update(1, 1);
			const owner = store.add(registry.bind({ windowId: 1, generation: 1, workspaceId: 'reload-workspace' }));
			await service.attachToProcess(id, 1234, owner);
			const control = service.createLocalReloadControl(registry);
			await control.prepare(owner.owner, 1); await control.release(owner.owner, 1); await control.release(owner.owner, 1);
			clock.tick(120000); deepStrictEqual(shutdownAt, []);
		});

		test('only main authorized exact successor can consume protection and completion cleans unclaimed process', async () => {
			const { service, id, clock, shutdownAt } = await createRunningTerminal();
			const registry = new LocalPtyOwnerRegistry(); registry.update(1, 1);
			const owner = store.add(registry.bind({ windowId: 1, generation: 1, workspaceId: 'reload-workspace' }));
			await service.attachToProcess(id, 1234, owner);
			const control = service.createLocalReloadControl(registry);
			await control.prepare(owner.owner, 1); await service.detachFromProcess(id, false);
			registry.update(1, 2);
			const successor = store.add(registry.bind({ windowId: 1, generation: 2, workspaceId: 'reload-workspace' }));
			await rejects(service.attachToProcess(id, 1234, successor), /successor mismatch/);
			control.epoch(1, 2);
			control.complete(successor); control.complete(successor);
			clock.tick(59999); deepStrictEqual(shutdownAt, []);
			clock.tick(1); deepStrictEqual(shutdownAt, [60000]);
		});

		test('stale release renewal and completion cannot affect a newer reload transaction', async () => {
			const { service, id, clock, shutdownAt } = await createRunningTerminal();
			const registry = new LocalPtyOwnerRegistry(); registry.update(1, 1);
			const owner = store.add(registry.bind({ windowId: 1, generation: 1, workspaceId: 'reload-workspace' }));
			await service.attachToProcess(id, 1234, owner);
			const control = service.createLocalReloadControl(registry);
			await control.prepare(owner.owner, 1); await service.detachFromProcess(id, false);
			await control.prepare(owner.owner, 2); await control.release(owner.owner, 1);
			deepStrictEqual(await control.renew(owner.owner, 1), false);
			clock.tick(20000); await control.renew(owner.owner, 2); clock.tick(20000);
			deepStrictEqual(shutdownAt, []);
			registry.update(1, 2); control.epoch(1, 2);
			await rejects(Promise.resolve().then(() => control.complete(owner)), /Stale/);
			const successor = store.add(registry.bind({ windowId: 1, generation: 2, workspaceId: 'reload-workspace' }));
			await service.attachToProcess(id, 1234, successor);
			clock.tick(120000); deepStrictEqual(shutdownAt, []);
		});

		test('explicit shutdown remains immediate during prepared reload', async () => {
			const { service, id, clock, shutdownAt } = await createRunningTerminal();
			const registry = new LocalPtyOwnerRegistry(); registry.update(1, 1);
			const owner = store.add(registry.bind({ windowId: 1, generation: 1, workspaceId: 'reload-workspace' }));
			await service.attachToProcess(id, 1234, owner);
			const control = service.createLocalReloadControl(registry);
			await control.prepare(owner.owner, 1); await service.detachFromProcess(id, false);
			await service.shutdown(id, true); clock.tick(120000);
			deepStrictEqual(shutdownAt, [0]);
		});

		test('actual local attach cancels grace atomically before next epoch notification', async () => {
			const { service, id, clock, shutdownAt } = await createRunningTerminal();
			const registry = new LocalPtyOwnerRegistry();
			registry.update(1, 1);
			const source = store.add(registry.bind({ windowId: 1, generation: 1, workspaceId: 'reload-workspace' }));
			const attaching = service.attachToProcess(id, 1234, source);
			registry.update(1, 2);
			await attaching;
			clock.tick(79000);
			deepStrictEqual(shutdownAt, []);
			deepStrictEqual(Reflect.get(service, 'localOwners').get(id).owner, source.owner);
		});

		test('actual exit snapshots only the current transfer target after live ownership removal', async () => {
			const { service, id } = await createRunningTerminal();
			const registry = new LocalPtyOwnerRegistry();
			registry.update(1, 1); registry.update(2, 1);
			const source = store.add(registry.bind({ windowId: 1, generation: 1, workspaceId: 'reload-workspace' }));
			const target = store.add(registry.bind({ windowId: 2, generation: 1, workspaceId: 'reload-workspace' }));
			await service.attachToProcess(id, 1234, source);
			let requestId = 0;
			subscriptionStore.add(service.onDidRequestDetach(event => requestId = event.requestId));
			const request = service.requestDetachInstance('reload-workspace', 1, target);
			await service.acceptDetachInstanceReply(requestId, id, source);
			await request;
			await service.attachToProcess(id, 1234, target);
			const received: string[] = [];
			subscriptionStore.add(service.getLocalProcessExitEvent(source)(() => received.push('source')));
			subscriptionStore.add(service.getLocalProcessExitEvent(target)(event => {
				received.push(`target:${event.id}:${event.event}`);
				deepStrictEqual(Reflect.get(service, 'localOwners').has(id), false);
			}));
			await service.shutdown(id, true);
			deepStrictEqual(received, [`target:${id}:0`]);
		});

		test('process exit clears its transfer and timer', async () => {
			const { service, id } = await createRunningTerminal();
			const registry = new LocalPtyOwnerRegistry();
			registry.update(1, 1); registry.update(2, 1);
			const source = store.add(registry.bind({ windowId: 1, generation: 1, workspaceId: 'reload-workspace' }));
			const target = store.add(registry.bind({ windowId: 2, generation: 1, workspaceId: 'reload-workspace' }));
			await service.attachToProcess(id, 1234, source);
			let requestId = 0;
			subscriptionStore.add(service.onDidRequestDetach(event => { requestId = event.requestId; }));
			const request = service.requestDetachInstance('reload-workspace', 1, target);
			await service.acceptDetachInstanceReply(requestId, id, source);
			await request;
			const transfer = Reflect.get(service, 'localTransfers').get(id);
			const clear = sandbox.spy(globalThis, 'clearTimeout');
			await service.shutdown(id, true);
			deepStrictEqual({ reserved: Reflect.get(service, 'localTransfers').size, owners: Reflect.get(service, 'localOwners').size, timerCleared: clear.calledWith(transfer.timer) }, { reserved: 0, owners: 0, timerCleared: true });
		});

		test('late owned reload reconnect at 79 seconds preserves the running terminal', async () => {
			const { service, id, clock, shutdownAt } = await createRunningTerminal();
			const registry = new LocalPtyOwnerRegistry();
			registry.update(1, 1);
			const owner = store.add(registry.bind({ windowId: 1, generation: 1, workspaceId: 'reload-workspace' }));
			await service.attachToProcess(id, 1234, owner);

			const control = service.createLocalReloadControl(registry);
			await control.prepare(owner.owner, 1);
			await service.detachFromProcess(id, false);
			for (let elapsed = 10000; elapsed <= 70000; elapsed += 10000) {
				clock.tick(10000);
				strictEqual(await control.renew(owner.owner, 1), true);
			}
			clock.tick(9000);
			deepStrictEqual(shutdownAt, [], 'persistent terminal must survive until delayed renderer reattaches');

			registry.update(1, 2);
			control.epoch(1, 2);
			const successor = store.add(registry.bind({ windowId: 1, generation: 2, workspaceId: 'reload-workspace' }));
			await service.attachToProcess(id, 1234, successor);
			deepStrictEqual(shutdownAt, []);
		});

		test('reattach before grace cancels later shutdown', async () => {
			const { service, id, clock, shutdownAt } = await createRunningTerminal();
			clock.tick(59000);
			await service.attachToProcess(id, 1234);
			clock.tick(79000);
			deepStrictEqual(shutdownAt, []);
		});

		test('baseline abandonment policy expires at 60 seconds', async () => {
			const { service, id, clock, shutdownAt } = await createRunningTerminal();
			clock.tick(59000);
			deepStrictEqual(shutdownAt, []);
			clock.tick(1000);
			deepStrictEqual(shutdownAt, [60000]);
			await rejects(service.attachToProcess(id, 1234));
		});

		test('explicit shutdown cleans up without waiting for grace', async () => {
			const { service, id, clock, shutdownAt } = await createRunningTerminal();
			await service.shutdown(id, true);
			clock.tick(79000);
			deepStrictEqual(shutdownAt, [0]);
			await rejects(service.attachToProcess(id, 1234));
		});
	});
});
