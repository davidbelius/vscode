/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { deepStrictEqual, fail, strictEqual } from 'assert';
import { DeferredPromise, timeout } from '../../../../../base/common/async.js';
import { CancellationToken } from '../../../../../base/common/cancellation.js';
import { Emitter, Event } from '../../../../../base/common/event.js';
import { runWithFakedTimers } from '../../../../../base/test/common/timeTravelScheduler.js';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../../../base/test/common/utils.js';
import { ConfigurationTarget } from '../../../../../platform/configuration/common/configuration.js';
import { TestConfigurationService } from '../../../../../platform/configuration/test/common/testConfigurationService.js';
import { IDialogService } from '../../../../../platform/dialogs/common/dialogs.js';
import { TestDialogService } from '../../../../../platform/dialogs/test/common/testDialogService.js';
import { TerminalLocation, TitleEventSource, type ITerminalBackend, type ITerminalsLayoutInfoById, type TerminalIcon } from '../../../../../platform/terminal/common/terminal.js';
import { ITerminalInstance, ITerminalInstanceService, ITerminalService } from '../../browser/terminal.js';
import { TerminalService } from '../../browser/terminalService.js';
import { TERMINAL_CONFIG_SECTION } from '../../common/terminal.js';
import { IRemoteAgentService } from '../../../../services/remote/common/remoteAgentService.js';
import { ILifecycleService, ShutdownReason } from '../../../../services/lifecycle/common/lifecycle.js';
import { workbenchInstantiationService } from '../../../../test/browser/workbenchTestServices.js';
import { TestLifecycleService } from '../../../../test/common/workbenchTestServices.js';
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
					enablePersistentSessions: true,
					// The TestConfigurationService only overlays a dotted key after
					// construction. Start the terminal configuration service with the
					// policy required by the shutdown-revival cases.
					persistentSessionReviveProcess: 'onExitAndWindowClose'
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
				setTerminalLayoutInfo: async () => {},
				// A real remote backend only adds each PTY after its attach RPC returns.
				// GUI trace: shutdown serialized [] before attachToProcess completed.
				persistTerminalState: async () => { persistenceCalls++; persisted = attached ? [...expected] : []; },
			} satisfies Partial<ITerminalBackend>);
			const exerciseShutdown = async (attachment: Promise<void>) => {
				const shutdown = Reflect.get(terminalService, '_onBeforeShutdownAsync') as (reason: ShutdownReason) => Promise<boolean>;
				const shutdownPromise = shutdown.call(terminalService, ShutdownReason.CLOSE);
				await attachment;
				await shutdownPromise;
			};
			if (attachmentDelay < 2000) {
				// Do not let the fake scheduler run the 2s deadline before this
				// immediate attach microtask has a chance to settle.
				await exerciseShutdown(Promise.resolve().then(async () => {
					attached = true;
					await processReady.complete();
				}));
			} else {
				await runWithFakedTimers({}, async () => {
					const attachment = timeout(attachmentDelay).then(async () => {
					attached = true;
					await processReady.complete();
				});
				// Browser unit tests set isWeb, whose public shutdown hook correctly
				// does nothing. Exercise the desktop-only implementation directly.
					// A completion after the 2000ms shutdown deadline must not initiate a
					// late replacement snapshot after the window has committed to closing.
					await exerciseShutdown(attachment);
				});
			}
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
			persistTerminalState: async () => {
				layoutAtProcessSnapshot = [...savedLayout];
				savedProcesses = [...currentIds];
			},
			setTerminalLayoutInfo: async layout => {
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
		deepStrictEqual({ savedProcesses, savedLayout, layoutAtProcessSnapshot }, {
			savedProcesses: currentIds,
			savedLayout: currentIds,
			layoutAtProcessSnapshot: currentIds,
		});
	});

	test('terminal fixture supplies the icon event used by deferred editor styling', () => {
		const instance = createTerminalInstance();
		store.add(instance.onIconChanged(() => {}));
	});

	test('diagnosis: Stable publishes layout before cancellable serialization', async () => {
		await terminalService.whenConnected;
		const oldIds = [5, 6, 7];
		const currentIds = [8, 9, 10];
		let savedProcesses = [...oldIds];
		let savedLayout = [...oldIds];
		let cancelled = false;
		const events: string[] = [];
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
				events.push(layout ? 'serialize-with-layout' : 'serialize-without-layout');
				await serializing.complete();
				await releaseSerialization.p;
				cancelled = token.isCancellationRequested;
				events.push(cancelled ? 'serialization-cancelled' : 'serialization-committed');
				if (!cancelled) {
					savedProcesses = [...currentIds];
					if (layout) {
						savedLayout = layout.tabs.flatMap(tab => tab.terminals.map(item => item.terminal));
					}
				}
			},
			// Both real backends publish the client layout after this standalone
			// RPC, before a subsequent process serialization can be cancelled.
			setTerminalLayoutInfo: async layout => {
				events.push('standalone-layout-publication');
				savedLayout = layout?.tabs.flatMap(tab => tab.terminals.map(item => item.terminal)) ?? [];
			},
		} satisfies Partial<ITerminalBackend>);
		await runWithFakedTimers({}, async () => {
			const shutdown = Reflect.apply(Reflect.get(terminalService, '_onBeforeShutdownAsync'), terminalService, [ShutdownReason.CLOSE]) as Promise<boolean>;
			await serializing.p;
			await shutdown;
			events.push('shutdown-returned');
			await releaseSerialization.complete();
			await timeout(0);
		});
		deepStrictEqual({ savedProcesses, savedLayout, cancelled, events }, {
			savedProcesses: oldIds,
			savedLayout: currentIds,
			cancelled: true,
			events: ['standalone-layout-publication', 'serialize-without-layout', 'shutdown-returned', 'serialization-cancelled'],
		});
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
	});
});

async function setConfirmOnKill(configurationService: TestConfigurationService, value: 'never' | 'always' | 'panel' | 'editor') {
	await configurationService.setUserConfiguration(TERMINAL_CONFIG_SECTION, { confirmOnKill: value });
	configurationService.onDidChangeConfigurationEmitter.fire({
		affectsConfiguration: () => true,
		affectedKeys: ['terminal.integrated.confirmOnKill']
	} as unknown as IConfigurationChangeEvent);
}

class TestPersistentTerminalBackend implements Pick<ITerminalBackend, 'updateTitle' | 'updateIcon' | 'setTerminalLayoutInfo'> {
	titleUpdateCount = 0;
	iconUpdateCount = 0;
	layoutUpdateCount = 0;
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

	async setTerminalLayoutInfo(): Promise<void> {
		this.layoutUpdateCount++;
	}
}

function createTerminalInstance(options?: { customPtyImplementation?: boolean }): ITerminalInstance {
	return {
		persistentProcessId: 13,
		onDisposed: Event.None,
		onIconChanged: Event.None,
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
