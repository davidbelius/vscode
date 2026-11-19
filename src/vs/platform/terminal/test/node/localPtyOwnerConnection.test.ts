/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import assert from 'assert';
import { EventEmitter } from 'events';
import { DeferredPromise, timeout } from '../../../../base/common/async.js';
import { VSBuffer } from '../../../../base/common/buffer.js';
import { Event } from '../../../../base/common/event.js';
import { IPCClient, IMessagePassingProtocol } from '../../../../base/parts/ipc/common/ipc.js';
import { MessageEvent, MessagePortMain } from '../../../../base/parts/sandbox/node/electronTypes.js';
import { upcastPartial } from '../../../../base/test/common/mock.js';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../../base/test/common/utils.js';
import { NullLogService } from '../../../log/common/log.js';
import { IProductService } from '../../../product/common/productService.js';
import { TerminalIpcChannels } from '../../common/terminal.js';
import { LocalPtyOwnerConnection, LocalPtyOwnerConnections } from '../../node/localPtyOwnerConnection.js';
import { LocalPtyOwnerBinding, LocalPtyOwnerRegistry, PtyService } from '../../node/ptyService.js';

class TestPort extends EventEmitter implements MessagePortMain {
	other!: TestPort;
	closed = false;
	start(): void { }
	postMessage(data: Uint8Array): void {
		queueMicrotask(() => { if (!this.closed && !this.other.closed) { this.other.emit('message', { data }); } });
	}
	close(): void {
		if (!this.closed) {
			this.closed = true;
			this.emit('close');
			if (!this.other.closed) { this.other.close(); }
		}
	}
}

suite('LocalPtyOwnerConnection', () => {
	const store = ensureNoDisposablesAreLeakedInTestSuite();
	function setup(service: PtyService, connect = true, handshakeTimeout = 10000, windowId = 1, registry = new LocalPtyOwnerRegistry()) {
		registry.update(windowId, 1);
		const binding = registry.bind({ windowId, generation: 1, workspaceId: 'actual' });
		const port = new TestPort();
		const other = new TestPort();
		port.other = other; other.other = port;
		const connection = store.add(new LocalPtyOwnerConnection(port, binding, service, handshakeTimeout));
		let client: IPCClient<string> | undefined;
		if (connect) {
			const protocol: IMessagePassingProtocol = {
				onMessage: Event.fromNodeEventEmitter<VSBuffer>(other, 'message', (event: MessageEvent) => VSBuffer.wrap(event.data as Uint8Array)),
				send: message => other.postMessage(message.buffer)
			};
			client = store.add(new IPCClient(protocol, 'window:999-forged'));
		}
		return { registry, binding, port, other, connection, channel: client?.getChannel(TerminalIpcChannels.PtyHostWindow) };
	}

	test('handshaken create injects immutable binding at exact arity despite forged renderer arguments', async () => {
		let received: LocalPtyOwnerBinding | undefined;
		let count = 0;
		const service = upcastPartial<PtyService>({ createProcess: async (...args: Parameters<PtyService['createProcess']>) => {
			count++; received = args[13]; return 7;
		} });
		const { channel, binding } = setup(service);
		const args = Array(13).fill(undefined); args[9] = 'forged-workspace'; args.push({ owner: 'forged-binding' }, 'extra');
		assert.strictEqual(await channel!.call('createProcess', args), 7);
		assert.deepStrictEqual({ count, bound: received === binding }, { count: 1, bound: true });
	});

	test('handshaken stale epoch rejects create and attach before any service mutation', async () => {
		let mutations = 0;
		const service = upcastPartial<PtyService>({ createProcess: async () => ++mutations, attachToProcess: async () => { mutations++; } });
		const { channel, registry } = setup(service);
		await channel!.call('createProcess', []);
		registry.update(1, 2);
		await assert.rejects(channel!.call('createProcess', []), /Stale/);
		await assert.rejects(channel!.call('attachToProcess', [8]), /Stale/);
		assert.strictEqual(mutations, 1);
	});

	test('handshaken per-process command cannot mutate another owner', async () => {
		let inputs = 0;
		const service = upcastPartial<PtyService>({
			assertLocalProcessAccess: (_binding, id) => { if (id !== 7) { throw new Error('Local pty owner mismatch'); } },
			input: async () => { inputs++; }
		});
		const { channel } = setup(service);
		await channel!.call('input', [7, 'allowed']);
		await assert.rejects(channel!.call('input', [8, 'forbidden']), /owner mismatch/);
		assert.strictEqual(inputs, 1);
	});

	test('actual service rejects cross-window attach and accepts unclaimed same-workspace process with fixed binding', async () => {
		const service = store.add(new PtyService(new NullLogService(), upcastPartial<IProductService>({}), { graceTime: 60000, shortGraceTime: 6000, scrollback: 100 }, 0));
		let attaches = 0;
		const process = { pid: 1234, workspaceId: 'actual', attach: () => { attaches++; }, shutdown: () => { } };
		Reflect.get(service, '_ptys').set(7, process);
		Reflect.get(service, '_ptys').set(8, { ...process });
		const { channel, registry, binding } = setup(service);
		registry.update(2, 1);
		const other = store.add(registry.bind({ windowId: 2, generation: 1, workspaceId: 'actual' }));
		await service.attachToProcess(8, 1234, other);
		await channel!.call('attachToProcess', [7, 1234, { forged: true }]);
		await assert.rejects(channel!.call('attachToProcess', [8, 1234, other]), /Another local window/);
		service.assertLocalProcessAccess(binding, 7);
		service.assertLocalProcessAccess(other, 8);
		assert.strictEqual(attaches, 2);
	});

	test('actual deferred transfer reply rechecks epoch before reservation commit and preserves original owner', async () => {
		const service = store.add(new PtyService(new NullLogService(), upcastPartial<IProductService>({}), { graceTime: 60000, shortGraceTime: 6000, scrollback: 100 }, 0));
		const started = new DeferredPromise<void>();
		const cwd = new DeferredPromise<string>();
		const process = { pid: 1234, workspaceId: 'actual', workspaceName: 'Actual', attach: () => { }, shutdown: () => { },
			getCwd: () => { started.complete(); return cwd.p; }, isOrphaned: async () => true,
			processLaunchOptions: { options: { shellIntegration: { nonce: 'adapter-test' } } }, shellLaunchConfig: {} };
		Reflect.get(service, '_ptys').set(7, process);
		const { channel, registry, binding } = setup(service);
		await channel!.call('attachToProcess', [7, 1234]);
		const originalOwner = Reflect.get(service, 'localOwners').get(7);
		registry.update(2, 1);
		const target = store.add(registry.bind({ windowId: 2, generation: 1, workspaceId: 'actual' }));
		let requestId = 0;
		store.add(service.onDidRequestDetach(event => requestId = event.requestId));
		const request = service.requestDetachInstance('actual', 9, target);
		const reply = channel!.call('acceptDetachInstanceReply', [requestId, 7, { forged: true }]);
		const rejected = assert.rejects(reply, /Stale/);
		await started.p;
		registry.update(1, 2);
		await cwd.complete('/cwd');
		await rejected;
		await request;
		assert.deepStrictEqual({ sameOwner: Reflect.get(service, 'localOwners').get(7) === originalOwner, reservations: Reflect.get(service, 'localTransfers').size }, { sameOwner: true, reservations: 0 });
		assert.strictEqual(originalOwner.owner, binding.owner);
	});

	test('adapter does not reject an already committed synchronous attachment after later epoch update', async () => {
		let registry: LocalPtyOwnerRegistry;
		const service = upcastPartial<PtyService>({ attachToProcess: async (_id, _pid, binding) => {
			binding!.assertCurrent();
			queueMicrotask(() => registry.update(1, 2));
		} });
		const result = setup(service); registry = result.registry;
		await result.channel!.call('attachToProcess', [7, 1234]);
		assert.throws(() => result.binding.assertCurrent(), /Stale/);
	});

	test('actual transferred owner alone receives process data and immediate exit after owner removal', async () => {
		const service = store.add(new PtyService(new NullLogService(), upcastPartial<IProductService>({}), { graceTime: 60000, shortGraceTime: 6000, scrollback: 100 }, 0));
		const process = { pid: 1234, workspaceId: 'actual', workspaceName: 'Actual', attach: () => { }, shutdown: () => { },
			getCwd: async () => '/cwd', isOrphaned: async () => true,
			processLaunchOptions: { options: { shellIntegration: { nonce: 'event-test' } } }, shellLaunchConfig: {} };
		Reflect.get(service, '_ptys').set(7, process);
		const source = setup(service);
		const target = setup(service, true, 10000, 2, source.registry);
		await source.channel!.call('attachToProcess', [7, 1234]);
		const received: string[] = [];
		store.add(source.channel!.listen('onProcessData')( () => received.push('source-data')));
		store.add(source.channel!.listen('onProcessExit')( () => received.push('source-exit')));
		store.add(target.channel!.listen('onProcessData')( () => received.push('target-data')));
		store.add(target.channel!.listen('onProcessExit')( () => received.push('target-exit')));
		await timeout(0);
		let requestId = 0;
		store.add(service.onDidRequestDetach(event => requestId = event.requestId));
		const requesting = target.channel!.call('requestDetachInstance', ['actual', 9]);
		await timeout(0);
		await source.channel!.call('acceptDetachInstanceReply', [requestId, 7]);
		await requesting;
		await target.channel!.call('attachToProcess', [7, 1234]);
		Reflect.get(service, '_onProcessData').fire({ id: 7, event: 'data' });
		const owner = Reflect.get(service, 'localOwners').get(7).owner;
		Reflect.get(service, '_ptys').delete(7);
		Reflect.get(service, 'localOwners').delete(7);
		// The actual service exit handler supplies this captured internal snapshot.
		Reflect.get(service, '_onProcessExit').fire({ id: 7, event: 0, localOwner: owner });
		await timeout(0);
		assert.deepStrictEqual(received, ['target-data', 'target-exit']);
	});

	test('actual parent filter requires prior epoch metadata and freezes binding before renderer handshake', async () => {
		let received: LocalPtyOwnerBinding | undefined;
		const service = upcastPartial<PtyService>({ createProcess: async (...args: Parameters<PtyService['createProcess']>) => { received = args[13]; return 7; } });
		const parent = store.add(new LocalPtyOwnerConnections(() => service));
		const owner = { windowId: 1, generation: 1, workspaceId: 'actual' };
		const rejected = new TestPort(); rejected.other = new TestPort(); rejected.other.other = rejected;
		assert.strictEqual(parent.handledClientConnection({ data: { kind: 'localPtyOwner', owner }, ports: [rejected] }), true);
		assert.strictEqual(rejected.closed, true);
		assert.strictEqual(parent.handledClientConnection({ data: { kind: 'localPtyOwnerEpoch', windowId: 1, generation: 1 }, ports: [] }), true);
		const port = new TestPort(); const other = new TestPort(); port.other = other; other.other = port;
		parent.handledClientConnection({ data: { kind: 'localPtyOwner', owner }, ports: [port] });
		owner.workspaceId = 'renderer-mutated';
		const client = store.add(new IPCClient({
			onMessage: Event.fromNodeEventEmitter<VSBuffer>(other, 'message', (event: MessageEvent) => VSBuffer.wrap(event.data as Uint8Array)),
			send: message => other.postMessage(message.buffer)
		}, 'window:forged'));
		const channel = client.getChannel(TerminalIpcChannels.PtyHostWindow);
		await channel.call('createProcess', []);
		assert.deepStrictEqual(received!.owner, { windowId: 1, generation: 1, workspaceId: 'actual' });
		parent.handledClientConnection({ data: { kind: 'localPtyOwnerEpoch', windowId: 1, generation: 2 }, ports: [] });
		assert.deepStrictEqual({ closed: port.closed, messages: port.listenerCount('message'), closes: port.listenerCount('close') }, { closed: true, messages: 0, closes: 0 });
		assert.strictEqual(parent.handledClientConnection({ data: undefined, ports: [] }), false);
	});

	test('owned adapter rejects global management mutations without invoking them', async () => {
		let calls = 0;
		const { channel } = setup(upcastPartial<PtyService>({ reduceConnectionGraceTime: async () => { calls++; }, installAutoReply: async () => { calls++; } }));
		await assert.rejects(channel!.call('reduceConnectionGraceTime'), /Unsupported/);
		await assert.rejects(channel!.call('installAutoReply', ['match', 'reply', 'owner']), /Unsupported/);
		assert.strictEqual(calls, 0);
	});

	test('parent epoch invalidation closes only stale window endpoints and all subscriptions', async () => {
		const parent = store.add(new LocalPtyOwnerConnections(() => upcastPartial<PtyService>({})));
		const ports = [new TestPort(), new TestPort()];
		for (const [index, port] of ports.entries()) {
			port.other = new TestPort(); port.other.other = port;
			parent.handledClientConnection({ data: { kind: 'localPtyOwnerEpoch', windowId: index + 1, generation: 1 }, ports: [] });
			parent.handledClientConnection({ data: { kind: 'localPtyOwner', owner: { windowId: index + 1, generation: 1, workspaceId: 'actual' } }, ports: [port] });
		}
		parent.handledClientConnection({ data: { kind: 'localPtyOwnerEpoch', windowId: 1, generation: 2 }, ports: [] });
		assert.deepStrictEqual(ports.map(port => ({ closed: port.closed, messages: port.listenerCount('message') })), [{ closed: true, messages: 0 }, { closed: false, messages: 1 }]);
		parent.dispose();
		assert.deepStrictEqual(ports.map(port => ({ closed: port.closed, listeners: port.eventNames() })), [{ closed: true, listeners: [] }, { closed: true, listeners: [] }]);
	});

	test('unhandshaken timeout closes endpoint and disposes subscriptions and binding without RPC', async () => {
		let calls = 0;
		const service = upcastPartial<PtyService>({ createProcess: async () => ++calls });
		const { binding, port } = setup(service, false, 5);
		await timeout(20);
		assert.deepStrictEqual({ closed: port.closed, messages: port.listenerCount('message'), closes: port.listenerCount('close'), calls }, { closed: true, messages: 0, closes: 0, calls: 0 });
		assert.throws(() => binding.assertCurrent(), /Untrusted/);
	});

	test('handshake cancels deadline and disconnect disposes the endpoint subscriptions', async () => {
		const { channel, port, other, binding } = setup(upcastPartial<PtyService>({ getEnvironment: async () => ({}) }), true, 5);
		await channel!.call('getEnvironment');
		await timeout(20);
		assert.strictEqual(port.closed, false);
		other.close();
		assert.deepStrictEqual({ closed: port.closed, messages: port.listenerCount('message'), closes: port.listenerCount('close') }, { closed: true, messages: 0, closes: 0 });
		assert.throws(() => binding.assertCurrent(), /Untrusted/);
	});
});
