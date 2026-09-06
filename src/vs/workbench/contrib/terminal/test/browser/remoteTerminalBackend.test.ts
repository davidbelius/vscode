/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { deepStrictEqual } from 'assert';
import { Event } from '../../../../../base/common/event.js';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../../../base/test/common/utils.js';
import { upcastPartial } from '../../../../../base/test/common/mock.js';
import { IStorageService, StorageScope, StorageTarget } from '../../../../../platform/storage/common/storage.js';
import { RemoteTerminalBackend } from '../../browser/remoteTerminalBackend.js';
import { RemoteTerminalChannelClient } from '../../common/remote/remoteTerminalChannel.js';
import { TerminalStorageKeys } from '../../common/terminalStorageKeys.js';
import { workbenchInstantiationService } from '../../../../test/browser/workbenchTestServices.js';

suite('RemoteTerminalBackend - incomplete revival', () => {
	const store = ensureNoDisposablesAreLeakedInTestSuite();

	test('retains the recovery records until restored processes are attached', async () => {
		const instantiationService = workbenchInstantiationService(undefined, store);
		const storage = instantiationService.invokeFunction(accessor => accessor.get(IStorageService));
		const buffer = JSON.stringify({ version: 1, state: [{ id: 41 }, { id: 42 }, { id: 43 }] });
		const layout = JSON.stringify({ tabs: [{ isActive: true, terminals: [41, 42, 43].map(terminal => ({ terminal, relativeSize: 1 / 3 })) }] });
		storage.store(TerminalStorageKeys.TerminalBufferState, buffer, StorageScope.WORKSPACE, StorageTarget.MACHINE);
		storage.store(TerminalStorageKeys.TerminalLayoutInfo, layout, StorageScope.WORKSPACE, StorageTarget.MACHINE);
		const channel = upcastPartial<RemoteTerminalChannelClient>({
			onPtyHostExit: Event.None,
			onPtyHostStart: Event.None,
			onPtyHostUnresponsive: Event.None,
			onPtyHostResponsive: Event.None,
			onPtyHostRequestResolveVariables: Event.None,
			onProcessData: Event.None,
			onProcessReplay: Event.None,
			onProcessOrphanQuestion: Event.None,
			onDidRequestDetach: Event.None,
			onProcessReady: Event.None,
			onDidChangeProperty: Event.None,
			onProcessExit: Event.None,
			onExecuteCommand: Event.None,
			reviveTerminalProcesses: async () => {},
			setTerminalLayoutInfo: async () => {},
			getTerminalLayoutInfo: async () => undefined,
		});
		const backend = store.add(instantiationService.createInstance(RemoteTerminalBackend, 'test-remote', channel));
		await backend.getTerminalLayoutInfo();
		deepStrictEqual({
			buffer: storage.get(TerminalStorageKeys.TerminalBufferState, StorageScope.WORKSPACE),
			layout: storage.get(TerminalStorageKeys.TerminalLayoutInfo, StorageScope.WORKSPACE),
		}, { buffer, layout }, 'reviving server processes alone must not consume the only recovery records');
	});
});
