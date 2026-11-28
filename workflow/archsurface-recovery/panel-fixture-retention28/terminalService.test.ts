/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { deepStrictEqual, fail, strictEqual } from 'assert';
import { DeferredPromise, timeout } from '../../../../../base/common/async.js';
import { Emitter, Event } from '../../../../../base/common/event.js';
import { runWithFakedTimers } from '../../../../../base/test/common/timeTravelScheduler.js';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../../../base/test/common/utils.js';
import { TestConfigurationService } from '../../../../../platform/configuration/test/common/testConfigurationService.js';
import { IDialogService } from '../../../../../platform/dialogs/common/dialogs.js';
import { TestDialogService } from '../../../../../platform/dialogs/test/common/testDialogService.js';
import { TerminalLocation, TitleEventSource, type ITerminalProfile, type ITerminalBackend, type TerminalIcon } from '../../../../../platform/terminal/common/terminal.js';
import { ITerminalGroupService, ITerminalInstance, ITerminalInstanceService, ITerminalService, type ITerminalGroup } from '../../browser/terminal.js';
import { TerminalService } from '../../browser/terminalService.js';
import { ITerminalProfileService, TERMINAL_CONFIG_SECTION, TERMINAL_VIEW_ID } from '../../common/terminal.js';
import { IRemoteAgentService } from '../../../../services/remote/common/remoteAgentService.js';
import { TestViewsService, workbenchInstantiationService } from '../../../../test/browser/workbenchTestServices.js';
import type { IConfigurationChangeEvent } from '../../../../../platform/configuration/common/configuration.js';

import { TerminalGroupService } from '../../browser/terminalGroupService.js';
import { IViewDescriptorService, ViewContainerLocation } from '../../../../common/views.js';
import { IViewsService } from '../../../../services/views/common/viewsService.js';
import { upcastPartial } from '../../../../../base/test/common/mock.js';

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
	test('panelMeasuredIntegration28 preserves actual pane identity selection and unequal measured geometry', async function () {
		const profileInput = new DeferredPromise<undefined>();
		const views = new TestViewsService();
		instantiationService.stub(IViewsService, views);
		instantiationService.stub(IViewsService, 'isViewVisible', () => false);
		strictEqual(instantiationService.get(IViewsService), views);
		strictEqual(views.isViewVisible(TERMINAL_VIEW_ID), false);
		const descriptor = upcastPartial<IViewDescriptorService>({
			getViewLocationById: () => ViewContainerLocation.Panel,
			getViewContainerByViewId: () => null
		});
		instantiationService.stub(IViewDescriptorService, descriptor);
		strictEqual(instantiationService.get(IViewDescriptorService), descriptor);
		strictEqual(descriptor.getViewLocationById(TERMINAL_VIEW_ID), ViewContainerLocation.Panel);
		strictEqual(descriptor.getViewContainerByViewId(TERMINAL_VIEW_ID), null);
		const profile: ITerminalProfile = { profileName: 'baselineResearch28', path: '/bin/sh', isDefault: true };
		const profiles = instantiationService.get(ITerminalProfileService).availableProfiles;
		strictEqual(Array.isArray(profiles), true);
		profiles.push(profile);
		strictEqual(profiles.length, 1);
		strictEqual(profiles[0], profile);
		const lookupIds: number[] = [];
		instantiationService.stub(ITerminalProfileService, 'getContributedDefaultProfile', shellLaunchConfig => {
			lookupIds.push(shellLaunchConfig.attachPersistentProcess!.id);
			return profileInput.p;
		});
		instantiationService.stub(ITerminalInstanceService, 'convertProfileToShellLaunchConfig', config => ({ ...config, cwd: '/baselineResearch28' }));
		instantiationService.stub(ITerminalInstanceService, 'createInstance', (shellLaunchConfig, target) => {
			const id = shellLaunchConfig.attachPersistentProcess!.id;
			return upcastPartial<ITerminalInstance>({
				instanceId: id, persistentProcessId: id, shouldPersist: true, shellLaunchConfig, target,
				title: `input-${id}`, setVisible: () => {},
				attachToElement: element => { const marker = document.createElement('span'); marker.dataset.lateAttachId = String(id); element.appendChild(marker); },
				layout: () => {}, detachFromElement: () => {},
				onDisposed: Event.None, onDidFocus: Event.None,
				capabilities: upcastPartial<ITerminalInstance['capabilities']>({ onDidChangeCapabilities: Event.None, has: () => false })
			});
		});
		const groups = store.add(instantiationService.createInstance(TerminalGroupService));
		instantiationService.stub(ITerminalGroupService, groups);
		const service = store.add(instantiationService.createInstance(TerminalService));
		service.registerProcessSupport(true);
		const ids = [59, 402, 17, 81];
		const weights = [0.1, 0.2, 0.3, 0.4]; const savedActive = 402;
		const layout = { tabs: [{ isActive: true, activePersistentProcessId: savedActive,
			terminals: ids.map((id, index) => ({ relativeSize: weights[index], terminal: { id, pid: id + 1000, isOrphan: true } })) }] };
		const container = document.createElement('div');
		container.style.width = '1200px'; container.style.height = '1000px'; document.body.appendChild(container);
		try {
			const recreation = Reflect.get(service, '_recreateTerminalGroups').call(service, layout) as Promise<ITerminalGroup[]>;
			deepStrictEqual(lookupIds, ids); strictEqual(groups.groups.length, 0);
			profileInput.complete(undefined); const completed = await recreation;
			strictEqual(completed.length, 1); const group = completed[0];
			const assertSelection = () => {
				deepStrictEqual(group.terminalInstances.map(t => t.persistentProcessId), ids);
				strictEqual(group.activeInstance?.persistentProcessId, savedActive);
				strictEqual(groups.activeGroup, group); strictEqual(groups.activeInstance, group.activeInstance);
			};
			assertSelection(); strictEqual(container.querySelectorAll('.split-view-view').length, 0);
			groups.setContainer(container);
			const splitViews = container.querySelectorAll('.monaco-split-view2'); strictEqual(splitViews.length, 1);
			const panes = Array.from(splitViews[0].querySelectorAll('.split-view-view'));
			strictEqual(panes.length, 4);
			const domIds = panes.map(pane => Number(pane.querySelector<HTMLElement>('[data-late-attach-id]')!.dataset.lateAttachId));
			deepStrictEqual(domIds, ids); assertSelection();
			group.setVisible(true); group.layout(1200, 1000);
			const splitContainer = Reflect.get(group, '_splitPaneContainer');
			const splitView = Reflect.get(splitContainer, '_splitView');
			const measured = domIds.map((id, index) => ({ id, size: splitView.getViewSize(index) as number }));
			const total = measured.reduce((sum, entry) => sum + entry.size, 0);
			const observation = { orientation: splitContainer.orientation, availableWidth: 1200, availableHeight: 1000,
				method: 'actual live SplitView.getViewSize matched by mounted pane marker ID', measured, total,
				normalized: measured.map(entry => entry.size / total), expected: weights, roundingTolerance: 0.003 };
			this.test!.title += ` ${JSON.stringify(observation)}`;
			strictEqual(total > 0, true, JSON.stringify(observation));
			for (let index = 0; index < measured.length; index++) {
				strictEqual(measured[index].size > 0, true, JSON.stringify(observation));
				strictEqual(Math.abs(measured[index].size / total - weights[index]) <= 0.003, true, JSON.stringify(observation));
			}
			strictEqual(new Set(measured.map(entry => entry.size)).size, 4, JSON.stringify(observation));
			assertSelection(); deepStrictEqual(domIds, ids);
		} finally {
			for (const group of groups.groups) { group.dispose(); } container.remove();
		}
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
