/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { deepStrictEqual, strictEqual } from 'assert';
import { DeferredPromise, timeout } from '../../../../../base/common/async.js';
import { Event } from '../../../../../base/common/event.js';
import { upcastPartial } from '../../../../../base/test/common/mock.js';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../../../base/test/common/utils.js';
import { ICommandService } from '../../../../../platform/commands/common/commands.js';
import { IConfigurationService } from '../../../../../platform/configuration/common/configuration.js';
import { IInstantiationService } from '../../../../../platform/instantiation/common/instantiation.js';
import { NullLogService } from '../../../../../platform/log/common/log.js';
import { IRemoteAuthorityResolverService } from '../../../../../platform/remote/common/remoteAuthorityResolver.js';
import { StorageScope, StorageTarget } from '../../../../../platform/storage/common/storage.js';
import { ITerminalLogService, type ITerminalsLayoutInfoById } from '../../../../../platform/terminal/common/terminal.js';
import { IConfigurationResolverService } from '../../../../services/configurationResolver/common/configurationResolver.js';
import { IHistoryService } from '../../../../services/history/common/history.js';
import { IRemoteAgentService } from '../../../../services/remote/common/remoteAgentService.js';
import { IStatusbarService } from '../../../../services/statusbar/browser/statusbar.js';
import { TestContextService, TestStorageService } from '../../../../test/common/workbenchTestServices.js';
import { RemoteTerminalBackend } from '../../browser/remoteTerminalBackend.js';
import { RemoteTerminalChannelClient } from '../../common/remote/remoteTerminalChannel.js';
import { TerminalStorageKeys } from '../../common/terminalStorageKeys.js';

suite('RemoteTerminalBackend', () => {
	const store = ensureNoDisposablesAreLeakedInTestSuite();

	test('republishes the saved panel split as historical IDs after client close and terminal revival', async () => {
		const storage = store.add(new TestStorageService());
		const calls: unknown[] = [];
		const channel = upcastPartial<RemoteTerminalChannelClient>({
			onPtyHostExit: Event.None, onPtyHostStart: Event.None,
			onPtyHostUnresponsive: Event.None, onPtyHostResponsive: Event.None,
			onPtyHostRequestResolveVariables: Event.None,
			onProcessData: Event.None, onProcessReplay: Event.None,
			onProcessOrphanQuestion: Event.None, onDidRequestDetach: Event.None,
			onProcessReady: Event.None, onDidChangeProperty: Event.None,
			onProcessExit: Event.None, onExecuteCommand: Event.None,
			setTerminalLayoutInfo: async (layout, isRevived) => { calls.push({ layout, isRevived: !!isRevived }); },
			reviveTerminalProcesses: async () => { calls.push('revive'); },
			getTerminalLayoutInfo: async () => { calls.push('get'); return undefined; }
		});
		const context = new TestContextService();
		const createBackend = () => store.add(new RemoteTerminalBackend(
			'test-remote', channel, upcastPartial<IRemoteAgentService>({}), upcastPartial<IInstantiationService>({}),
			upcastPartial<ITerminalLogService>(new NullLogService()), upcastPartial<ICommandService>({}), storage,
			upcastPartial<IRemoteAuthorityResolverService>({}), context, upcastPartial<IConfigurationResolverService>({}),
			upcastPartial<IHistoryService>({}), upcastPartial<IConfigurationService>({}), upcastPartial<IStatusbarService>({})
		));
		const layout: ITerminalsLayoutInfoById = {
			tabs: [{ isActive: true, activePersistentProcessId: 2, terminals: [{ terminal: 1, relativeSize: 0.4 }, { terminal: 2, relativeSize: 0.6 }] }],
			background: [3]
		};
		const first = createBackend();
		await first.setTerminalLayoutInfo(layout);
		await first.getTerminalLayoutInfo();
		deepStrictEqual(storage.get(TerminalStorageKeys.TerminalLayoutInfo, StorageScope.WORKSPACE), JSON.stringify(layout));
		first.dispose();
		// Closing saves buffers; the server survives but the processes must be revived.
		storage.store(TerminalStorageKeys.TerminalBufferState, JSON.stringify({ version: 1, state: [{ id: 1 }, { id: 2 }, { id: 3 }] }), StorageScope.WORKSPACE, StorageTarget.MACHINE);
		await createBackend().getTerminalLayoutInfo();
		deepStrictEqual(calls, [
			{ layout, isRevived: false }, 'get', 'revive', { layout, isRevived: true }, 'get'
		]);
		deepStrictEqual(storage.get(TerminalStorageKeys.TerminalLayoutInfo, StorageScope.WORKSPACE), undefined);

		// Clearing the layout must also clear the saved copy before a later revival.
		const second = createBackend();
		await second.setTerminalLayoutInfo(layout);
		await second.setTerminalLayoutInfo(undefined);
		deepStrictEqual(storage.get(TerminalStorageKeys.TerminalLayoutInfo, StorageScope.WORKSPACE), undefined);
		storage.store(TerminalStorageKeys.TerminalBufferState, JSON.stringify({ version: 1, state: [{ id: 1 }] }), StorageScope.WORKSPACE, StorageTarget.MACHINE);
		await second.getTerminalLayoutInfo();
		deepStrictEqual(calls.slice(-4), [
			{ layout, isRevived: false }, { layout: undefined, isRevived: false }, 'revive', 'get'
		]);
	});
});

suite('RemoteTerminalBackend revival', () => {
	function backendWithProcesses(pids: Map<number, number>, revivedId: number | undefined | (() => number | undefined)) {
		const attempts: [id: number, pid: number | undefined][] = [];
		const lookups: number[] = [];
		const backend = Object.create(RemoteTerminalBackend.prototype) as RemoteTerminalBackend;
		const channel = {
			attachToProcess: async (id: number, pid?: number) => {
				attempts.push([id, pid]);
				if (!pids.has(id) || (pid !== undefined && pids.get(id) !== pid)) {
					throw new Error('Process ID or PID mismatch');
				}
			},
			getRevivedPtyNewId: async (id: number) => {
				lookups.push(id);
				return typeof revivedId === 'function' ? revivedId() : revivedId;
			}
		};
		Object.assign(backend, {
			_ptys: new Map(),
			_storageService: { get: () => undefined },
			_logService: { trace: () => { } },
			_instantiationService: { createInstance: (_type: unknown, id: number) => ({ id }) },
			_remoteTerminalChannel: channel
		});
		return { backend, attempts, lookups, channel };
	}

	test('matching current process wins over stale revival mapping', async () => {
		const { backend, attempts, lookups } = backendWithProcesses(new Map([[21, 72265], [42, 99999]]), 42);
		deepStrictEqual(await backend.attachToRevivedProcess(21, 72265), { id: 21 });
		deepStrictEqual(attempts, [[21, 72265]]);
		deepStrictEqual(lookups, []);
	});

	test('PID mismatch uses revived process mapping', async () => {
		const { backend, attempts, lookups } = backendWithProcesses(new Map([[21, 99999], [42, 88888]]), 42);
		deepStrictEqual(await backend.attachToRevivedProcess(21, 72265), { id: 42 });
		deepStrictEqual(attempts, [[21, 72265], [42, undefined]]);
		deepStrictEqual(lookups, [21]);
	});

	test('missing current process attaches the revived process', async () => {
		const { backend, attempts, lookups } = backendWithProcesses(new Map([[42, 88888]]), 42);
		deepStrictEqual(await backend.attachToRevivedProcess(21, 72265), { id: 42 });
		deepStrictEqual(attempts, [[21, 72265], [42, undefined]]);
		deepStrictEqual(lookups, [21]);
	});

	for (const order of ['editor first', 'layout pending', 'layout settled']) {
		test(`saved remote editor attaches with ${order}`, async () => {
			const processes = new Map<number, number>();
			const { backend, channel } = backendWithProcesses(processes, () => processes.has(42) ? 42 : undefined);
			const buffer = JSON.stringify({ version: 1, state: [{ id: 21 }] });
			const storage = new Map<string, string>([[TerminalStorageKeys.TerminalBufferState, buffer]]);
			const finishRevival = new DeferredPromise<void>();
			let revivalCount = 0;
			Object.assign(backend, {
				_workspaceContextService: { getWorkspace: () => ({ id: 'workspace' }) },
				_storageService: { get: (key: string) => storage.get(key), remove: (key: string) => storage.delete(key) }
			});
			Object.assign(channel, {
				reviveTerminalProcesses: async (workspaceId: string, state: unknown) => {
					strictEqual(workspaceId, 'workspace');
					deepStrictEqual(state, [{ id: 21 }]);
					revivalCount++;
					await finishRevival.p;
					processes.set(42, 88888);
				},
				getTerminalLayoutInfo: async () => undefined
			});

			let layout = order === 'editor first' ? undefined : backend.getTerminalLayoutInfo();
			if (order === 'layout settled') {
				await finishRevival.complete();
				await layout;
			}
			const attachment = backend.attachToRevivedProcess(21, 72265);
			// Let any uncoordinated lookup finish while the remote revival RPC is still pending.
			await timeout(0);
			strictEqual(revivalCount, 1);
			layout ??= backend.getTerminalLayoutInfo();
			if (order !== 'layout settled') {
				await finishRevival.complete();
			}
			await layout;
			strictEqual(revivalCount, 1);
			deepStrictEqual(await attachment, { id: 42 });
		});
	}

	test('unknown PID uses revival mapping before an unverified original ID', async () => {
		const { backend, attempts, lookups } = backendWithProcesses(new Map([[21, 99999], [42, 88888]]), 42);
		deepStrictEqual(await backend.attachToRevivedProcess(21, 0), { id: 42 });
		deepStrictEqual(attempts, [[42, undefined]]);
		deepStrictEqual(lookups, [21]);
	});

	test('unknown PID uses original ID when there is no mapping', async () => {
		const { backend, attempts, lookups } = backendWithProcesses(new Map([[21, 72265]]), undefined);
		deepStrictEqual(await backend.attachToRevivedProcess(21, 0), { id: 21 });
		deepStrictEqual(attempts, [[21, undefined]]);
		deepStrictEqual(lookups, [21]);
	});

	test('rejected mapped attach returns no process', async () => {
		const { backend, attempts, lookups } = backendWithProcesses(new Map(), 42);
		strictEqual(await backend.attachToRevivedProcess(21, 72265), undefined);
		deepStrictEqual(attempts, [[21, 72265], [42, undefined]]);
		deepStrictEqual(lookups, [21]);
	});

	test('PID mismatch without a mapping does not attach another process', async () => {
		const { backend, attempts } = backendWithProcesses(new Map([[21, 99999]]), undefined);
		strictEqual(await backend.attachToRevivedProcess(21, 72265), undefined);
		deepStrictEqual(attempts, [[21, 72265]]);
	});
});
