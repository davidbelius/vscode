/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { deepStrictEqual } from 'assert';
import { DeferredPromise, timeout } from '../../../../../base/common/async.js';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../../../base/test/common/utils.js';
import { NullLogService } from '../../../../../platform/log/common/log.js';
import { StorageScope, StorageTarget } from '../../../../../platform/storage/common/storage.js';
import type { ISerializedTerminalState, ITerminalsLayoutInfoById } from '../../../../../platform/terminal/common/terminal.js';
import { ShutdownReason } from '../../../../services/lifecycle/common/lifecycle.js';
import { TestStorageService } from '../../../../test/common/workbenchTestServices.js';
import { RemoteTerminalBackend } from '../../browser/remoteTerminalBackend.js';
import { TerminalService } from '../../browser/terminalService.js';
import { TerminalStorageKeys } from '../../common/terminalStorageKeys.js';

suite('RemoteTerminalBackend', () => {
	const store = ensureNoDisposablesAreLeakedInTestSuite();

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
