/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { deepStrictEqual, strictEqual } from 'assert';
import { DeferredPromise } from '../../../base/common/async.js';
import { Event } from '../../../base/common/event.js';
import { DisposableStore } from '../../../base/common/lifecycle.js';
import { IChannel, ProxyChannel } from '../../../base/parts/ipc/common/ipc.js';
import { upcastPartial } from '../../../base/test/common/mock.js';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../base/test/common/utils.js';
import { NullLogService } from '../../../platform/log/common/log.js';
import { IProductService } from '../../../platform/product/common/productService.js';
import { RemoteAgentConnectionContext } from '../../../platform/remote/common/remoteAgentEnvironment.js';
import { IPtyService, IRemoteTerminalRestoreRequest, IRemoteTerminalRestoreResult } from '../../../platform/terminal/common/terminal.js';
import { PtyHostService } from '../../../platform/terminal/node/ptyHostService.js';
import { PtyService } from '../../../platform/terminal/node/ptyService.js';
import { RemoteTerminalChannelClient } from '../../../workbench/contrib/terminal/common/remote/remoteTerminalChannel.js';
import { RemoteTerminalChannelRequest } from '../../../workbench/contrib/terminal/common/remote/terminal.js';
import { RemoteTerminalChannel } from '../../node/remoteTerminalChannel.js';

suite('Remote terminal atomic restore transport', () => {
	const store = ensureNoDisposablesAreLeakedInTestSuite();
	const request: IRemoteTerminalRestoreRequest = { version: 1, workspaceId: 'workspace', id: 21, pid: 72265, nonce: 'saved-history' };

	test('actual client, server dispatcher and generic proxy reach the owning atomic method with workspace identity', async () => {
		const owner = store.add(new PtyService(new NullLogService(), upcastPartial<IProductService>({}), { graceTime: 60000, shortGraceTime: 6000, scrollback: 100 }, 0));
		const attached: number[] = [];
		const process = (id: number, nonce: string, pid: number) => ({ workspaceId: request.workspaceId, pid, isDisposed: false, processLaunchOptions: { options: { shellIntegration: { nonce } } }, attach: () => attached.push(id), shutdown: () => { } });
		const current = process(21, 'different-history', request.pid);
		const revived = process(42, request.nonce, -1);
		Reflect.get(owner, '_ptys').set(21, current).set(42, revived);
		Reflect.get(owner, '_revivedPtyIdMap').set('workspace-21', { newId: 42, process: revived, state: { processDetails: { workspaceId: request.workspaceId, pid: request.pid, shellIntegrationNonce: request.nonce } } });
		const ipc = ProxyChannel.fromService(owner, store.add(new DisposableStore()));
		const ownerCalls: string[] = [];
		const proxy = ProxyChannel.toService<IPtyService>({
			call: (command, args) => { ownerCalls.push(command); return ipc.call(undefined, command, args); },
			listen: () => Event.None
		});
		const host = Object.create(PtyHostService.prototype) as PtyHostService;
		Object.assign(host, { __proxy: proxy, __connection: {} });
		const server = Object.create(RemoteTerminalChannel.prototype) as RemoteTerminalChannel;
		Object.assign(server, { _ptyHostService: host });
		const wireCalls: unknown[] = [];
		const channel: IChannel = {
			call: (command, args) => {
				wireCalls.push([command, args]);
				return server.call(upcastPartial<RemoteAgentConnectionContext>({ remoteAuthority: 'ssh-remote+test' }), command as RemoteTerminalChannelRequest, args);
			},
			listen: () => Event.None
		};
		const client = Object.create(RemoteTerminalChannelClient.prototype) as RemoteTerminalChannelClient;
		Object.assign(client, { _channel: channel, _workspaceContextService: { getWorkspace: () => ({ id: request.workspaceId }) } });
		deepStrictEqual(await client.attachToRevivedProcess(request.id, request.pid, request.nonce), { type: 'attached', protocolVersion: 1, id: 42, selection: 'revived' });
		deepStrictEqual(wireCalls, [['$attachToRevivedProcess', request]]);
		deepStrictEqual(ownerCalls, ['attachToRevivedProcess']);
		deepStrictEqual(attached, [42]);
		deepStrictEqual(await client.attachToRevivedProcess(0, request.pid, request.nonce), { type: 'refused', protocolVersion: 1, reason: 'invalidIdentity' });
		strictEqual(wireCalls.length, 1);
		deepStrictEqual(attached, [42]);
	});

	for (const replacement of ['connection', 'proxy', 'lost-response']) {
		test(`owner ${replacement} refuses an outstanding restore without replay`, async () => {
			const response = new DeferredPromise<IRemoteTerminalRestoreResult>();
			let firstCalls = 0;
			let replacementCalls = 0;
			const host = Object.create(PtyHostService.prototype) as PtyHostService;
			Object.assign(host, { __connection: {}, __proxy: { attachToRevivedProcess: () => { firstCalls++; return response.p; } } });
			const result = host.attachToRevivedProcess(request);
			if (replacement === 'connection') { Reflect.set(host, '__connection', {}); }
			if (replacement === 'proxy') { Reflect.set(host, '__proxy', { attachToRevivedProcess: async () => { replacementCalls++; return { type: 'attached', protocolVersion: 1, id: 99 }; } }); }
			if (replacement === 'lost-response') { await response.error(new Error('connection lost after owner mutation')); }
			else { await response.complete({ type: 'attached', protocolVersion: 1, id: 42, selection: 'revived' }); }
			deepStrictEqual(await result, { type: 'refused', protocolVersion: 1, reason: replacement === 'lost-response' ? 'transportFailed' : 'ownerChanged' });
			deepStrictEqual([firstCalls, replacementCalls], [1, 0]);
		});
	}

	for (const protocolVersion of [undefined, 2]) {
		for (const type of ['attached', 'refused']) {
			test(`proxy refuses a missing/unknown owner reply version without replay: ${protocolVersion}/${type}`, async () => {
				let calls = 0;
				const host = Object.create(PtyHostService.prototype) as PtyHostService;
				Object.assign(host, { __connection: {}, __proxy: { attachToRevivedProcess: async () => {
					calls++;
					return { type, protocolVersion, id: 42, selection: 'revived', reason: 'identityNotFound' };
				} } });
				deepStrictEqual(await host.attachToRevivedProcess(request), { type: 'refused', protocolVersion: 1, reason: 'invalidReply' });
				strictEqual(calls, 1);
			});
		}
	}

	test('missing owner is refused without spawning a pty host', async () => {
		const host = Object.create(PtyHostService.prototype) as PtyHostService;
		Object.assign(host, { _startPtyHost: () => { throw new Error('must not start a replacement owner'); } });
		deepStrictEqual(await host.attachToRevivedProcess(request), { type: 'refused', protocolVersion: 1, reason: 'ownerUnavailable' });
		strictEqual(Reflect.get(host, '__connection'), undefined);
	});
});
