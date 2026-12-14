/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { VSBuffer } from '../../../base/common/buffer.js';
import { Emitter, Event } from '../../../base/common/event.js';
import { revive } from '../../../base/common/marshalling.js';
import { Disposable, DisposableMap, toDisposable } from '../../../base/common/lifecycle.js';
import { ClientConnectionEvent, IMessagePassingProtocol, IPCServer, IServerChannel, ProxyChannel } from '../../../base/parts/ipc/common/ipc.js';
import { MessageEvent, MessagePortMain } from '../../../base/parts/sandbox/node/electronTypes.js';
import { ILocalPtyOwner, ILocalPtyReloadControl, TerminalIpcChannels } from '../common/terminal.js';
import { LocalPtyOwnerBinding, LocalPtyOwnerRegistry, PtyService } from './ptyService.js';

/** A local terminal endpoint with a main-issued immutable owner binding. */
export class LocalPtyOwnerConnection extends Disposable {
	constructor(port: MessagePortMain, private readonly binding: LocalPtyOwnerBinding, service: PtyService, handshakeTimeout = 10000, completeRestore?: (binding: LocalPtyOwnerBinding) => void) {
		super();
		const onConnect = this._register(new Emitter<ClientConnectionEvent>());
		const onDisconnect = this._register(new Emitter<void>());
		const onMessage = Event.fromNodeEventEmitter<VSBuffer>(port, 'message', (event: MessageEvent) => VSBuffer.wrap(event.data as Uint8Array));
		const protocol: IMessagePassingProtocol = { onMessage, send: message => port.postMessage(message.buffer) };
		const server = this._register(new IPCServer(onConnect.event));
		const channel = ProxyChannel.fromService(service, this._store);
		const processCommands = new Set([
			'updateTitle', 'updateIcon', 'clearBuffer', 'setParentWindow', 'detachFromProcess',
			'start', 'shutdown', 'input', 'sendSignal', 'processBinary', 'resize', 'getInitialCwd',
			'getCwd', 'acknowledgeDataEvent', 'setUnicodeVersion', 'setNextCommandId',
			'orphanQuestionReply', 'refreshProperty', 'updateProperty'
		]);
		const readCommands = new Set(['getPerformanceMarks', 'getLatency', 'getDefaultSystemShell', 'getEnvironment', 'getWslPath']);
		const ownedChannel: IServerChannel = {
			listen: (context, event, arg) => {
				binding.assertCurrent();
				if (event === 'onProcessExit') { return service.getLocalProcessExitEvent(binding) as Event<never>; }
				return Event.filter(channel.listen(context, event, arg), value => {
					try {
						binding.assertCurrent();
						if (value && typeof value === 'object' && 'id' in value && typeof value.id === 'number') {
							service.assertLocalProcessAccess(binding, value.id);
						}
						return true;
					} catch { return false; }
				});
			},
			call: <T>(context: string, command: string, args: Parameters<IServerChannel['call']>[2] = []) => (async () => {
				binding.assertCurrent();
				const fixedArgs = (count: number) => Array.from({ length: count }, (_, index) => revive(args[index]));
				switch (command) {
					case 'completeLocalTerminalRestore':
						if (!completeRestore) { throw new Error('Local reload control unavailable'); }
						completeRestore(binding); return;
					case 'createProcess': {
						const id = await Reflect.apply(service.createProcess, service, [...fixedArgs(13), binding]) as number;
						return id;
					}
					case 'attachToProcess': {
						await service.attachToProcess(args[0], args[1], binding);
						return;
					}
					case 'requestDetachInstance':
						return service.requestDetachInstance(args[0], args[1], binding);
					case 'acceptDetachInstanceReply':
						return service.acceptDetachInstanceReply(args[0], args[1], binding);
					case 'getRevivedPtyNewId':
					case 'reviveTerminalProcesses':
						return channel.call(context, command, [binding.owner.workspaceId, ...args.slice(1)]);
					case 'setTerminalLayoutInfo':
					case 'getTerminalLayoutInfo':
						return channel.call(context, command, [{ ...args[0], workspaceId: binding.owner.workspaceId }]);
					case 'listProcesses':
						return (await service.listProcesses()).filter(process => process.workspaceId === binding.owner.workspaceId);
					case 'serializeTerminalState':
						for (const id of args[0]) { service.assertLocalProcessAccess(binding, id); }
						return channel.call(context, command, fixedArgs(1));
					default:
						if (processCommands.has(command)) {
							service.assertLocalProcessAccess(binding, args[0]);
							return channel.call(context, command, args);
						}
						if (readCommands.has(command)) { return channel.call(context, command, args); }
						throw new Error(`Unsupported local pty command: ${command}`);
				}
			})() as Promise<T>
		};
		server.registerChannel(TerminalIpcChannels.PtyHostWindow, ownedChannel);
		const timer = setTimeout(() => this.dispose(), handshakeTimeout);
		this._register(toDisposable(() => clearTimeout(timer)));
		this._register(Event.once(onMessage)(() => clearTimeout(timer)));
		this._register(Event.fromNodeEventEmitter<void>(port, 'close')(() => this.dispose()));
		this._register(toDisposable(() => {
			onDisconnect.fire();
			binding.dispose();
			port.close();
		}));
		onConnect.fire({ protocol, onDidClientDisconnect: onDisconnect.event });
		port.start();
	}
	get owner(): ILocalPtyOwner { return this.binding.owner; }
}

/** Receives owner control metadata exclusively from the main-process parent transport. */
export class LocalPtyOwnerConnections extends Disposable {
	private readonly registry = new LocalPtyOwnerRegistry();
	private readonly connections = this._register(new DisposableMap<MessagePortMain, LocalPtyOwnerConnection>());

	private reload: ReturnType<PtyService['createLocalReloadControl']> | undefined;
	constructor(private readonly getService: () => PtyService) { super(); }
	get reloadControl(): ILocalPtyReloadControl {
		return this.reload ??= this.getService().createLocalReloadControl(this.registry);
	}

	handledClientConnection(event: MessageEvent): boolean {
		const data = event.data;
		if (!data || typeof data !== 'object' || !('kind' in data)) { return false; }
		if (data.kind === 'localPtyOwnerEpoch') {
			try {
				if ('windowId' in data && 'generation' in data && typeof data.windowId === 'number' && typeof data.generation === 'number') {
					this.registry.update(data.windowId, data.generation);
					this.reload?.epoch(data.windowId, data.generation);
					for (const [port, connection] of this.connections) {
						if (connection.owner.windowId === data.windowId && connection.owner.generation < data.generation) {
							this.connections.deleteAndDispose(port);
						}
					}
				}
			} catch {
				// Invalid trusted metadata must not install or revive an endpoint.
			} finally {
				for (const port of event.ports) { port.close(); }
			}
			return true;
		}
		if (data.kind !== 'localPtyOwner') { return false; }
		const port = event.ports.at(0);
		for (const extra of event.ports.slice(1)) { extra.close(); }
		if (!port) { return true; }
		let binding: LocalPtyOwnerBinding | undefined;
		try {
			if (!('owner' in data) || !data.owner || typeof data.owner !== 'object') { throw new Error('Missing local pty owner'); }
			binding = this.registry.bind(data.owner as ILocalPtyOwner);
			this.connections.set(port, new LocalPtyOwnerConnection(port, binding, this.getService(), 10000, current => this.reload?.complete(current)));
			port.once('close', () => {
				const owner = binding!.owner;
				this.connections.deleteAndDispose(port);
				if (![...this.connections.values()].some(connection => connection.owner.windowId === owner.windowId && connection.owner.generation === owner.generation && connection.owner.workspaceId === owner.workspaceId)) { this.reload?.disconnected(owner); }
			});
		} catch {
			binding?.dispose();
			port.close();
		}
		return true;
	}
}
