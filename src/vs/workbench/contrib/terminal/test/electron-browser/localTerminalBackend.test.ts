/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { deepStrictEqual } from 'assert';
import { DeferredPromise, timeout } from '../../../../../base/common/async.js';
import { Event } from '../../../../../base/common/event.js';
import { upcastPartial } from '../../../../../base/test/common/mock.js';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../../../base/test/common/utils.js';
import { TestInstantiationService } from '../../../../../platform/instantiation/test/common/instantiationServiceMock.js';
import { NullLogService } from '../../../../../platform/log/common/log.js';
import { IStorageService, StorageScope, StorageTarget } from '../../../../../platform/storage/common/storage.js';
import { IConfigurationService } from '../../../../../platform/configuration/common/configuration.js';
import { TestConfigurationService } from '../../../../../platform/configuration/test/common/testConfigurationService.js';
import { ExtensionIdentifier, type IExtensionDescription } from '../../../../../platform/extensions/common/extensions.js';
import { IProductService } from '../../../../../platform/product/common/productService.js';
import { EnvironmentVariableMutatorType, type ISerializableEnvironmentVariableCollections } from '../../../../../platform/terminal/common/environmentVariable.js';
import { ILocalPtyService, ITerminalChildProcess, ITerminalLogService, type IPtyHostAttachTarget, type ISerializedTerminalState } from '../../../../../platform/terminal/common/terminal.js';
import type { ISetTerminalLayoutInfoArgs } from '../../../../../platform/terminal/common/terminalProcess.js';
import { IWorkspaceContextService } from '../../../../../platform/workspace/common/workspace.js';
import { IExtensionService } from '../../../../services/extensions/common/extensions.js';
import { IConfigurationResolverService } from '../../../../services/configurationResolver/common/configurationResolver.js';
import { IHistoryService } from '../../../../services/history/common/history.js';
import { IEnvironmentVariableService } from '../../common/environmentVariable.js';
import { EnvironmentVariableService } from '../../common/environmentVariableService.js';
import { ITerminalProfileResolverService } from '../../common/terminal.js';
import { TerminalStorageKeys } from '../../common/terminalStorageKeys.js';
import { TestContextService, TestHistoryService, TestStorageService } from '../../../../test/common/workbenchTestServices.js';
import { LocalPty } from '../../electron-browser/localPty.js';
import type { ISetTerminalLayoutInfoArgs } from '../../../../../platform/terminal/common/terminalProcess.js';
import { TerminalGroup } from '../../browser/terminalGroup.js';
import { TerminalService } from '../../browser/terminalService.js';
import { ShutdownReason } from '../../../../services/lifecycle/common/lifecycle.js';
import { LocalTerminalBackend } from '../../electron-browser/localTerminalBackend.js';

class RecordingLogService extends NullLogService {
	readonly warnings: { message: string; args: unknown[] }[] = [];

	override warn(message: string, ...args: unknown[]): void {
		this.warnings.push({ message, args });
	}
}

suite('LocalTerminalBackend', () => {
	const store = ensureNoDisposablesAreLeakedInTestSuite();

	function stubSnapshotBackend(setTerminalLayoutInfo: () => Promise<void>, calls: string[]): LocalTerminalBackend {
		const backend = Object.assign(Object.create(LocalTerminalBackend.prototype), {
			_layoutWriteGeneration: 0,
			_getWorkspaceId: () => 'workspace',
			_ptys: new Map(),
			_storageService: store.add(new TestStorageService()),
		});
		Object.defineProperty(backend, '_proxy', { value: {
			setTerminalLayoutInfo,
			serializeTerminalState: async () => { calls.push('buffers'); return ''; }
		} });
		return backend;
	}

	test('attachToRevivedProcess prefers a matching current process over a retained revival mapping', async () => {
		const livePids = new Map([[1, 101], [2, 202], [3, 303], [6, 606]]);
		const revivedIds = new Map([[7, 1], [2, 2], [8, 5], [6, 1]]);
		const attachRequests: [id: number, pid: number | undefined][] = [];

		const instantiationService = store.add(new TestInstantiationService());
		instantiationService.stub(IWorkspaceContextService, new TestContextService());
		instantiationService.stub(ITerminalLogService, new NullLogService());
		instantiationService.stub(IStorageService, store.add(new TestStorageService()));
		instantiationService.stub(ILocalPtyService, upcastPartial<ILocalPtyService>({
			onPtyHostExit: Event.None,
			onPtyHostStart: Event.None,
			onPtyHostUnresponsive: Event.None,
			onPtyHostResponsive: Event.None,
			onPtyHostRequestResolveVariables: Event.None,
			getRevivedPtyNewId: async (_workspaceId: string, id: number) => revivedIds.get(id),
			attachToProcess: async (id: number, pid?: number) => {
				attachRequests.push([id, pid]);
				const livePid = livePids.get(id);
				if (livePid === undefined) {
					throw new Error(`Could not find pty ${id} on pty host`);
				}
				if (pid !== undefined && pid !== livePid) {
					throw new Error(`Pty ${id} has pid ${livePid}, expected ${pid}`);
				}
			}
		}));
		const backend = store.add(instantiationService.createInstance(LocalTerminalBackend));
		// Treat the pty host as connected so requests go to the local pty service stub
		const connected = new DeferredPromise<void>();
		await connected.complete();
		Reflect.set(backend, '_directProxyClientEventually', connected);

		async function attach(attachToProcess: () => Promise<ITerminalChildProcess | undefined>) {
			attachRequests.length = 0;
			const pty = await attachToProcess();
			if (pty instanceof LocalPty) {
				store.add(pty);
			}
			return { attachedId: pty?.id, isRevived: pty?.isRevived, requests: [...attachRequests] };
		}

		deepStrictEqual({
			revivedWithNewId: await attach(() => backend.attachToRevivedProcess(7, 7007)),
			revivedWithSameId: await attach(() => backend.attachToRevivedProcess(2, 2002)),
			revivedButMissing: await attach(() => backend.attachToRevivedProcess(8, 8008)),
			originalWithSavedPid: await attach(() => backend.attachToRevivedProcess(3, 303)),
			currentIdCollidesWithRevivalMapping: await attach(() => backend.attachToRevivedProcess(6, 606)),
			currentIdHasOtherPid: await attach(() => backend.attachToRevivedProcess(6, 6006)),
			currentIdHasUnknownSavedPid: await attach(() => backend.attachToRevivedProcess(6, 0)),
			originalWithOtherPid: await attach(() => backend.attachToRevivedProcess(3, 9009)),
			originalWithUnknownPid: await attach(() => backend.attachToRevivedProcess(3, 0)),
			originalWithNegativePid: await attach(() => backend.attachToRevivedProcess(3, -1)),
			originalMissing: await attach(() => backend.attachToRevivedProcess(4, 404)),
			attachById: await attach(() => backend.attachToProcess(3)),
		}, {
			revivedWithNewId: { attachedId: 1, isRevived: true, requests: [[7, 7007], [1, undefined]] },
			revivedWithSameId: { attachedId: 2, isRevived: true, requests: [[2, 2002], [2, undefined]] },
			revivedButMissing: { attachedId: undefined, isRevived: undefined, requests: [[8, 8008], [5, undefined]] },
			originalWithSavedPid: { attachedId: 3, isRevived: false, requests: [[3, 303]] },
			currentIdCollidesWithRevivalMapping: { attachedId: 6, isRevived: false, requests: [[6, 606]] },
			currentIdHasOtherPid: { attachedId: 1, isRevived: true, requests: [[6, 6006], [1, undefined]] },
			currentIdHasUnknownSavedPid: { attachedId: 1, isRevived: true, requests: [[1, undefined]] },
			originalWithOtherPid: { attachedId: undefined, isRevived: undefined, requests: [[3, 9009]] },
			originalWithUnknownPid: { attachedId: 3, isRevived: false, requests: [[3, undefined]] },
			originalWithNegativePid: { attachedId: 3, isRevived: false, requests: [[3, undefined]] },
			originalMissing: { attachedId: undefined, isRevived: undefined, requests: [[4, 404]] },
			attachById: { attachedId: 3, isRevived: false, requests: [[3, undefined]] },
		});
	});

	test('revival refreshes the environment and marks the saved layout for the pty host', async () => {
		let revivedState: ISerializedTerminalState[] | undefined;
		let restoredLayout: ISetTerminalLayoutInfoArgs | undefined;
		const instantiationService = store.add(new TestInstantiationService());
		const storageService = store.add(new TestStorageService());
		const logService = new RecordingLogService();
		const registeredExtensions: readonly IExtensionDescription[] = [
			upcastPartial<IExtensionDescription>({
				identifier: new ExtensionIdentifier('foreign.extension')
			})
		];
		instantiationService.stub(IWorkspaceContextService, new TestContextService());
		instantiationService.stub(ITerminalLogService, logService);
		instantiationService.stub(IStorageService, storageService);
		instantiationService.stub(IExtensionService, upcastPartial<IExtensionService>({
			whenInstalledExtensionsRegistered: async () => true,
			onDidChangeExtensions: Event.None,
			extensions: registeredExtensions
		}));
		instantiationService.stub(IConfigurationService, new TestConfigurationService());
		instantiationService.stub(IConfigurationResolverService, upcastPartial<IConfigurationResolverService>({
			resolveWithEnvironment: async (_environment, _folder, value) => value
		}));
		instantiationService.stub(IHistoryService, new TestHistoryService());
		instantiationService.stub(IProductService, upcastPartial<IProductService>({ version: 'test' }));
		instantiationService.stub(ITerminalProfileResolverService, upcastPartial<ITerminalProfileResolverService>({
			getEnvironment: async () => ({ PATH: '/base/bin' })
		}));
		const environmentVariableService = store.add(instantiationService.createInstance(EnvironmentVariableService));
		const foreignCollection = {
			remoteAuthority: 'ssh-remote+foreign-host',
			map: new Map([
				['foreign-path', { variable: 'PATH', value: '/foreign/bin:', type: EnvironmentVariableMutatorType.Prepend }],
				['shared-value', { variable: 'SHARED_VALUE', value: 'available', type: EnvironmentVariableMutatorType.Replace }]
			])
		};
		environmentVariableService.set('foreign.extension', { ...foreignCollection, persistent: false });
		instantiationService.stub(IEnvironmentVariableService, environmentVariableService);
		instantiationService.stub(ILocalPtyService, upcastPartial<ILocalPtyService>({
			onPtyHostExit: Event.None,
			onPtyHostStart: Event.None,
			onPtyHostUnresponsive: Event.None,
			onPtyHostResponsive: Event.None,
			onPtyHostRequestResolveVariables: Event.None,
			getEnvironment: async () => ({ PATH: '/base/bin' }),
			reviveTerminalProcesses: async (_workspaceId, state) => {
				revivedState = state;
			},
			setTerminalLayoutInfo: async args => { restoredLayout = args; },
			getTerminalLayoutInfo: async () => undefined
		}));

		const staleOptions: ISerializableEnvironmentVariableCollections = [[
			'foreign.extension',
			[['foreign-path', { variable: 'PATH', value: '/foreign/bin:', type: EnvironmentVariableMutatorType.Prepend }]],
			[]
		]];
		storageService.store(TerminalStorageKeys.TerminalBufferState, JSON.stringify({
			version: 1,
			state: [{
				id: 1,
				shellLaunchConfig: {},
				processLaunchConfig: {
					env: { PATH: '/stale/bin:/foreign/bin' },
					executableEnv: {},
					options: {
						shellIntegration: { enabled: false, suggestEnabled: false, nonce: '' },
						windowsUseConptyDll: false,
						environmentVariableCollections: staleOptions,
						isScreenReaderOptimized: false
					}
				}
			}]
		}), StorageScope.WORKSPACE, StorageTarget.MACHINE);
		storageService.store(TerminalStorageKeys.TerminalLayoutInfo, JSON.stringify({ workspaceId: 'workspace', tabs: [{ isActive: true, activePersistentProcessId: 1, terminals: [{ terminal: 1, relativeSize: 1 }] }], background: [] }), StorageScope.WORKSPACE, StorageTarget.MACHINE);

		const backend = store.add(instantiationService.createInstance(LocalTerminalBackend));
		await backend.getTerminalLayoutInfo();
		deepStrictEqual({
			revivedStateLength: revivedState?.length,
			restoredLayout,
			warnings: logService.warnings
		}, {
			revivedStateLength: 1,
			restoredLayout: { workspaceId: 'workspace', tabs: [{ isActive: true, activePersistentProcessId: 1, terminals: [{ terminal: 1, relativeSize: 1 }] }], background: [], isRevived: true },
			warnings: []
		});
		if (!revivedState) {
			throw new Error('Expected persisted terminal state to be revived');
		}

		deepStrictEqual({
			env: {
				PATH: revivedState[0].processLaunchConfig.env.PATH,
				SHARED_VALUE: revivedState[0].processLaunchConfig.env.SHARED_VALUE
			},
			collections: revivedState[0].processLaunchConfig.options.environmentVariableCollections
		}, {
			env: { PATH: '/base/bin', SHARED_VALUE: 'available' },
			collections: [[
				'foreign.extension',
				[['shared-value', { variable: 'SHARED_VALUE', value: 'available', type: EnvironmentVariableMutatorType.Replace }]],
				[]
			]]
		});
	});
	test('durable hidden panel close saves current sparse layout before buffers across two remapped revivals', async () => {
		const instantiationService = store.add(new TestInstantiationService());
		const storageService = store.add(new TestStorageService());
		const logService = new RecordingLogService();
		instantiationService.stub(IWorkspaceContextService, new TestContextService());
		instantiationService.stub(ITerminalLogService, logService);
		instantiationService.stub(IStorageService, storageService);
		instantiationService.stub(IExtensionService, upcastPartial<IExtensionService>({
			whenInstalledExtensionsRegistered: async () => true, onDidChangeExtensions: Event.None, extensions: []
		}));
		instantiationService.stub(IConfigurationService, new TestConfigurationService());
		instantiationService.stub(IConfigurationResolverService, upcastPartial<IConfigurationResolverService>({
			resolveWithEnvironment: async (_environment, _folder, value) => value
		}));
		instantiationService.stub(IHistoryService, new TestHistoryService());
		instantiationService.stub(IProductService, upcastPartial<IProductService>({ version: 'test' }));
		instantiationService.stub(ITerminalProfileResolverService, upcastPartial<ITerminalProfileResolverService>({ getEnvironment: async () => ({ PATH: '/base/bin' }) }));
		instantiationService.stub(IEnvironmentVariableService, store.add(instantiationService.createInstance(EnvironmentVariableService)));
		const generations = [[31, 7, 44, 12, 90, 3, 6], [104, 31, 208, 59, 402, 17, 88], [203, 104, 9, 507, 63, 801, 94]];
		const names = ['panel-a', 'panel-b', 'panel-c', 'panel-d', 'panel-e', 'panel-f', 'editor'];
		const makeState = (ids: number[]) => JSON.stringify({ version: 1, state: ids.map((id, i) => ({
			id, shellLaunchConfig: { name: names[i] }, processLaunchConfig: { env: {}, executableEnv: {}, options: {
				shellIntegration: { enabled: false, suggestEnabled: false, nonce: '' }, windowsUseConptyDll: false, isScreenReaderOptimized: false
			} }
		})) });
		const makeLayout = (ids: number[]) => ({ tabs: [
			{ isActive: false, activePersistentProcessId: ids[1], terminals: [{ terminal: ids[0], relativeSize: 0.3 }, { terminal: ids[1], relativeSize: 0.7 }] },
			{ isActive: false, activePersistentProcessId: ids[2], terminals: [{ terminal: ids[2], relativeSize: 1 }] },
			{ isActive: true, activePersistentProcessId: ids[4], terminals: [{ terminal: ids[3], relativeSize: 0.2 }, { terminal: ids[4], relativeSize: 0.5 }, { terminal: ids[5], relativeSize: 0.3 }] }
		], background: [] });
		let generation = 0;
		let hostLayout: ISetTerminalLayoutInfoArgs | undefined;
		const received: unknown[] = [];
		const expandedInventories: unknown[] = [];
		const revived: string[][] = [];
		const saved: unknown[] = [];
		instantiationService.stub(ILocalPtyService, upcastPartial<ILocalPtyService>({
			onPtyHostExit: Event.None, onPtyHostStart: Event.None, onPtyHostUnresponsive: Event.None, onPtyHostResponsive: Event.None, onPtyHostRequestResolveVariables: Event.None,
			getEnvironment: async () => ({ PATH: '/base/bin' }),
			reviveTerminalProcesses: async (_workspace, state) => {
				deepStrictEqual(state.map(s => s.id), generations[generation]);
				revived.push(state.map(s => s.shellLaunchConfig.name!));
			},
			setTerminalLayoutInfo: async layout => { hostLayout = structuredClone(layout); },
			getTerminalLayoutInfo: async () => {
				received.push(structuredClone(hostLayout));
				if (!hostLayout) { return undefined; }
				// Baseline PTY expansion consumes historical keys, remaps split IDs and
				// filters missing entries; activePersistentProcessId remains historical.
				const mapping = new Map(generations[generation].map((id, i) => [id, generations[generation + 1][i]]));
				return { tabs: hostLayout.tabs.map(tab => ({ ...tab, terminals: tab.terminals.filter(t => mapping.has(t.terminal)).map(t => ({ ...t, terminal: upcastPartial<IPtyHostAttachTarget>({ id: mapping.get(t.terminal)!, title: names[generations[generation].indexOf(t.terminal)] }) })) })), background: [] };
			},
			serializeTerminalState: async ids => {
				deepStrictEqual(ids, generations[generation + 1]);
				saved.push(structuredClone(hostLayout));
				return makeState(ids);
			}
		}));
		const workspaceId = new TestContextService().getWorkspace().id;
		storageService.store(TerminalStorageKeys.TerminalBufferState, makeState(generations[0]), StorageScope.WORKSPACE, StorageTarget.MACHINE);
		storageService.store(TerminalStorageKeys.TerminalLayoutInfo, JSON.stringify({ workspaceId, ...makeLayout(generations[0]) }), StorageScope.WORKSPACE, StorageTarget.MACHINE);
		for (; generation < 2; generation++) {
			hostLayout = undefined;
			const backend = store.add(instantiationService.createInstance(LocalTerminalBackend));
			const expanded = await backend.getTerminalLayoutInfo();
			expandedInventories.push(expanded?.tabs.map(tab => tab.terminals.map(t => ({ id: t.terminal?.id, name: t.terminal?.title, relativeSize: t.relativeSize }))));
			const current = generations[generation + 1];
			Reflect.set(backend, '_ptys', new Map(current.map(id => [id, upcastPartial<LocalPty>({ id })])));
			// Exercise the real workbench close-save method with modeled attached groups.
			// No panel reveal, resize or debounced mutation occurs between restore and close.
			const workbench = Object.create(TerminalService.prototype);
			const layout = makeLayout(current);
			const groups = layout.tabs.map(tab => ({ getLayoutInfo: () => tab }));
			Object.defineProperty(workbench, 'instances', { value: current.map(id => ({ persistentProcessId: id })) });
			Object.assign(workbench, {
				_primaryBackend: backend, _terminalGroupService: { groups, activeGroup: groups[2] },
				_backgroundedTerminalInstances: [], _terminalConfigurationService: { config: { enablePersistentSessions: true, confirmOnExit: 'never' } },
				_shouldReviveProcesses: () => true, _logService: logService
			});
			deepStrictEqual(await workbench._onBeforeShutdownAsync(ShutdownReason.CLOSE), false);
			deepStrictEqual(JSON.parse(storageService.get(TerminalStorageKeys.TerminalBufferState, StorageScope.WORKSPACE)!).state.map((s: { id: number }) => s.id), current);
			deepStrictEqual(JSON.parse(storageService.get(TerminalStorageKeys.TerminalLayoutInfo, StorageScope.WORKSPACE)!), { workspaceId, ...layout });
		}
		deepStrictEqual(revived, [names, names]);
		deepStrictEqual(logService.warnings, []);
		deepStrictEqual(saved, generations.slice(1).map(ids => ({ workspaceId, ...makeLayout(ids) })), 'close must write coherent current layout before serializing each buffer generation');
		deepStrictEqual(expandedInventories, generations.slice(1).map(ids => makeLayout(ids).tabs.map(tab => tab.terminals.map(t => ({ id: t.terminal, name: names[ids.indexOf(t.terminal)], relativeSize: t.relativeSize })))), 'functional remap must preserve all six named panel members through both host handoffs');
		deepStrictEqual(received, generations.slice(0, 2).map(ids => ({ workspaceId, ...makeLayout(ids) })), 'both hidden reopens retain six named panel members, order, active IDs and proportions; editor stays separate');
	});

	test('durable panel snapshot uses current group filtering and preserves empty disabled and reload neighbors', async () => {
		const calls: unknown[] = [];
		const backend = { setTerminalLayoutInfo: async (layout: unknown) => { calls.push(layout); }, persistTerminalState: async () => { calls.push('buffers'); } };
		const workbench = Object.create(TerminalService.prototype);
		const group = Object.create(TerminalGroup.prototype);
		const live = { persistentProcessId: 104, shouldPersist: true };
		// A disposed terminal has been removed from the group's attached inventory;
		// undefined persistent IDs and nonpersistent instances are filtered by the real group.
		Object.defineProperty(group, 'terminalInstances', { value: [live, { persistentProcessId: undefined, shouldPersist: true }, { persistentProcessId: 99, shouldPersist: false }] });
		Object.defineProperty(group, 'activeInstance', { value: live });
		Reflect.set(group, '_splitPaneContainer', { getPaneSize: () => 100 });
		Object.defineProperty(workbench, 'instances', { value: [live] });
		const config = { enablePersistentSessions: true, confirmOnExit: 'never', persistentSessionReviveProcess: 'onExitAndWindowClose' };
		const groupService = { groups: [group], activeGroup: group };
		Object.assign(workbench, {
			_environmentService: { remoteAuthority: undefined },
			_primaryBackend: backend, _terminalGroupService: groupService, _backgroundedTerminalInstances: [], _terminalConfigurationService: { config }, _logService: new NullLogService()
		});
		// Visible mutation and close share the exact synchronous snapshot owner.
		await workbench._saveStateNow();
		deepStrictEqual(calls.splice(0), [{ tabs: [{ isActive: true, activePersistentProcessId: 104, terminals: [{ terminal: 104, relativeSize: 1 }] }], background: [] }]);
		groupService.groups = [];
		await workbench._saveStateNow();
		deepStrictEqual(calls.splice(0), [{ tabs: [], background: [] }], 'intentional empty layout must replace stale panel IDs');
		config.enablePersistentSessions = false;
		await workbench._saveStateNow();
		deepStrictEqual(calls, []);
		deepStrictEqual(await workbench._onBeforeShutdownAsync(ShutdownReason.CLOSE), false);
		deepStrictEqual(calls, [], 'disabled persistence saves neither layout nor buffers');
		config.enablePersistentSessions = true;
		Reflect.set(workbench, '_isShuttingDown', false);
		deepStrictEqual(await workbench._onBeforeShutdownAsync(ShutdownReason.RELOAD), false);
		deepStrictEqual(calls, [], 'reload keeps the existing live process path without revival buffer serialization');
	});

	test('durable close awaits layout storage before buffer serialization', async () => {
		const layoutStored = new DeferredPromise<void>();
		const calls: string[] = [];
		const workbench = Object.create(TerminalService.prototype);
		Object.defineProperty(workbench, 'instances', { value: [{}] });
		Object.assign(workbench, {
			_primaryBackend: stubSnapshotBackend(async () => { calls.push('layout'); await layoutStored.p; calls.push('layout-stored'); }, calls),
			_terminalGroupService: { groups: [] }, _backgroundedTerminalInstances: [],
			_terminalConfigurationService: { config: { enablePersistentSessions: true, confirmOnExit: 'never' } },
			_shouldReviveProcesses: () => true, _logService: new NullLogService()
		});
		const closing = workbench._onBeforeShutdownAsync(ShutdownReason.CLOSE);
		await timeout(0);
		deepStrictEqual(calls, ['layout']);
		await layoutStored.complete();
		deepStrictEqual(await closing, false);
		deepStrictEqual(calls, ['layout', 'layout-stored', 'buffers']);
	});

	test('durable snapshot rejection skips incoherent buffers and preserves confirmation veto', async () => {
		const calls: string[] = [];
		const logService = new RecordingLogService();
		const workbench = Object.create(TerminalService.prototype);
		Object.defineProperty(workbench, 'instances', { value: [{}] });
		Object.defineProperty(workbench, 'foregroundInstances', { value: [{}] });
		Object.assign(workbench, {
			_primaryBackend: stubSnapshotBackend(async () => { calls.push('layout'); throw new Error('layout write rejected'); }, calls),
			_terminalGroupService: { groups: [] }, _backgroundedTerminalInstances: [],
			_terminalConfigurationService: { config: { enablePersistentSessions: true, confirmOnExit: 'always' } },
			_shouldReviveProcesses: () => true, _onBeforeShutdownConfirmation: async () => { calls.push('confirmation'); return true; }, _logService: logService
		});
		deepStrictEqual(await workbench._onBeforeShutdownAsync(ShutdownReason.CLOSE), true, 'a layout rejection must not bypass the user veto');
		deepStrictEqual(calls, ['layout', 'confirmation'], 'failed layout snapshots must not serialize a new unmatched buffer generation');
		deepStrictEqual(logService.warnings.length, 1);
		deepStrictEqual(logService.warnings[0].message, 'Could not persist terminal state before shutdown');
		deepStrictEqual(Reflect.get(workbench, '_isShuttingDown'), undefined);
	});

	test('durable deadline forbids late buffer serialization after shutdown or a veto', async () => {
		for (const veto of [false, true]) {
			const layoutAck = new DeferredPromise<void>();
			const calls: string[] = [];
			const workbench = Object.create(TerminalService.prototype);
			Object.defineProperty(workbench, 'instances', { value: [{}] });
			Object.defineProperty(workbench, 'foregroundInstances', { value: [{}] });
			Object.assign(workbench, {
				_primaryBackend: stubSnapshotBackend(async () => { calls.push('layout'); await layoutAck.p; }, calls),
				_terminalGroupService: { groups: [], instances: [] }, _backgroundedTerminalInstances: [],
				_terminalConfigurationService: { config: { enablePersistentSessions: true, confirmOnExit: 'always' } },
				_shouldReviveProcesses: () => true, _onBeforeShutdownConfirmation: async () => veto, _logService: new NullLogService()
			});
			const closing = workbench._onBeforeShutdownAsync(ShutdownReason.CLOSE);
			deepStrictEqual(await closing, veto);
			if (!veto) {
				workbench._onWillShutdown({ reason: ShutdownReason.CLOSE });
			}
			await layoutAck.complete();
			await timeout(0);
			deepStrictEqual(calls, ['layout'], 'an expired snapshot acknowledgment must not start fresh buffer capture, even if the user kept the window open');
		}
	});

});
