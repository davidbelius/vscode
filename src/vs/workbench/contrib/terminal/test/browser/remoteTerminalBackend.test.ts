/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { deepStrictEqual } from 'assert';
import { DeferredPromise } from '../../../../../base/common/async.js';
import { CancellationTokenSource } from '../../../../../base/common/cancellation.js';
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
	let backend: RemoteTerminalBackend;
	let storage: IStorageService;
	let response: DeferredPromise<string>;
	let serializationStarted: DeferredPromise<void>;
	let buffer: string;
	let layout: string;
	let serializeCalls: number;
	let layoutResponse: Promise<void>;

	setup(() => {
		const instantiationService = workbenchInstantiationService(undefined, store);
		storage = instantiationService.invokeFunction(accessor => accessor.get(IStorageService));
		response = new DeferredPromise<string>();
		serializationStarted = new DeferredPromise<void>();
		serializeCalls = 0;
		layoutResponse = Promise.resolve();
		buffer = JSON.stringify({ version: 1, state: [{ id: 41 }, { id: 42 }, { id: 43 }] });
		layout = JSON.stringify({ tabs: [{ isActive: true, terminals: [41, 42, 43].map(terminal => ({ terminal, relativeSize: 1 / 3 })) }] });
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
			setTerminalLayoutInfo: async () => layoutResponse,
			getTerminalLayoutInfo: async () => undefined,
			serializeTerminalState: async () => { serializeCalls++; await serializationStarted.complete(); return response.p; },
		});
		backend = store.add(instantiationService.createInstance(RemoteTerminalBackend, 'test-remote', channel));
	});

	function assertRecoveryRecords(): void {
		deepStrictEqual({
			buffer: storage.get(TerminalStorageKeys.TerminalBufferState, StorageScope.WORKSPACE),
			layout: storage.get(TerminalStorageKeys.TerminalLayoutInfo, StorageScope.WORKSPACE),
		}, { buffer, layout }, 'the previous coherent recovery records must remain available');
	}

	test('retains the recovery records until restored processes are attached', async () => {
		await backend.getTerminalLayoutInfo();
		assertRecoveryRecords();
	});

	test('cancels persistence waiting for readiness without a late RPC', async () => {
		await backend.getTerminalLayoutInfo();
		const cancellation = store.add(new CancellationTokenSource());
		const saving = backend.persistTerminalState(cancellation.token);
		cancellation.cancel();
		await saving;
		backend.setReady();
		await Promise.resolve();
		assertRecoveryRecords();
		deepStrictEqual(serializeCalls, 0);
	});

	test('ignores a serialization response arriving after cancellation', async () => {
		await backend.getTerminalLayoutInfo();
		backend.setReady();
		const cancellation = store.add(new CancellationTokenSource());
		const saving = backend.persistTerminalState(cancellation.token);
		await serializationStarted.p;
		cancellation.cancel();
		await response.complete(JSON.stringify({ version: 1, state: [] }));
		await saving;
		assertRecoveryRecords();
		deepStrictEqual(serializeCalls, 1);
	});

	test('replaces retained records after readiness with the new snapshot and layout', async () => {
		await backend.getTerminalLayoutInfo();
		backend.setReady();
		const nextBuffer = JSON.stringify({ version: 1, state: [{ id: 51 }] });
		const nextLayout = { tabs: [{ isActive: true, activePersistentProcessId: 51, terminals: [{ terminal: 51, relativeSize: 1 }] }], background: [] };
		await response.complete(nextBuffer);
		await backend.persistTerminalState(undefined, nextLayout);
		deepStrictEqual({
			buffer: storage.get(TerminalStorageKeys.TerminalBufferState, StorageScope.WORKSPACE),
			layout: storage.get(TerminalStorageKeys.TerminalLayoutInfo, StorageScope.WORKSPACE),
		}, { buffer: nextBuffer, layout: JSON.stringify(nextLayout) });
	});

	test('cancellation during layout publication preserves both previous records', async () => {
		backend.setReady();
		const publishing = new DeferredPromise<void>();
		layoutResponse = publishing.p;
		const cancellation = store.add(new CancellationTokenSource());
		const nextBuffer = JSON.stringify({ version: 1, state: [{ id: 51 }] });
		await response.complete(nextBuffer);
		const saving = backend.persistTerminalState(cancellation.token, { tabs: [], background: [] });
		await serializationStarted.p;
		// Let the serialization continuation reach its next await before canceling.
		await Promise.resolve();
		await Promise.resolve();
		cancellation.cancel();
		await publishing.complete();
		await saving;
		assertRecoveryRecords();
	});
});
