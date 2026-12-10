/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { deepStrictEqual, fail, strictEqual } from 'assert';
import { DeferredPromise, timeout } from '../../../../../base/common/async.js';
import { Emitter, Event } from '../../../../../base/common/event.js';
import { upcastPartial } from '../../../../../base/test/common/mock.js';
import { runWithFakedTimers } from '../../../../../base/test/common/timeTravelScheduler.js';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../../../base/test/common/utils.js';
import { TestConfigurationService } from '../../../../../platform/configuration/test/common/testConfigurationService.js';
import { IDialogService } from '../../../../../platform/dialogs/common/dialogs.js';
import { TestDialogService } from '../../../../../platform/dialogs/test/common/testDialogService.js';
import { TerminalLocation, TitleEventSource, type ITerminalBackend, type ITerminalsLayoutInfo, type ITerminalsLayoutInfoById, type TerminalIcon } from '../../../../../platform/terminal/common/terminal.js';
import { ITerminalGroupService, ITerminalInstance, ITerminalInstanceService, ITerminalService, TerminalConnectionState, type ITerminalGroup } from '../../browser/terminal.js';
import { TerminalService } from '../../browser/terminalService.js';
import { ITerminalProfileService, TERMINAL_CONFIG_SECTION } from '../../common/terminal.js';
import { URI } from '../../../../../base/common/uri.js';
import { TerminalGroup } from '../../browser/terminalGroup.js';
import { RemoteTerminalBackend } from '../../browser/remoteTerminalBackend.js';
import { TerminalStorageKeys } from '../../common/terminalStorageKeys.js';
import { ShutdownReason } from '../../../../services/lifecycle/common/lifecycle.js';
import { IRemoteAgentService } from '../../../../services/remote/common/remoteAgentService.js';
import { IWorkbenchEnvironmentService } from '../../../../services/environment/common/environmentService.js';
import { TestEnvironmentService, TestTerminalGroupService, workbenchInstantiationService } from '../../../../test/browser/workbenchTestServices.js';
import type { IConfigurationChangeEvent } from '../../../../../platform/configuration/common/configuration.js';

suite('Workbench - TerminalService', () => {
	const store = ensureNoDisposablesAreLeakedInTestSuite();

	let terminalService: TerminalService;
	let configurationService: TestConfigurationService;
	let dialogService: TestDialogService;
	let instantiationService: ReturnType<typeof workbenchInstantiationService>;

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

		terminalService = store.add(instantiationService.createInstance(TerminalService));
		instantiationService.stub(ITerminalService, terminalService);
	});

	test('restored editor resize cannot replace saved remote layout before reconnect completes', () => runWithFakedTimers({}, async () => {
		const layoutRead = new DeferredPromise<ITerminalsLayoutInfo | undefined>();
		const dimensionsChanged = store.add(new Emitter<void>());
		const disposed = store.add(new Emitter<ITerminalInstance>());
		const instanceCreated = store.add(new Emitter<ITerminalInstance>());
		const savedLayouts: (ITerminalsLayoutInfoById | undefined)[] = [];
		const backend = upcastPartial<ITerminalBackend>({
			onDidRequestDetach: Event.None,
			getTerminalLayoutInfo: () => layoutRead.p,
			reduceConnectionGraceTime: async () => { },
			setTerminalLayoutInfo: async layout => { savedLayouts.push(layout); }
		});
		const remoteEnvironment = Object.create(TestEnvironmentService) as IWorkbenchEnvironmentService;
		Object.defineProperty(remoteEnvironment, 'remoteAuthority', { value: 'test-remote' });
		instantiationService.stub(IWorkbenchEnvironmentService, remoteEnvironment);
		instantiationService.stub(ITerminalInstanceService, 'getBackend', async () => backend);
		instantiationService.stub(ITerminalInstanceService, 'onDidCreateInstance', instanceCreated.event);
		instantiationService.stub(ITerminalProfileService, 'refreshAvailableProfiles', () => { });
		const reconnectingService = store.add(instantiationService.createInstance(TerminalService));
		reconnectingService.registerProcessSupport(true);
		const editor = upcastPartial<ITerminalInstance>({
			onDimensionsChanged: dimensionsChanged.event,
			onDidFocus: Event.None,
			onRequestAddInstanceToGroup: Event.None,
			onDidChangeShellType: Event.None,
			onDisposed: disposed.event,
			capabilities: upcastPartial<ITerminalInstance['capabilities']>({ onDidAddCapability: Event.None, has: () => false })
		});
		instanceCreated.fire(editor);
		dimensionsChanged.fire();
		await timeout(500);
		strictEqual(reconnectingService.connectionState, TerminalConnectionState.Connecting);
		deepStrictEqual(savedLayouts, []);

		layoutRead.complete(undefined);
		await reconnectingService.whenConnected;
		const group = upcastPartial<ITerminalGroup>({
			getLayoutInfo: () => ({ isActive: true, activePersistentProcessId: 2, terminals: [{ terminal: 1, relativeSize: 0.4 }, { terminal: 2, relativeSize: 0.6 }] })
		});
		const groupService = instantiationService.get(ITerminalGroupService) as TestTerminalGroupService;
		groupService.groups = [group];
		groupService.activeGroup = group;
		await timeout(500);
		deepStrictEqual(savedLayouts, [{ tabs: [group.getLayoutInfo(true)], background: [] }]);
		groupService.groups = [];
		groupService.activeGroup = undefined;
		dimensionsChanged.fire();
		await timeout(500);
		deepStrictEqual(savedLayouts, [
			{ tabs: [group.getLayoutInfo(true)], background: [] },
			{ tabs: [], background: [] }
		]);
		disposed.fire(editor);
	}));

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

	suite('remote panel close during terminal reattachment', () => {
		for (const scenario of ['attached', 'both pending', 'one pending', 'one closed', 'both closed'] as const) {
			test(`persists the current split with ${scenario} on close`, () => runWithFakedTimers({}, async () => {
				await configurationService.setUserConfiguration(TERMINAL_CONFIG_SECTION, {
					enablePersistentSessions: true,
					persistentSessionReviveProcess: 'onExitAndWindowClose',
					confirmOnExit: 'never'
				});
				configurationService.onDidChangeConfigurationEmitter.fire({
					affectsConfiguration: () => true,
					affectedKeys: ['terminal.integrated.persistentSessionReviveProcess']
				} as unknown as IConfigurationChangeEvent);

				const panelIds = [7, 8];
				const instances = panelIds.map(id => ({
					instanceId: id,
					shellLaunchConfig: { attachPersistentProcess: { id } },
					persistentProcessId: undefined as number | undefined,
					shouldPersist: true
				}));
				const group = Object.create(TerminalGroup.prototype) as TerminalGroup;
				Object.assign(group, {
					_terminalInstances: instances,
					_activeInstanceIndex: 1,
					_splitPaneContainer: { getPaneSize: () => 50 }
				});
				const originalSplit = { isActive: true, activePersistentProcessId: 8, terminals: [
					{ terminal: 7, relativeSize: 0.5 }, { terminal: 8, relativeSize: 0.5 }
				] };
				let savedTabs: ITerminalsLayoutInfoById['tabs'] = [originalSplit];
				let serializedIds: number[] | undefined;
				const finishAttach = panelIds.map(() => new DeferredPromise<void>());
				const storage = new Map<string, string>();
				const backend = Object.create(RemoteTerminalBackend.prototype) as RemoteTerminalBackend;
				Object.assign(backend, {
					_ptys: new Map(),
					_instantiationService: { createInstance: (_type: unknown, id: number) => ({ id }) },
					_storageService: {
						store: (key: string, value: string) => storage.set(key, value),
						get: (key: string) => storage.get(key),
						remove: (key: string) => storage.delete(key)
					},
					_remoteTerminalChannel: {
						attachToProcess: (id: number) => finishAttach[panelIds.indexOf(id)].p,
						setTerminalLayoutInfo: async (layout: ITerminalsLayoutInfoById) => { savedTabs = layout.tabs; },
						serializeTerminalState: async (ids: number[]) => {
							serializedIds = ids;
							return JSON.stringify({ version: 1, state: ids.map(id => ({ id })) });
						}
					}
				});
				Reflect.set(terminalService, '_primaryBackend', backend);
				Reflect.set(terminalService, '_environmentService', { remoteAuthority: 'test' });
				Reflect.set(terminalService, '_terminalGroupService', {
					instances, groups: [group], activeGroup: group
				});
				const attachments = instances.map(async (instance, index) => {
					const pty = await backend.attachToProcess(panelIds[index]);
					instance.persistentProcessId = pty?.id;
				});
				if (scenario === 'attached' || scenario === 'one pending') {
					await finishAttach[0].complete();
					await attachments[0];
				}
				if (scenario === 'attached') {
					await finishAttach[1].complete();
					await attachments[1];
				}
				const closed = scenario === 'one closed' ? 1 : scenario === 'both closed' ? 2 : 0;
				instances.splice(0, closed);
				Reflect.set(group, '_activeInstanceIndex', instances.length - 1);
				const expected = {
					...originalSplit,
					activePersistentProcessId: closed === 2 ? undefined : 8,
					terminals: originalSplit.terminals.slice(closed).map(pane => ({ ...pane, relativeSize: 1 / instances.length }))
				};
				Reflect.get(terminalService, '_saveState').call(terminalService);
				await timeout(501);
				deepStrictEqual(savedTabs, [expected]);
				const close = Reflect.get(terminalService, '_onBeforeShutdownAsync').call(terminalService, ShutdownReason.CLOSE);
				strictEqual(await close, false);
				deepStrictEqual(savedTabs, [expected]);
				if (closed < 2) {
					deepStrictEqual(serializedIds?.toSorted((a, b) => a - b), panelIds.slice(closed));
					let revivedIds: number[] | undefined;
					let restoredLayout: ITerminalsLayoutInfoById | undefined;
					const reopened: RemoteTerminalBackend = Object.assign(Object.create(RemoteTerminalBackend.prototype), {
						_storageService: Reflect.get(backend, '_storageService'),
						_getWorkspaceId: () => 'test-remote',
						_remoteTerminalChannel: {
							reviveTerminalProcesses: async (_workspace: string, state: { id: number }[]) => {
								revivedIds = state.map(process => process.id);
							},
							setTerminalLayoutInfo: async (layout: ITerminalsLayoutInfoById) => { restoredLayout = layout; },
							getTerminalLayoutInfo: async () => restoredLayout
						}
					});
					strictEqual(storage.has(TerminalStorageKeys.TerminalBufferState), true);
					await reopened.getTerminalLayoutInfo();
					deepStrictEqual(restoredLayout?.tabs, [expected]);
					deepStrictEqual(revivedIds?.toSorted((a, b) => a - b), panelIds.slice(closed));
				}
				await Promise.all(finishAttach.filter(reply => !reply.isSettled).map(reply => reply.complete()));
				await Promise.all(attachments);
			}));
		}
	});

	suite('remote close with a delayed terminal snapshot', () => {
		const scenarios = [
			{ name: 'restores all four terminals after a prompt remote reply', remoteAuthority: 'test-remote', replyDelay: 50, closeDelay: 50 },
			{ name: 'restores all four terminals after a slow remote reply', remoteAuthority: 'test-remote', replyDelay: 2500, closeDelay: 2500 },
			{ name: 'closes after five seconds with a stalled remote reply', remoteAuthority: 'test-remote', replyDelay: 5800, closeDelay: 5000, timesOut: true },
			{ name: 'closes after two seconds with a stalled local reply', remoteAuthority: undefined, replyDelay: 2500, closeDelay: 2000, timesOut: true }
		];
		for (const { name, remoteAuthority, replyDelay, closeDelay, timesOut } of scenarios) {
			test(name, () => runWithFakedTimers({}, async () => {
				await configurationService.setUserConfiguration(TERMINAL_CONFIG_SECTION, {
					enablePersistentSessions: true, persistentSessionReviveProcess: 'onExitAndWindowClose', confirmOnExit: 'never'
				});
				configurationService.onDidChangeConfigurationEmitter.fire({
					affectsConfiguration: () => true, affectedKeys: ['terminal.integrated.persistentSessionReviveProcess']
				} as unknown as IConfigurationChangeEvent);

				const panel = [{ id: 5, title: 'panel-A' }, { id: 6, title: 'panel-B' }];
				const editors = [{ id: 7, title: 'moved-twice 日本語' }, { id: 8, title: 'fresh B 🧪' }];
				const terminals = [...panel, ...editors];
				const storage = new Map<string, string>();
				let hostSnapshot: number[] = [];
				const backend = Object.assign(Object.create(RemoteTerminalBackend.prototype), {
					remoteAuthority,
					_ptys: new Map(terminals.map(pty => [pty.id, pty])),
					_storageService: { store: (key: string, value: string) => storage.set(key, value) },
					_remoteTerminalChannel: {
						setTerminalLayoutInfo: async () => {},
						serializeTerminalState: async (ids: number[]) => {
							hostSnapshot = [...ids];
							const serialized = JSON.stringify({ version: 1, state: terminals.filter(t => ids.includes(t.id)) });
							// The host has already serialized the PTYs. Delay only the reply.
							await timeout(replyDelay);
							return serialized;
						}
					}
				});
				Reflect.set(terminalService, '_primaryBackend', backend);
				Reflect.set(terminalService, '_terminalEditorService', { instances: editors });
				Reflect.set(terminalService, '_terminalGroupService', {
					instances: panel,
					groups: [{ getLayoutInfo: () => ({
						isActive: true, activePersistentProcessId: 6,
						terminals: [{ terminal: 5, relativeSize: 0.12 }, { terminal: 6, relativeSize: 0.88 }]
					}) }]
				});

				const close = Reflect.get(terminalService, '_onBeforeShutdownAsync');
				const closeStarted = Date.now();
				strictEqual(await close.call(terminalService, ShutdownReason.CLOSE), false);
				const elapsed = Date.now() - closeStarted;
				deepStrictEqual(hostSnapshot.sort((a, b) => a - b), [5, 6, 7, 8], 'host received all four PTY IDs');

				const atClose = new Map(storage);
				const revived: typeof terminals = [];
				const reopened: RemoteTerminalBackend = Object.assign(Object.create(RemoteTerminalBackend.prototype), {
					_storageService: { get: (key: string) => atClose.get(key), remove: (key: string) => atClose.delete(key) },
					_getWorkspaceId: () => 'test-remote',
					_remoteTerminalChannel: {
						reviveTerminalProcesses: async (_workspace: string, state: typeof terminals) => { revived.push(...state); },
						setTerminalLayoutInfo: async () => {},
						getTerminalLayoutInfo: async () => undefined
					}
				});
				await reopened.getTerminalLayoutInfo();
				await timeout(replyDelay);
				deepStrictEqual(revived, timesOut ? [] : terminals, 'reopen should use only the snapshot available at close');
				strictEqual(elapsed, closeDelay);
				if (timesOut) {
					strictEqual(storage.size, 0, 'a late snapshot must not write after shutdown');
				}
			}));
		}
	});

	suite('persistent title and icon updates', () => {
		let backend: TestPersistentTerminalBackend;

		setup(() => {
			backend = new TestPersistentTerminalBackend();
			(terminalService as unknown as { _primaryBackend: Partial<ITerminalBackend> })._primaryBackend = backend;
		});

		test('should not update pty host metadata for custom pty terminals', () => runWithFakedTimers({}, async () => {
			const instance = createTerminalInstance({ customPtyImplementation: true });

			updateTitle(terminalService, instance);
			updateIcon(terminalService, instance, false);
			await timeout(500);

			strictEqual(backend.titleUpdateCount, 0);
			strictEqual(backend.iconUpdateCount, 0);
		}));

		test('should update pty host metadata for regular pty terminals', () => runWithFakedTimers({}, async () => {
			const instance = createTerminalInstance();

			updateTitle(terminalService, instance);
			updateIcon(terminalService, instance, true);
			await timeout(500);

			strictEqual(backend.titleUpdateCount, 1);
			strictEqual(backend.iconUpdateCount, 1);
			strictEqual(backend.lastTitle, 'terminal title');
			strictEqual(backend.lastIconUserInitiated, true);
		}));
	});
});

async function setConfirmOnKill(configurationService: TestConfigurationService, value: 'never' | 'always' | 'panel' | 'editor') {
	await configurationService.setUserConfiguration(TERMINAL_CONFIG_SECTION, { confirmOnKill: value });
	configurationService.onDidChangeConfigurationEmitter.fire({
		affectsConfiguration: () => true,
		affectedKeys: ['terminal.integrated.confirmOnKill']
	} as unknown as IConfigurationChangeEvent);
}

class TestPersistentTerminalBackend implements Partial<ITerminalBackend> {
	titleUpdateCount = 0;
	iconUpdateCount = 0;
	lastTitle: string | undefined;
	lastIconUserInitiated: boolean | undefined;

	async updateTitle(_id: number, title: string, _titleSource: TitleEventSource): Promise<void> {
		this.titleUpdateCount++;
		this.lastTitle = title;
	}

	async updateIcon(_id: number, userInitiated: boolean, _icon: TerminalIcon, _color?: string): Promise<void> {
		this.iconUpdateCount++;
		this.lastIconUserInitiated = userInitiated;
	}
}

function createTerminalInstance(options?: { customPtyImplementation?: boolean }): ITerminalInstance {
	return {
		persistentProcessId: 13,
		title: 'terminal title',
		titleSource: TitleEventSource.Process,
		staticTitle: undefined,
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
