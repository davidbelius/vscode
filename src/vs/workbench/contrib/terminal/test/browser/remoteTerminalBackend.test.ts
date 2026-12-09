/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { deepStrictEqual } from 'assert';
import { Event } from '../../../../../base/common/event.js';
import { upcastPartial } from '../../../../../base/test/common/mock.js';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../../../base/test/common/utils.js';
import { ICommandService } from '../../../../../platform/commands/common/commands.js';
import { IConfigurationService } from '../../../../../platform/configuration/common/configuration.js';
import { IInstantiationService } from '../../../../../platform/instantiation/common/instantiation.js';
import { NullLogService } from '../../../../../platform/log/common/log.js';
import { IRemoteAuthorityResolverService } from '../../../../../platform/remote/common/remoteAuthorityResolver.js';
import { StorageScope, StorageTarget } from '../../../../../platform/storage/common/storage.js';
import { ITerminalLogService, type ISerializedTerminalState, type ITerminalsLayoutInfoById } from '../../../../../platform/terminal/common/terminal.js';
import { IConfigurationResolverService } from '../../../../services/configurationResolver/common/configurationResolver.js';
import { IHistoryService } from '../../../../services/history/common/history.js';
import { IRemoteAgentService } from '../../../../services/remote/common/remoteAgentService.js';
import { IStatusbarService } from '../../../../services/statusbar/browser/statusbar.js';
import { TestContextService, TestStorageService } from '../../../../test/common/workbenchTestServices.js';
import { RemoteTerminalBackend } from '../../browser/remoteTerminalBackend.js';
import { RemoteTerminalChannelClient } from '../../common/remote/remoteTerminalChannel.js';
import { DeferredPromise, timeout } from '../../../../../base/common/async.js';
import { ShutdownReason } from '../../../../services/lifecycle/common/lifecycle.js';
import { TerminalService } from '../../browser/terminalService.js';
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

	test('revives only the replacement layout when the old split is still in the process buffer', async () => {
		const layout = (ids: number[]): ITerminalsLayoutInfoById => ({
			tabs: [{
				isActive: true,
				activePersistentProcessId: ids[0],
				terminals: ids.map(terminal => ({ terminal, relativeSize: 1 / ids.length }))
			}],
			background: []
		});
		const oldSplit = layout([5, 6]);
		const replacement = layout([7]);
		const processIds = [5, 6, 7];
		const acknowledgement = new DeferredPromise<void>();
		const storage = store.add(new TestStorageService());
		storage.store(TerminalStorageKeys.TerminalLayoutInfo, JSON.stringify(oldSplit), StorageScope.WORKSPACE, StorageTarget.MACHINE);

		const calls: string[] = [];
		let restoredLayout: ITerminalsLayoutInfoById | undefined;
		const channel = {
			setTerminalLayoutInfo: async (value: ITerminalsLayoutInfoById) => {
				calls.push('layout');
				await acknowledgement.p;
				restoredLayout = value;
			},
			serializeTerminalState: async (ids: number[]) => {
				deepStrictEqual(ids, processIds, 'both old PTYs are still registered when the snapshot is taken');
				calls.push('buffers');
				return JSON.stringify({ version: 1, state: ids.map(id => ({ id })) });
			},
			reviveTerminalProcesses: async (_workspace: string, state: ISerializedTerminalState[]) => {
				deepStrictEqual(state.map(p => p.id), processIds);
			},
			getTerminalLayoutInfo: async () => restoredLayout
		};
		const backend: RemoteTerminalBackend = Object.assign(Object.create(RemoteTerminalBackend.prototype), {
			_remoteTerminalChannel: channel,
			_getWorkspaceId: () => 'test-remote',
			_storageService: storage,
			_ptys: new Map(processIds.map(id => [id, { id }])),
			_logService: new NullLogService()
		});
		const workbench = Object.create(TerminalService.prototype);
		Object.defineProperty(workbench, 'instances', { value: [{ persistentProcessId: 7 }] });
		const group = { getLayoutInfo: () => replacement.tabs[0] };
		Object.assign(workbench, {
			_primaryBackend: backend,
			_terminalGroupService: { groups: [group], activeGroup: group },
			_backgroundedTerminalInstances: [],
			_terminalConfigurationService: { config: { enablePersistentSessions: true, confirmOnExit: 'never' } },
			_shouldReviveProcesses: () => true,
			_logService: new NullLogService()
		});

		const closing = workbench._onBeforeShutdownAsync(ShutdownReason.CLOSE);
		try {
			await timeout(0);
			deepStrictEqual(calls, ['layout'], 'buffer capture waits for the current layout');
			deepStrictEqual(storage.get(TerminalStorageKeys.TerminalLayoutInfo, StorageScope.WORKSPACE), JSON.stringify(oldSplit));
		} finally {
			await acknowledgement.complete();
			await closing;
		}
		deepStrictEqual(calls, ['layout', 'buffers']);
		deepStrictEqual(await backend.getTerminalLayoutInfo(), replacement);
	});
});
