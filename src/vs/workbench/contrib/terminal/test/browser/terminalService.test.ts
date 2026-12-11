/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { deepStrictEqual, fail, strictEqual } from 'assert';
import { DeferredPromise, timeout } from '../../../../../base/common/async.js';
import { Emitter } from '../../../../../base/common/event.js';
import { runWithFakedTimers } from '../../../../../base/test/common/timeTravelScheduler.js';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../../../base/test/common/utils.js';
import { TestConfigurationService } from '../../../../../platform/configuration/test/common/testConfigurationService.js';
import { IDialogService } from '../../../../../platform/dialogs/common/dialogs.js';
import { TestDialogService } from '../../../../../platform/dialogs/test/common/testDialogService.js';
import { TerminalLocation, TitleEventSource, type IShellLaunchConfig, type ITerminalBackend, type ITerminalsLayoutInfoById, type TerminalIcon } from '../../../../../platform/terminal/common/terminal.js';
import { URI } from '../../../../../base/common/uri.js';
import { ITerminalInstance, ITerminalInstanceService, ITerminalService } from '../../browser/terminal.js';
import { TerminalService } from '../../browser/terminalService.js';
import { TerminalGroup } from '../../browser/terminalGroup.js';
import { RemoteTerminalBackend } from '../../browser/remoteTerminalBackend.js';
import { TerminalStorageKeys } from '../../common/terminalStorageKeys.js';
import { ShutdownReason } from '../../../../services/lifecycle/common/lifecycle.js';
import { TERMINAL_CONFIG_SECTION } from '../../common/terminal.js';
import { IRemoteAgentService } from '../../../../services/remote/common/remoteAgentService.js';
import { workbenchInstantiationService } from '../../../../test/browser/workbenchTestServices.js';
import type { IConfigurationChangeEvent } from '../../../../../platform/configuration/common/configuration.js';
import { IContextKey } from '../../../../../platform/contextkey/common/contextkey.js';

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

	test('applies the default cwd only to visible local terminals', async () => {
		const home = URI.file('/home/user');
		terminalService.setPanelDefaultCwd(Promise.resolve(home));
		const resolveCwd = Reflect.get(terminalService, '_resolveCwd') as (shellLaunchConfig: IShellLaunchConfig, split: boolean, options: { location?: TerminalLocation; cwd?: URI } | undefined, useDefaultCwd: boolean) => Promise<void>;
		const panel = { location: TerminalLocation.Panel };
		const local: IShellLaunchConfig = {};
		const implicitPanel: IShellLaunchConfig = {};
		const editor: IShellLaunchConfig = {};
		const explicit: IShellLaunchConfig = {};
		const explicitCwd = URI.file('/explicit');
		const hidden: IShellLaunchConfig = { hideFromUser: true };
		const contributed: IShellLaunchConfig = {};
		const extension: IShellLaunchConfig = { extHostTerminalId: 'extension-terminal' };

		await resolveCwd.call(terminalService, local, false, panel, true);
		await resolveCwd.call(terminalService, implicitPanel, false, undefined, true);
		await resolveCwd.call(terminalService, editor, false, { location: TerminalLocation.Editor }, true);
		await resolveCwd.call(terminalService, explicit, false, { cwd: explicitCwd }, true);
		await resolveCwd.call(terminalService, hidden, false, panel, true);
		await resolveCwd.call(terminalService, contributed, false, panel, false);
		await resolveCwd.call(terminalService, extension, false, panel, true);

		deepStrictEqual({
			local: local.cwd,
			implicitPanel: implicitPanel.cwd,
			editor: editor.cwd,
			explicit: explicit.cwd,
			hidden: hidden.cwd,
			contributed: contributed.cwd,
			extension: extension.cwd,
		}, {
			local: home,
			implicitPanel: home,
			editor: undefined,
			explicit: explicitCwd,
			hidden: undefined,
			contributed: undefined,
			extension: undefined,
		});
	});

	test('does not apply the panel default cwd without local process support', async () => {
		terminalService.setPanelDefaultCwd(Promise.resolve(URI.file('/home/user')));
		(Reflect.get(terminalService, '_processSupportContextKey') as IContextKey<boolean>).set(false);
		const resolveCwd = Reflect.get(terminalService, '_resolveCwd') as (shellLaunchConfig: IShellLaunchConfig, split: boolean, options: { location: TerminalLocation }, useDefaultCwd: boolean) => Promise<void>;
		const local: IShellLaunchConfig = {};

		await resolveCwd.call(terminalService, local, false, { location: TerminalLocation.Panel }, true);

		strictEqual(local.cwd, undefined);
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
		for (const replyTime of [50, 5800]) {
			test(replyTime === 50 ? 'reopens the saved editor after a completed snapshot' : 'closes on time when the remote snapshot is unresponsive', () => runWithFakedTimers({}, async () => {
				await configurationService.setUserConfiguration(TERMINAL_CONFIG_SECTION, {
					enablePersistentSessions: true, persistentSessionReviveProcess: 'onExitAndWindowClose', confirmOnExit: 'never'
				});
				configurationService.onDidChangeConfigurationEmitter.fire({
					affectsConfiguration: () => true, affectedKeys: ['terminal.integrated.persistentSessionReviveProcess']
				} as unknown as IConfigurationChangeEvent);

				// The editor descriptor survives close. Only its PTY is attached; both panel
				// PTYs are still reattaching when the window asks for the remote snapshot.
				const editorDescriptor = { id: 24, title: 'editor-final Ω' };
				const tabs = [{ isActive: true, activePersistentProcessId: 22, terminals: [
					{ terminal: 22, relativeSize: 0.5 }, { terminal: 23, relativeSize: 0.5 }
				] }];
				const storage = new Map<string, string>();
				const backend = Object.assign(Object.create(RemoteTerminalBackend.prototype), {
					remoteAuthority: 'test-remote',
					_ptys: new Map([[editorDescriptor.id, { id: editorDescriptor.id }]]),
					_storageService: { store: (key: string, value: string) => storage.set(key, value) },
					_remoteTerminalChannel: {
						setTerminalLayoutInfo: async () => {},
						serializeTerminalState: async (ids: number[]) => {
							await timeout(replyTime);
							return JSON.stringify({ version: 1, state: ids.map(id => ({ id })) });
						}
					}
				});
				Reflect.set(terminalService, '_primaryBackend', backend);
				Reflect.set(terminalService, '_terminalGroupService', { instances: [], groups: [{ getLayoutInfo: () => tabs[0] }] });
				Reflect.set(terminalService, '_terminalEditorService', { instances: [editorDescriptor] });
				const veto = await Reflect.get(terminalService, '_onBeforeShutdownAsync').call(terminalService, ShutdownReason.CLOSE);
				strictEqual(veto, false);

				// Only state durable when the window actually closes is visible on reopen.
				const atClose = new Map(storage);
				if (replyTime === 5800) {
					strictEqual(atClose.size, 0);
				}
				const revived = new Set<number>();
				const reopened: RemoteTerminalBackend = Object.assign(Object.create(RemoteTerminalBackend.prototype), {
					_storageService: { get: (key: string) => atClose.get(key), remove: (key: string) => atClose.delete(key) },
					_getWorkspaceId: () => 'test-remote',
					_remoteTerminalChannel: {
						reviveTerminalProcesses: async (_workspace: string, state: { id: number }[]) => {
							for (const process of state) {
								revived.add(process.id);
							}
						},
						setTerminalLayoutInfo: async () => {},
						getTerminalLayoutInfo: async () => undefined
					}
				});
				await reopened.getTerminalLayoutInfo();
				await timeout(replyTime); // Settle any late reply from the closed window.
				strictEqual(revived.has(editorDescriptor.id), replyTime === 50);
				if (replyTime === 5800) {
					strictEqual(storage.size, 0, 'a late snapshot must not write after shutdown');
				}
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

		test('should update pty host icon metadata for every terminal in the debounce window', () => runWithFakedTimers({}, async () => {
			const first = createTerminalInstance({ persistentProcessId: 13, icon: { id: 'book' }, color: 'ansiBlue' });
			const second = createTerminalInstance({ persistentProcessId: 14, icon: { id: 'terminal' }, color: 'ansiRed' });

			updateIcon(terminalService, first, true);
			updateIcon(terminalService, second, false);
			updateIcon(terminalService, first, false);
			await timeout(500);

			deepStrictEqual(backend.iconUpdates, [
				{ id: 13, userInitiated: true, icon: { id: 'book' }, color: 'ansiBlue' },
				{ id: 14, userInitiated: false, icon: { id: 'terminal' }, color: 'ansiRed' },
			]);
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
	iconUpdates: { id: number; userInitiated: boolean; icon: TerminalIcon; color?: string }[] = [];

	async updateTitle(_id: number, title: string, _titleSource: TitleEventSource): Promise<void> {
		this.titleUpdateCount++;
		this.lastTitle = title;
	}

	async updateIcon(id: number, userInitiated: boolean, icon: TerminalIcon, color?: string): Promise<void> {
		this.iconUpdateCount++;
		this.lastIconUserInitiated = userInitiated;
		this.iconUpdates.push({ id, userInitiated, icon, color });
	}
}

function createTerminalInstance(options?: { customPtyImplementation?: boolean; persistentProcessId?: number; icon?: TerminalIcon; color?: string }): ITerminalInstance {
	return {
		persistentProcessId: options?.persistentProcessId ?? 13,
		title: 'terminal title',
		titleSource: TitleEventSource.Process,
		staticTitle: undefined,
		icon: options?.icon ?? { id: 'remote' },
		color: options?.color,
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
