/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { deepStrictEqual, rejects } from 'assert';
import { SerializeAddon } from '@xterm/addon-serialize';
import pkg from '@xterm/headless';
import { createSandbox } from 'sinon';
import { Emitter, Event } from '../../../../base/common/event.js';
import { DisposableStore, toDisposable } from '../../../../base/common/lifecycle.js';
import { upcastPartial } from '../../../../base/test/common/mock.js';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../../base/test/common/utils.js';
import { NullLogService } from '../../../log/common/log.js';
import { IProductService } from '../../../product/common/productService.js';
import { IProcessReadyEvent, ITerminalProcessOptions } from '../../common/terminal.js';
import { TerminalProcess } from '../../node/terminalProcess.js';
import { PtyService, XtermSerializer } from '../../node/ptyService.js';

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
				upcastPartial<ITerminalProcessOptions>({ shellIntegration: { enabled: false, nonce: 'reload-grace-test' } }),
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

		test('late owned reload reconnect at 79 seconds preserves the running terminal', async () => {
			const { service, id, clock, shutdownAt } = await createRunningTerminal();
			clock.tick(79000);
			// Desired reload behavior: baseline does not yet distinguish a reload owner
			// from abandonment. This fails on the real 60-second scheduler callback.
			deepStrictEqual(shutdownAt, [], 'persistent terminal must survive until delayed renderer reattaches');
			await service.attachToProcess(id, 1234);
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
