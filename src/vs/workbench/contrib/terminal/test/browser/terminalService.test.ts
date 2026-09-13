/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { deepStrictEqual, fail, strictEqual } from 'assert';
import { DeferredPromise, timeout } from '../../../../../base/common/async.js';
import { CancellationToken } from '../../../../../base/common/cancellation.js';
import { Emitter, Event } from '../../../../../base/common/event.js';
import { mock } from '../../../../../base/test/common/mock.js';
import { runWithFakedTimers } from '../../../../../base/test/common/timeTravelScheduler.js';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../../../base/test/common/utils.js';
import { TestConfigurationService } from '../../../../../platform/configuration/test/common/testConfigurationService.js';
import { IDialogService } from '../../../../../platform/dialogs/common/dialogs.js';
import { TestDialogService } from '../../../../../platform/dialogs/test/common/testDialogService.js';
import { TerminalLocation, TitleEventSource, type ITerminalBackend, type ITerminalsLayoutInfo, type ITerminalsLayoutInfoById, type TerminalIcon } from '../../../../../platform/terminal/common/terminal.js';
import { ITerminalInstance, ITerminalInstanceService, ITerminalService } from '../../browser/terminal.js';
import { TerminalService } from '../../browser/terminalService.js';
import { ITerminalProfileService, TERMINAL_CONFIG_SECTION } from '../../common/terminal.js';
import { IRemoteAgentService } from '../../../../services/remote/common/remoteAgentService.js';
import { workbenchInstantiationService } from '../../../../test/browser/workbenchTestServices.js';
import { IDidEnterWorkspaceEvent, IWorkspaceEditingService } from '../../../../services/workspaces/common/workspaceEditing.js';
import { IStorageService, StorageScope } from '../../../../../platform/storage/common/storage.js';
import { TerminalStorageKeys } from '../../common/terminalStorageKeys.js';
import { ConfigurationTarget, type IConfigurationChangeEvent } from '../../../../../platform/configuration/common/configuration.js';
import { ILifecycleService, ShutdownReason } from '../../../../services/lifecycle/common/lifecycle.js';
import { TestLifecycleService } from '../../../../test/common/workbenchTestServices.js';

suite('Workbench - TerminalService', () => {
	const store = ensureNoDisposablesAreLeakedInTestSuite();

	let terminalService: TerminalService;
	let configurationService: TestConfigurationService;
	let dialogService: TestDialogService;
	let instantiationService: ReturnType<typeof workbenchInstantiationService>;
	let didEnterWorkspaceEmitter: Emitter<IDidEnterWorkspaceEvent>;

	setup(async () => {
		dialogService = new TestDialogService();
		configurationService = new TestConfigurationService({
			files: {},
			terminal: {
				integrated: {
					confirmOnKill: 'never',
					enablePersistentSessions: true
				}
			}
		});

		instantiationService = workbenchInstantiationService({
			configurationService: () => configurationService,
		}, store);
		instantiationService.stub(IDialogService, dialogService);
		instantiationService.stub(ITerminalInstanceService, 'getBackend', undefined);
		instantiationService.stub(ITerminalInstanceService, 'getRegisteredBackends', []);
		instantiationService.stub(IRemoteAgentService, 'getConnection', null);
		didEnterWorkspaceEmitter = store.add(new Emitter<IDidEnterWorkspaceEvent>());
		instantiationService.stub(IWorkspaceEditingService, {
			onDidEnterWorkspace: didEnterWorkspaceEmitter.event,
		} as IWorkspaceEditingService);

		terminalService = store.add(instantiationService.createInstance(TerminalService));
		instantiationService.stub(ITerminalService, terminalService);
		// TerminalService registers its editor stylesheet on the next turn. Let
		// that registration complete so suite disposal owns it deterministically.
		await timeout(0);
	});

	test('a deliberately non-persistent ordinary terminal does not suppress another terminal layout', async () => {
		await terminalService.whenConnected;
		const instances = [
			{ ...createTerminalInstance(), persistentProcessId: 41, shouldPersist: false },
			{ ...createTerminalInstance(), persistentProcessId: 42, shouldPersist: true },
		];
		const group = { getLayoutInfo: () => ({ isActive: true, terminals: [{ terminal: 42, relativeSize: 1 }] }) };
		Reflect.set(terminalService, '_terminalGroupService', { instances, groups: [group], activeGroup: group });
		const layouts: ITerminalsLayoutInfoById[] = [];
		Reflect.set(terminalService, '_primaryBackend', {
			setTerminalLayoutInfo: async layout => { if (layout) { layouts.push(layout); } },
		} satisfies Partial<ITerminalBackend>);
		await runWithFakedTimers({}, async () => {
			Reflect.apply(Reflect.get(terminalService, '_saveState'), terminalService, []);
			await timeout(600);
		});
		deepStrictEqual(layouts.map(layout => layout.tabs.flatMap(tab => tab.terminals.map(item => item.terminal))), [[42]]);
	});

	test('persists terminal process state and topology after entering a saved workspace', async () => {
		let persistCount = 0;
		let layoutCount = 0;
		let layoutWorkspaceId: string | undefined;
		let stagedLayoutRemovalCount = 0;
		const storageService = Reflect.get(terminalService, '_storageService') as IStorageService;
		const originalRemove = storageService.remove.bind(storageService);
		Reflect.set(storageService, 'remove', (key: string, scope: StorageScope) => {
			if (key === TerminalStorageKeys.TerminalLayoutInfo && scope === StorageScope.WORKSPACE) {
				stagedLayoutRemovalCount++;
			}
			return originalRemove(key, scope);
		});
		Reflect.set(terminalService, '_primaryBackend', {
			persistTerminalState: async () => { persistCount++; },
			setTerminalLayoutInfo: async (_layout, workspaceId) => { layoutCount++; layoutWorkspaceId = workspaceId; },
		} satisfies Partial<ITerminalBackend>);

		let joined: Promise<void> | undefined;
		didEnterWorkspaceEmitter.fire({
			oldWorkspace: { id: 'old' },
			newWorkspace: { id: 'new' },
			join: promise => { joined = promise; },
		} as IDidEnterWorkspaceEvent);

		strictEqual(joined !== undefined, true, 'terminal persistence must join workspace entry');
		await joined;
		strictEqual(persistCount, 1);
		strictEqual(layoutCount, 1);
		strictEqual(layoutWorkspaceId, 'new', 'topology must target the newly entered workspace');
		strictEqual(stagedLayoutRemovalCount, 1, 'the old cached topology must be invalidated before staging');
		strictEqual(
			storageService.get(TerminalStorageKeys.TerminalLayoutInfo, StorageScope.WORKSPACE) !== undefined,
			true,
			'terminal topology must be staged in the new workspace storage for remote revival'
		);
	});

	test('rewrites remote terminal layout after revived process ids change', async () => {
		let persistedLayout: ITerminalsLayoutInfoById | undefined;
		const backend = {
			getTerminalLayoutInfo: async () => ({
				tabs: [{
					isActive: true,
					activePersistentProcessId: 504,
					terminals: [{ relativeSize: 1, terminal: { id: 504, isOrphan: true } }]
				}],
				background: []
			}) as unknown as ITerminalsLayoutInfo,
			reduceConnectionGraceTime: async () => undefined,
			setTerminalLayoutInfo: async (layout: ITerminalsLayoutInfoById | undefined) => { persistedLayout = layout; },
		} satisfies Partial<ITerminalBackend>;
		Reflect.set(terminalService, '_environmentService', { remoteAuthority: 'ssh-remote+test' });
		instantiationService.stub(ITerminalInstanceService, 'getBackend', async () => backend as unknown as ITerminalBackend);
		Reflect.set(terminalService, '_primaryBackend', backend);
		Reflect.set(terminalService, '_terminalGroupService', {
			instances: [],
			groups: [{
				getLayoutInfo: () => ({
					isActive: true,
					activePersistentProcessId: 507,
					terminals: [{ relativeSize: 1, terminal: 507 }]
				})
			}],
			activeGroup: undefined,
		});
		Reflect.set(terminalService, '_recreateTerminalGroups', async () => []);
		Reflect.set(terminalService, '_attachProcessLayoutListeners', () => undefined);

		await runWithFakedTimers({}, async () => {
			await Reflect.apply(Reflect.get(terminalService, '_reconnectToRemoteTerminals'), terminalService, []);
		});

		strictEqual(persistedLayout?.tabs[0].terminals[0].terminal, 507,
			'the durable remote layout must be rewritten with the revived process id');
	});

	for (const attachmentDelay of [1, 3000]) {
		test(`closing during panel attachment retains all revivable processes (${attachmentDelay}ms attachment)`, async () => {
			await configurationService.setUserConfiguration(TERMINAL_CONFIG_SECTION, {
				enablePersistentSessions: true,
				persistentSessionReviveProcess: 'onExitAndWindowClose',
			});
			configurationService.onDidChangeConfigurationEmitter.fire({
				source: ConfigurationTarget.USER,
				change: { keys: ['terminal.integrated.persistentSessionReviveProcess'], overrides: [] },
				affectsConfiguration: () => true,
				affectedKeys: new Set(['terminal.integrated.persistentSessionReviveProcess'])
			});
			const processReady = new DeferredPromise<void>();
			const expected = [41, 42, 43];
			let attached = false;
			let persisted = [...expected];
			let persistenceCalls = 0;
			const instances = expected.map(id => ({
				...createTerminalInstance(),
				instanceId: id,
				get persistentProcessId() { return attached ? id : undefined; },
				onIconChanged: Event.None,
				processReady: processReady.p,
				shellLaunchConfig: { attachPersistentProcess: { id, pid: id + 1000 } },
			} as ITerminalInstance));
			Reflect.set(terminalService, '_terminalGroupService', { instances, groups: [] });
			Reflect.set(terminalService, '_primaryBackend', {
				whenReady: Promise.resolve(),
				// A real remote backend only adds each PTY after its attach RPC returns.
				// GUI trace: shutdown serialized [] before attachToProcess completed.
				persistTerminalState: async () => { persistenceCalls++; persisted = attached ? [...expected] : []; },
			} satisfies Partial<ITerminalBackend>);
			const lifecycle = instantiationService.invokeFunction(accessor => accessor.get(ILifecycleService)) as TestLifecycleService;
			const vetoes: Promise<boolean>[] = [];
			await runWithFakedTimers({}, async () => {
				const attachment = timeout(attachmentDelay).then(async () => {
					attached = true;
					await processReady.complete();
				});
				lifecycle.fireBeforeShutdown({
					reason: ShutdownReason.CLOSE,
					veto: value => { vetoes.push(Promise.resolve(value)); },
					finalVeto: () => { throw new Error('unexpected final veto'); }
				});
				await Promise.all(vetoes);
				// A completion after the 2000ms shutdown deadline must not initiate a
				// late replacement snapshot after the window has committed to closing.
				await attachment;
			});
			deepStrictEqual({ persisted, persistenceCalls }, {
				persisted: expected,
				persistenceCalls: attachmentDelay < 2000 ? 1 : 0,
			}, 'shutdown must preserve the complete snapshot, including after a late attachment');
		});
	}

	test('shutdown after attachment saves matching process and layout identities', async () => {
		await terminalService.whenConnected;
		await configurationService.setUserConfiguration(TERMINAL_CONFIG_SECTION, {
			enablePersistentSessions: true,
			persistentSessionReviveProcess: 'onExitAndWindowClose',
		});
		configurationService.onDidChangeConfigurationEmitter.fire({
			source: ConfigurationTarget.USER,
			change: { keys: ['terminal.integrated.persistentSessionReviveProcess'], overrides: [] },
			affectsConfiguration: () => true,
			affectedKeys: new Set(['terminal.integrated.persistentSessionReviveProcess'])
		});
		// Windows trace: the first revive maps 5/6/7 to 8/9/10. Closing once
		// attachment finishes must not pair the new buffer with the old layout.
		let savedProcesses = [5, 6, 7];
		let savedLayout = [5, 6, 7];
		let layoutAtProcessSnapshot: number[] | undefined;
		let standaloneLayoutWrites = 0;
		const releaseLayoutPublication = new DeferredPromise<void>();
		const currentIds = [8, 9, 10];
		const instances = currentIds.map(id => ({
			...createTerminalInstance(),
			instanceId: id,
			persistentProcessId: id,
			processReady: Promise.resolve(),
			onIconChanged: Event.None,
			shellLaunchConfig: { attachPersistentProcess: { id, pid: id + 1000 } },
		} as ITerminalInstance));
		const group = { getLayoutInfo: () => ({ isActive: true, terminals: currentIds.map(terminal => ({ terminal, relativeSize: 1 / 3 })) }) };
		Reflect.set(terminalService, '_terminalGroupService', { instances, groups: [group], activeGroup: group });
		Reflect.set(terminalService, '_primaryBackend', {
			whenReady: Promise.resolve(),
			persistTerminalState: async (_token, layout) => {
				await releaseLayoutPublication.p;
				savedProcesses = [...currentIds];
				savedLayout = layout?.tabs.flatMap(tab => tab.terminals.map(item => item.terminal)) ?? [];
				layoutAtProcessSnapshot = [...savedLayout];
			},
			setTerminalLayoutInfo: async layout => {
				standaloneLayoutWrites++;
				await releaseLayoutPublication.p;
				savedLayout = layout?.tabs.flatMap(tab => tab.terminals.map(item => item.terminal)) ?? [];
			},
		} satisfies Partial<ITerminalBackend>);
		await runWithFakedTimers({}, async () => {
			const shutdown = Reflect.get(terminalService, '_onBeforeShutdownAsync') as (reason: ShutdownReason) => Promise<boolean>;
			const shutdownPromise = shutdown.call(terminalService, ShutdownReason.CLOSE);
			await timeout(0);
			releaseLayoutPublication.complete();
			await shutdownPromise;
		});
		deepStrictEqual({ savedProcesses, savedLayout, layoutAtProcessSnapshot, standaloneLayoutWrites }, {
			savedProcesses: currentIds,
			savedLayout: currentIds,
			layoutAtProcessSnapshot: currentIds,
			standaloneLayoutWrites: 0,
		});
	});

	test('terminal fixture supplies the icon event used by deferred editor styling', () => {
		const instance = createTerminalInstance();
		store.add(instance.onIconChanged(() => {}));
	});

	test('cancelled shutdown serialization preserves the previous complete recovery pair', async () => {
		await terminalService.whenConnected;
		await configurationService.setUserConfiguration(TERMINAL_CONFIG_SECTION, {
			enablePersistentSessions: true,
			persistentSessionReviveProcess: 'onExitAndWindowClose',
		});
		configurationService.onDidChangeConfigurationEmitter.fire({
			source: ConfigurationTarget.USER,
			change: { keys: ['terminal.integrated.persistentSessionReviveProcess'], overrides: [] },
			affectsConfiguration: () => true,
			affectedKeys: new Set(['terminal.integrated.persistentSessionReviveProcess'])
		});
		const oldIds = [5, 6, 7];
		const currentIds = [8, 9, 10];
		let savedProcesses = [...oldIds];
		let savedLayout = [...oldIds];
		let cancelled = false;
		const serializing = new DeferredPromise<void>();
		const releaseSerialization = new DeferredPromise<void>();
		const instances = currentIds.map(id => ({
			...createTerminalInstance(),
			persistentProcessId: id,
			processReady: Promise.resolve(),
			shellLaunchConfig: { attachPersistentProcess: { id, pid: id + 1000 } },
		} as ITerminalInstance));
		const group = { getLayoutInfo: () => ({ isActive: true, terminals: currentIds.map(terminal => ({ terminal, relativeSize: 1 / 3 })) }) };
		Reflect.set(terminalService, '_terminalGroupService', { instances, groups: [group], activeGroup: group });
		Reflect.set(terminalService, '_primaryBackend', {
			whenReady: Promise.resolve(),
			persistTerminalState: async (token: CancellationToken = CancellationToken.None, layout?: ITerminalsLayoutInfoById) => {
				await serializing.complete();
				await releaseSerialization.p;
				cancelled = token.isCancellationRequested;
				if (!cancelled) {
					savedProcesses = [...currentIds];
					if (layout) {
						savedLayout = layout.tabs.flatMap(tab => tab.terminals.map(item => item.terminal));
					}
				}
			},
			// Both real backends publish the client layout after this standalone
			// RPC, before a subsequent process serialization can be cancelled.
			setTerminalLayoutInfo: async layout => { savedLayout = layout?.tabs.flatMap(tab => tab.terminals.map(item => item.terminal)) ?? []; },
		} satisfies Partial<ITerminalBackend>);
		await runWithFakedTimers({}, async () => {
			const shutdown = Reflect.apply(Reflect.get(terminalService, '_onBeforeShutdownAsync'), terminalService, [ShutdownReason.CLOSE]) as Promise<boolean>;
			await serializing.p;
			await shutdown;
			await releaseSerialization.complete();
			await timeout(0);
		});
		deepStrictEqual({ savedProcesses, savedLayout, cancelled }, { savedProcesses: oldIds, savedLayout: oldIds, cancelled: true });
	});

	test('layout persistence does not publish an incompletely attached restored group', async () => {
		await configurationService.setUserConfiguration(TERMINAL_CONFIG_SECTION, { enablePersistentSessions: true });
		configurationService.onDidChangeConfigurationEmitter.fire({
			source: ConfigurationTarget.USER,
			change: { keys: ['terminal.integrated.enablePersistentSessions'], overrides: [] },
			affectsConfiguration: () => true,
			affectedKeys: new Set(['terminal.integrated.enablePersistentSessions'])
		});
		const instance = {
			...createTerminalInstance(),
			onIconChanged: Event.None,
			persistentProcessId: undefined,
			shellLaunchConfig: { attachPersistentProcess: { id: 41, pid: 1041 } },
		} as ITerminalInstance;
		const group = { getLayoutInfo: () => ({ isActive: true, terminals: [] }) };
		Reflect.set(terminalService, '_terminalGroupService', { instances: [instance], groups: [group], activeGroup: group });
		let layoutWrites = 0;
		Reflect.set(terminalService, '_primaryBackend', {
			setTerminalLayoutInfo: async () => { layoutWrites++; },
		} satisfies Partial<ITerminalBackend>);
		await runWithFakedTimers({}, async () => {
			const saveState = Reflect.get(terminalService, '_saveState') as () => void;
			saveState.call(terminalService);
			await timeout(600);
		});
		strictEqual(layoutWrites, 0, 'an empty group must not replace the recoverable restored layout');
	});

	test('shutdown during initialization does not publish backend readiness afterward', async () => {
		await terminalService.whenConnected;
		Reflect.set(terminalService, '_timerService', { setPerformanceMarks: () => {} });
		const requested = new DeferredPromise<void>();
		const performanceMarks = new DeferredPromise<[]>();
		let readyCalls = 0;
		const backend = {
			getPerformanceMarks: async () => { await requested.complete(); return performanceMarks.p; },
			setReady: () => { readyCalls++; },
		} satisfies Partial<ITerminalBackend>;
		instantiationService.stub(ITerminalInstanceService, 'getRegisteredBackends', [backend]);
		const initialize = Reflect.get(terminalService, '_initializePrimaryBackend') as () => Promise<void>;
		await initialize.call(terminalService);
		await requested.p;
		const lifecycle = instantiationService.invokeFunction(accessor => accessor.get(ILifecycleService)) as TestLifecycleService;
		lifecycle.fireShutdown();
		await performanceMarks.complete([]);
		await timeout(0);
		strictEqual(readyCalls, 0, 'an initialization continuation must not unblock persistence after shutdown');
	});

	for (const target of [TerminalLocation.Panel, TerminalLocation.Editor]) {
		test(`contributed profile returns and focuses its own instance in ${target}`, async () => {
			const instance = new class extends mock<ITerminalInstance>() {
				override readonly instanceId = 42;
				override readonly target = target;
			};
			const requestedIds: number[] = [];
			const focusedIds: number[] = [];
			Reflect.set(terminalService, '_terminalProfileService', {
				getContributedProfileProvider: () => ({ createContributedTerminalProfile: async () => 42 })
			} satisfies Partial<ITerminalProfileService>);
			terminalService.getInstanceFromId = id => { requestedIds.push(id); return id === 42 ? instance : undefined; };
			terminalService.focusInstance = async value => { focusedIds.push(value.instanceId); };
			const created = await terminalService.createContributedTerminalProfile('regression.extension', 'profile', { location: target });
			await timeout(0);
			deepStrictEqual({ createdId: created?.instanceId, requestedIds, focusedIds }, {
				createdId: 42, requestedIds: [42], focusedIds: [42]
			});
		});
	}

	test('cancelled contributed profile does not select a previous terminal', async () => {
		const focusedIds: number[] = [];
		Reflect.set(terminalService, '_terminalProfileService', {
			getContributedProfileProvider: () => ({ createContributedTerminalProfile: async () => undefined })
		} satisfies Partial<ITerminalProfileService>);
		terminalService.focusInstance = async value => { focusedIds.push(value.instanceId); };
		const created = await terminalService.createContributedTerminalProfile('regression.extension', 'profile', {});
		await timeout(0);
		deepStrictEqual({ created, focusedIds }, { created: undefined, focusedIds: [] });
	});

	suite('background terminals', () => {
		test('should remove disposed hidden terminals and their listeners', async () => {
			const disposalEmitters = Array.from({ length: 3 }, () => store.add(new Emitter<ITerminalInstance>()));
			const instances = disposalEmitters.map((emitter, index) => ({
				instanceId: index + 1,
				onDisposed: emitter.event,
			} satisfies Partial<ITerminalInstance> as unknown as ITerminalInstance));
			let instanceIndex = 0;
			instantiationService.stub(ITerminalInstanceService, 'convertProfileToShellLaunchConfig', () => ({ hideFromUser: true }));
			instantiationService.stub(ITerminalInstanceService, 'createInstance', () => instances[instanceIndex++]);
			terminalService.registerProcessSupport(true);

			const backgroundedTerminalDisposables = Reflect.get(terminalService, '_backgroundedTerminalDisposables') as { size: number };
			for (let i = 0; i < instances.length; i++) {
				const instance = await terminalService.createTerminal({
					config: { hideFromUser: true },
					skipContributedProfileCheck: true,
				});

				strictEqual(terminalService.instances.includes(instance), true);
				strictEqual(backgroundedTerminalDisposables.size, 1);
				strictEqual(disposalEmitters[i].hasListeners(), true);

				disposalEmitters[i].fire(instance);

				strictEqual(terminalService.instances.includes(instance), false);
				strictEqual(backgroundedTerminalDisposables.size, 0);
				strictEqual(disposalEmitters[i].hasListeners(), false);
			}
		});
	});

	suite('safeDisposeTerminal', () => {
		let onExitEmitter: Emitter<number | undefined>;

		setup(() => {
			onExitEmitter = store.add(new Emitter<number | undefined>());
		});

		test('should not show prompt when confirmOnKill is never', async () => {
			await setConfirmOnKill(configurationService, 'never');
			await terminalService.safeDisposeTerminal({
				target: TerminalLocation.Editor,
				hasChildProcesses: true,
				onExit: onExitEmitter.event,
				dispose: () => onExitEmitter.fire(undefined)
			} satisfies Partial<ITerminalInstance> as unknown as ITerminalInstance);
			await terminalService.safeDisposeTerminal({
				target: TerminalLocation.Panel,
				hasChildProcesses: true,
				onExit: onExitEmitter.event,
				dispose: () => onExitEmitter.fire(undefined)
			} satisfies Partial<ITerminalInstance> as unknown as ITerminalInstance);
		});
		test('should not show prompt when any terminal editor is closed (handled by editor itself)', async () => {
			await setConfirmOnKill(configurationService, 'editor');
			terminalService.safeDisposeTerminal({
				target: TerminalLocation.Editor,
				hasChildProcesses: true,
				onExit: onExitEmitter.event,
				dispose: () => onExitEmitter.fire(undefined)
			} satisfies Partial<ITerminalInstance> as unknown as ITerminalInstance);
			await setConfirmOnKill(configurationService, 'always');
			terminalService.safeDisposeTerminal({
				target: TerminalLocation.Editor,
				hasChildProcesses: true,
				onExit: onExitEmitter.event,
				dispose: () => onExitEmitter.fire(undefined)
			} satisfies Partial<ITerminalInstance> as unknown as ITerminalInstance);
		});
		test('should not show prompt when confirmOnKill is editor and panel terminal is closed', async () => {
			await setConfirmOnKill(configurationService, 'editor');
			terminalService.safeDisposeTerminal({
				target: TerminalLocation.Panel,
				hasChildProcesses: true,
				onExit: onExitEmitter.event,
				dispose: () => onExitEmitter.fire(undefined)
			} satisfies Partial<ITerminalInstance> as unknown as ITerminalInstance);
		});
		test('should show prompt when confirmOnKill is panel and panel terminal is closed', async () => {
			await setConfirmOnKill(configurationService, 'panel');
			// No child process cases
			dialogService.setConfirmResult({ confirmed: false });
			terminalService.safeDisposeTerminal({
				target: TerminalLocation.Panel,
				hasChildProcesses: false,
				onExit: onExitEmitter.event,
				dispose: () => onExitEmitter.fire(undefined)
			} satisfies Partial<ITerminalInstance> as unknown as ITerminalInstance);
			dialogService.setConfirmResult({ confirmed: true });
			terminalService.safeDisposeTerminal({
				target: TerminalLocation.Panel,
				hasChildProcesses: false,
				onExit: onExitEmitter.event,
				dispose: () => onExitEmitter.fire(undefined)
			} satisfies Partial<ITerminalInstance> as unknown as ITerminalInstance);
			// Child process cases
			dialogService.setConfirmResult({ confirmed: false });
			await terminalService.safeDisposeTerminal({
				target: TerminalLocation.Panel,
				hasChildProcesses: true,
				dispose: () => fail()
			} satisfies Partial<ITerminalInstance> as unknown as ITerminalInstance);
			dialogService.setConfirmResult({ confirmed: true });
			terminalService.safeDisposeTerminal({
				target: TerminalLocation.Panel,
				hasChildProcesses: true,
				onExit: onExitEmitter.event,
				dispose: () => onExitEmitter.fire(undefined)
			} satisfies Partial<ITerminalInstance> as unknown as ITerminalInstance);
		});
		test('should show prompt when confirmOnKill is always and panel terminal is closed', async () => {
			await setConfirmOnKill(configurationService, 'always');
			// No child process cases
			dialogService.setConfirmResult({ confirmed: false });
			terminalService.safeDisposeTerminal({
				target: TerminalLocation.Panel,
				hasChildProcesses: false,
				onExit: onExitEmitter.event,
				dispose: () => onExitEmitter.fire(undefined)
			} satisfies Partial<ITerminalInstance> as unknown as ITerminalInstance);
			dialogService.setConfirmResult({ confirmed: true });
			terminalService.safeDisposeTerminal({
				target: TerminalLocation.Panel,
				hasChildProcesses: false,
				onExit: onExitEmitter.event,
				dispose: () => onExitEmitter.fire(undefined)
			} satisfies Partial<ITerminalInstance> as unknown as ITerminalInstance);
			// Child process cases
			dialogService.setConfirmResult({ confirmed: false });
			await terminalService.safeDisposeTerminal({
				target: TerminalLocation.Panel,
				hasChildProcesses: true,
				dispose: () => fail()
			} satisfies Partial<ITerminalInstance> as unknown as ITerminalInstance);
			dialogService.setConfirmResult({ confirmed: true });
			terminalService.safeDisposeTerminal({
				target: TerminalLocation.Panel,
				hasChildProcesses: true,
				onExit: onExitEmitter.event,
				dispose: () => onExitEmitter.fire(undefined)
			} satisfies Partial<ITerminalInstance> as unknown as ITerminalInstance);
		});
	});

	suite('persistent title and icon updates', () => {
		let backend: TestPersistentTerminalBackend;

		setup(async () => {
			await terminalService.whenConnected;
			backend = new TestPersistentTerminalBackend();
			(terminalService as unknown as { _primaryBackend: Partial<ITerminalBackend> })._primaryBackend = backend;
		});

		test('shared backend supports deferred layout publication', async () => {
			await runWithFakedTimers({}, async () => {
				Reflect.apply(Reflect.get(terminalService, '_saveState'), terminalService, []);
				await timeout(600);
			});
			strictEqual(backend.layoutUpdateCount, 1);
		});

		test('should not update pty host metadata for custom pty terminals', async () => {
			const instance = createTerminalInstance({ customPtyImplementation: true });

			await runWithFakedTimers({}, async () => {
				updateTitle(terminalService, instance);
				updateIcon(terminalService, instance, false);
			});

			strictEqual(backend.titleUpdateCount, 0);
			strictEqual(backend.iconUpdateCount, 0);
		});

		test('should update pty host metadata for regular pty terminals', async () => {
			const instance = createTerminalInstance();

			await runWithFakedTimers({}, async () => {
				updateTitle(terminalService, instance);
				updateIcon(terminalService, instance, true);
			});

			strictEqual(backend.titleUpdateCount, 1);
			strictEqual(backend.iconUpdateCount, 1);
			strictEqual(backend.lastTitle, 'terminal title');
			strictEqual(backend.lastIconUserInitiated, true);
		});

		test('should persist revival state after an explicit title update', async () => {
			const instance = createTerminalInstance({ titleSource: TitleEventSource.Api });

			await runWithFakedTimers({}, async () => {
				updateTitle(terminalService, instance);
			});

			strictEqual(backend.titleUpdateCount, 1);
			strictEqual(backend.persistTerminalStateCount, 1);
		});

		test('should not let another terminal title event replace a pending explicit rename', async () => {
			const renamedInstance = createTerminalInstance({ id: 13, title: 'a', titleSource: TitleEventSource.Api });
			const competingInstance = createTerminalInstance({ id: 14, title: 'Check remote' });

			await runWithFakedTimers({}, async () => {
				updateTitle(terminalService, renamedInstance);
				updateTitle(terminalService, competingInstance);
			});

			strictEqual(backend.titleUpdates.get(13), 'a');
			strictEqual(backend.titleUpdates.get(14), 'Check remote');
		});
	});

	test('dragging a panel terminal to an editor durably removes only that panel instance', async () => {
		const backend = new TestPersistentTerminalBackend();
		(terminalService as unknown as { _primaryBackend: Partial<ITerminalBackend> })._primaryBackend = backend;
		const instance = createTerminalInstance();
		let removed = false;
		Reflect.set(terminalService, '_terminalGroupService', {
			instances: [],
			groups: [{ getLayoutInfo: () => ({ terminals: [{ terminal: 14 }] }) }],
			activeGroup: undefined,
			getGroupForInstance: () => ({ removeInstance: () => { removed = true; } })
		});

		await terminalService.detachFromTerminalViewForEditor(instance);
		strictEqual(removed, true);
		strictEqual(backend.persistTerminalStateCount, 1);
		strictEqual(backend.layoutUpdateCount, 1);
	});

	test('dragging a panel terminal durably publishes the editor after the panel handoff', async () => {
		const storageService = Reflect.get(terminalService, '_storageService') as IStorageService;
		const originalFlush = storageService.flush.bind(storageService);
		let flushCount = 0;
		Reflect.set(storageService, 'flush', async (...args: Parameters<IStorageService['flush']>) => {
			flushCount++;
			await originalFlush(...args);
		});
		const backend = new TestPersistentTerminalBackend();
		Reflect.set(terminalService, '_primaryBackend', backend);
		const instance = createTerminalInstance();
		Reflect.set(terminalService, '_terminalGroupService', {
			instances: [],
			groups: [{ getLayoutInfo: () => ({ terminals: [] }) }],
			activeGroup: undefined,
			getGroupForInstance: () => ({ removeInstance: () => undefined })
		});

		await terminalService.detachFromTerminalViewForEditor(instance);
		strictEqual(flushCount, 1, 'the removed panel topology must be flushed first');
		await terminalService.persistTerminalEditorState(instance);
		strictEqual(flushCount, 2, 'the visible editor topology must then be flushed before the drag completes');
	});

	test('starts persisting a changed terminal topology without a debounce window', () => {
		const backend = new TestPersistentTerminalBackend();
		(terminalService as unknown as { _primaryBackend: Partial<ITerminalBackend> })._primaryBackend = backend;
		const saveTopologyState = Reflect.get(terminalService, '_saveTopologyState') as () => void;

		saveTopologyState.call(terminalService);

		strictEqual(backend.persistTerminalStateCount, 1);
	});

	test('does not overwrite the terminal layout while remote shutdown persistence is pending', async () => {
		await configurationService.setUserConfiguration(TERMINAL_CONFIG_SECTION, {
			enablePersistentSessions: true,
			persistentSessionReviveProcess: 'onExitAndWindowClose',
		});
		configurationService.onDidChangeConfigurationEmitter.fire({
			affectsConfiguration: () => true,
			affectedKeys: ['terminal.integrated.persistentSessionReviveProcess']
		} as unknown as IConfigurationChangeEvent);
		const shutdownPersist = new DeferredPromise<void>();
		let persistCount = 0;
		let layoutUpdateCount = 0;
		Reflect.set(terminalService, '_primaryBackend', {
			whenReady: Promise.resolve(),
			persistTerminalState: () => ++persistCount === 1 ? shutdownPersist.p : Promise.resolve(),
			setTerminalLayoutInfo: async () => { layoutUpdateCount++; },
		} satisfies Partial<ITerminalBackend>);
		Reflect.set(terminalService, '_terminalGroupService', {
			instances: [createTerminalInstance()],
			groups: [{ getLayoutInfo: () => ({ terminals: [] }) }],
			activeGroup: undefined,
		});
		terminalService.setNativeDelegate({ getWindowCount: async () => 1 } as never);

		const shutdown = Reflect.apply(Reflect.get(terminalService, '_onBeforeShutdownAsync'), terminalService, [ShutdownReason.CLOSE]) as Promise<boolean>;
		await timeout(0);
		strictEqual(persistCount, 1, 'shutdown must be waiting for its process snapshot');

		Reflect.apply(Reflect.get(terminalService, '_saveTopologyState'), terminalService, []);
		await timeout(0);
		strictEqual(layoutUpdateCount, 0, 'instance disposal during shutdown must not replace the live topology with an empty layout');

		strictEqual(await shutdown, false);
	});
});

async function setConfirmOnKill(configurationService: TestConfigurationService, value: 'never' | 'always' | 'panel' | 'editor') {
	await configurationService.setUserConfiguration(TERMINAL_CONFIG_SECTION, { confirmOnKill: value });
	configurationService.onDidChangeConfigurationEmitter.fire({
		affectsConfiguration: () => true,
		affectedKeys: ['terminal.integrated.confirmOnKill']
	} as unknown as IConfigurationChangeEvent);
}

class TestPersistentTerminalBackend implements Pick<ITerminalBackend, 'updateTitle' | 'updateIcon' | 'setTerminalLayoutInfo' | 'persistTerminalState'> {
	titleUpdateCount = 0;
	iconUpdateCount = 0;
	persistTerminalStateCount = 0;
	layoutUpdateCount = 0;
	lastTitle: string | undefined;
	readonly titleUpdates = new Map<number, string>();
	lastIconUserInitiated: boolean | undefined;

	async updateTitle(id: number, title: string, _titleSource: TitleEventSource): Promise<void> {
		this.titleUpdateCount++;
		this.lastTitle = title;
		this.titleUpdates.set(id, title);
	}

	async updateIcon(_id: number, userInitiated: boolean, _icon: TerminalIcon, _color?: string): Promise<void> {
		this.iconUpdateCount++;
		this.lastIconUserInitiated = userInitiated;
	}

	async persistTerminalState(): Promise<void> {
		this.persistTerminalStateCount++;
	}

	async setTerminalLayoutInfo(): Promise<void> {
		this.layoutUpdateCount++;
	}
}

function createTerminalInstance(options?: { customPtyImplementation?: boolean; id?: number; title?: string; titleSource?: TitleEventSource }): ITerminalInstance {
	return {
		persistentProcessId: options?.id ?? 13,
		onDisposed: Event.None,
		onIconChanged: Event.None,
		title: options?.title ?? 'terminal title',
		titleSource: options?.titleSource ?? TitleEventSource.Process,
		staticTitle: options?.titleSource === TitleEventSource.Api ? (options?.title ?? 'terminal title') : undefined,
		icon: { id: 'remote' },
		color: undefined,
		isDisposed: false,
		shellLaunchConfig: options?.customPtyImplementation
			? { customPtyImplementation: () => { throw new Error('should not be called'); } }
			: {},
	} satisfies Partial<ITerminalInstance> as unknown as ITerminalInstance;
}

function updateTitle(terminalService: TerminalService, instance: ITerminalInstance): void {
	const fn = Reflect.get(terminalService, '_updateTitle') as (instance: ITerminalInstance) => void;
	fn.call(terminalService, instance);
}

function updateIcon(terminalService: TerminalService, instance: ITerminalInstance, userInitiated: boolean): void {
	const fn = Reflect.get(terminalService, '_updateIcon') as (instance: ITerminalInstance, userInitiated: boolean) => void;
	fn.call(terminalService, instance, userInitiated);
}
