/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import assert from 'assert';
import { DeferredPromise } from '../../../../../base/common/async.js';
import { mockObject } from '../../../../../base/test/common/mock.js';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../../../base/test/common/utils.js';
import { IInstantiationService } from '../../../../../platform/instantiation/common/instantiation.js';
import { InMemoryStorageService, StorageScope, StorageTarget } from '../../../../../platform/storage/common/storage.js';
import { ITerminalBackend } from '../../../../../platform/terminal/common/terminal.js';
import { ITerminalInstanceService } from '../../browser/terminal.js';
import { TerminalStorageKeys } from '../../common/terminalStorageKeys.js';
import { LocalTerminalBackendContribution } from '../../electron-browser/localTerminalBackend.js';

suite('Local terminal layout consumption', () => {

	const disposables = ensureNoDisposablesAreLeakedInTestSuite();

	test('an older revival request must not remove a newer persisted layout', async () => {
		// Capture the private implementation through its public contribution's
		// factory boundary, without constructing native services or registering
		// another backend globally. Production sources remain unchanged.
		const stop = new Error('captured backend constructor');
		let prototype: ITerminalBackend | undefined;
		const factory = mockObject<IInstantiationService>()({
			_serviceBrand: undefined,
			createInstance: (ctor: object): never => {
				assert.ok('prototype' in ctor);
				prototype = ctor.prototype as ITerminalBackend;
				throw stop;
			}
		});
		assert.throws(() => new LocalTerminalBackendContribution(factory, {} as ITerminalInstanceService), error => error === stop);
		assert.ok(prototype);
		const storage = disposables.add(new InMemoryStorageService());
		const oldLayout = { workspaceId: 'layout-test', tabs: [], background: [] };
		const newLayout = { tabs: [{ isActive: true, activePersistentProcessId: 7, terminals: [{ relativeSize: 1, terminal: 7 }] }], background: [] };
		storage.store(TerminalStorageKeys.TerminalLayoutInfo, JSON.stringify(oldLayout), StorageScope.WORKSPACE, StorageTarget.MACHINE);
		const oldRequestEntered = new DeferredPromise<void>();
		const finishOldRequest = new DeferredPromise<void>();
		let requests = 0;
		const diagnosticEvents: { message: string; args: readonly unknown[] }[] = [];
		const backend = Object.assign(Object.create(prototype) as ITerminalBackend, {
			_layoutDiagnosticSequence: 0,
			_storageService: storage,
			_getWorkspaceId: () => 'layout-test',
			_deserializeTerminalState: () => [{ shellLaunchConfig: {}, processLaunchConfig: { env: {} } }],
			_historyService: { getLastActiveWorkspaceRoot: () => undefined },
			_terminalProfileResolverService: { getEnvironment: async () => ({}) },
			_configurationResolverService: {},
			_resolveEnvironmentForRevive: async () => ({}),
			_logService: {
				info: (message: string, ...args: unknown[]) => diagnosticEvents.push({ message, args }),
				warn: (message: string) => { throw new Error(message); }
			},
			_localPtyService: {
				reviveTerminalProcesses: async () => undefined,
				getTerminalLayoutInfo: async () => undefined,
				setTerminalLayoutInfo: async () => {
					if (++requests === 1) {
						await oldRequestEntered.complete();
						await finishOldRequest.p;
					}
				}
			}
		});
		const revival = backend.getTerminalLayoutInfo();
		await oldRequestEntered.p;
		await backend.setTerminalLayoutInfo(newLayout);
		await finishOldRequest.complete();
		await revival;
		assert.deepStrictEqual(
			JSON.parse(storage.get(TerminalStorageKeys.TerminalLayoutInfo, StorageScope.WORKSPACE) ?? 'null'),
			{ workspaceId: 'layout-test', ...newLayout },
			JSON.stringify(diagnosticEvents)
		);
	});
});
