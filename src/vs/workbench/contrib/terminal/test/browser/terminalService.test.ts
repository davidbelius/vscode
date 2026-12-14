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
import { TerminalLocation, TitleEventSource, type IShellLaunchConfig, type ITerminalProfile, type ITerminalBackend, type ITerminalsLayoutInfo, type ITerminalsLayoutInfoById, type TerminalIcon } from '../../../../../platform/terminal/common/terminal.js';
import { ITerminalGroupService, ITerminalInstance, ITerminalInstanceService, ITerminalService, TerminalConnectionState, type ITerminalGroup } from '../../browser/terminal.js';
import { TerminalService } from '../../browser/terminalService.js';
import { TerminalGroup } from '../../browser/terminalGroup.js';
import { RemoteTerminalBackend } from '../../browser/remoteTerminalBackend.js';
import { TerminalStorageKeys } from '../../common/terminalStorageKeys.js';
import { ShutdownReason } from '../../../../services/lifecycle/common/lifecycle.js';
import { ITerminalProfileService, TERMINAL_CONFIG_SECTION, TERMINAL_VIEW_ID } from '../../common/terminal.js';
import { IRemoteAgentService } from '../../../../services/remote/common/remoteAgentService.js';
import { IWorkbenchEnvironmentService } from '../../../../services/environment/common/environmentService.js';
import { TestEnvironmentService, TestTerminalGroupService, TestViewsService, workbenchInstantiationService } from '../../../../test/browser/workbenchTestServices.js';
import { URI } from '../../../../../base/common/uri.js';
import type { IConfigurationChangeEvent } from '../../../../../platform/configuration/common/configuration.js';
import { IContextKey } from '../../../../../platform/contextkey/common/contextkey.js';

import { TerminalGroupService } from '../../browser/terminalGroupService.js';
import { IViewDescriptorService, ViewContainerLocation } from '../../../../common/views.js';
import { IViewsService } from '../../../../services/views/common/viewsService.js';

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

	test('baselineResearch28 restores saved middle active member after real split settlement', async () => {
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
				onDisposed: Event.None, onDidFocus: Event.None,
				capabilities: upcastPartial<ITerminalInstance['capabilities']>({ onDidChangeCapabilities: Event.None, has: () => false })
			});
		});
		const groups = store.add(instantiationService.createInstance(TerminalGroupService));
		instantiationService.stub(ITerminalGroupService, groups);
		const service = store.add(instantiationService.createInstance(TerminalService));
		service.registerProcessSupport(true);
		const ids = [59, 402, 17];
		const layout = { tabs: [{ isActive: true, activePersistentProcessId: 402,
			terminals: ids.map((id, index) => ({ relativeSize: [0.2, 0.5, 0.3][index], terminal: { id, pid: id + 1000, isOrphan: true } })) }] };
		try {
			const recreation = Reflect.get(service, '_recreateTerminalGroups').call(service, layout) as Promise<ITerminalGroup[]>;
			strictEqual(profileInput.isSettled, false);
			deepStrictEqual(lookupIds, ids, 'all attachment lookups reached the unsettled external profile gate');
			strictEqual(groups.groups.length, 0, 'external profile input holds actual creation');
			profileInput.complete(undefined);
			const completed = await recreation;
			const snapshots = groups.groups.map(group => group.getLayoutInfo(true));
			const attachedIds = groups.groups.map(group => group.terminalInstances.map(instance => instance.persistentProcessId));
			const observation = JSON.stringify({ expected: { members: ids, activePersistentProcessId: 402 }, actual: snapshots, attachedIds, completedGroups: completed.length });
			strictEqual(completed.length, 1, observation);
			strictEqual(groups.groups.length, 1, observation);
			deepStrictEqual(attachedIds[0], ids, observation);
			deepStrictEqual(snapshots[0].terminals.map(terminal => terminal.terminal), ids, observation);
			strictEqual(snapshots[0].activePersistentProcessId, 402, observation);
		} finally {
			for (const group of groups.groups) { group.dispose(); }
		}

	});
	test('activeMemberOrder28 keeps settled members local when inactive first tab finishes later', async () => {
		const profileInput = new DeferredPromise<undefined>();
		const lateInput = new DeferredPromise<undefined>();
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
			return shellLaunchConfig.attachPersistentProcess!.id === 59 ? lateInput.p : profileInput.p;
		});
		instantiationService.stub(ITerminalInstanceService, 'convertProfileToShellLaunchConfig', config => ({ ...config, cwd: '/baselineResearch28' }));
		instantiationService.stub(ITerminalInstanceService, 'createInstance', (shellLaunchConfig, target) => {
			const id = shellLaunchConfig.attachPersistentProcess!.id;
			return upcastPartial<ITerminalInstance>({
				instanceId: id + 9000, persistentProcessId: id, shouldPersist: true, shellLaunchConfig, target,
				title: `input-${id}`, setVisible: () => {},
				onDisposed: Event.None, onDidFocus: Event.None,
				capabilities: upcastPartial<ITerminalInstance['capabilities']>({ onDidChangeCapabilities: Event.None, has: () => false })
			});
		});
		const groups = store.add(instantiationService.createInstance(TerminalGroupService));
		instantiationService.stub(ITerminalGroupService, groups);
		const service = store.add(instantiationService.createInstance(TerminalService));
		service.registerProcessSupport(true);
		const tab = (ids: number[], activePersistentProcessId: number, isActive: boolean) => ({ isActive, activePersistentProcessId,
			terminals: ids.map(id => ({ relativeSize: 1 / ids.length, terminal: { id, pid: id + 1000, isOrphan: true } })) });
		try {
			const recreation = Reflect.get(service, '_recreateTerminalGroups').call(service, { tabs: [tab([59, 402, 17], 402, false), tab([81, 203, 94], 203, true)] }) as Promise<ITerminalGroup[]>;
			deepStrictEqual(lookupIds, [59, 402, 17, 81, 203, 94]);
			strictEqual(groups.groups.length, 0);
			profileInput.complete(undefined);
			for (let i = 0; i < 20 && !groups.activeGroup; i++) { await timeout(0); }
			strictEqual(groups.activeGroup?.terminalInstances[0].persistentProcessId, 81);
			const savedActiveGroup = groups.activeGroup;
			lateInput.complete(undefined);
			const completed = await recreation;
			strictEqual(completed.length, 2);
			const first = completed[0]; const second = completed[1];
			deepStrictEqual(first.terminalInstances.map(t => t.persistentProcessId), [59, 402, 17]);
			deepStrictEqual(second.terminalInstances.map(t => t.persistentProcessId), [81, 203, 94]);
			strictEqual(first.activeInstance, first.terminalInstances[1]);
			strictEqual(second.activeInstance, second.terminalInstances[1]);
			strictEqual(groups.activeGroup, savedActiveGroup);
			strictEqual(groups.activeGroup, second);
			strictEqual(groups.activeInstance, second.terminalInstances[1]);
		} finally {
			for (const group of groups.groups) { group.dispose(); }
		}
	});
	test('activeMemberOrder28 preserves fallback for filtered saved member with duplicate attachment in another group', async () => {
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
		let created = 0;
		instantiationService.stub(ITerminalInstanceService, 'createInstance', (shellLaunchConfig, target) => {
			const id = shellLaunchConfig.attachPersistentProcess!.id;
			const instanceId = 9000 + lookupIds.length + created++;
			return upcastPartial<ITerminalInstance>({
				instanceId, persistentProcessId: id, shouldPersist: true, shellLaunchConfig, target,
				title: `input-${id}`, setVisible: () => {},
				onDisposed: Event.None, onDidFocus: Event.None,
				capabilities: upcastPartial<ITerminalInstance['capabilities']>({ onDidChangeCapabilities: Event.None, has: () => false })
			});
		});
		const groups = store.add(instantiationService.createInstance(TerminalGroupService));
		instantiationService.stub(ITerminalGroupService, groups);
		const service = store.add(instantiationService.createInstance(TerminalService));
		service.registerProcessSupport(true);
		const tab = (ids: number[], activePersistentProcessId: number, isActive: boolean, filtered: number) => ({ isActive, activePersistentProcessId,
			terminals: ids.map(id => ({ relativeSize: 1 / ids.length, terminal: { id, pid: id + 1000, isOrphan: id !== filtered } })) });
		try {
			const recreation = Reflect.get(service, '_recreateTerminalGroups').call(service, { tabs: [tab([59, 402, 17], 402, true, 402), tab([402, 81, 17], 402, false, -1)] }) as Promise<ITerminalGroup[]>;
			deepStrictEqual(lookupIds, [59, 17, 402, 81, 17]);
			strictEqual(groups.groups.length, 0);
			profileInput.complete(undefined);
			const completed = await recreation;
			strictEqual(completed.length, 2);
			const first = completed[0]; const second = completed[1];
			deepStrictEqual(first.terminalInstances.map(t => t.persistentProcessId), [59, 17]);
			deepStrictEqual(second.terminalInstances.map(t => t.persistentProcessId), [402, 81, 17]);
			strictEqual(first.activeInstance, first.terminalInstances[1]);
			strictEqual(second.activeInstance, second.terminalInstances[0]);
			strictEqual(groups.activeGroup, first);
			strictEqual(groups.activeInstance, first.terminalInstances[1]);
			strictEqual(first.terminalInstances[1] === second.terminalInstances[2], false);
			strictEqual(first.terminalInstances[1].instanceId === second.terminalInstances[2].instanceId, false);
		} finally {
			for (const group of groups.groups) { group.dispose(); }
		}
	});
	for (const savedActive of [402, 59, 81]) {
	test(`lateAttach28 preserves actual SplitView DOM order with saved member ${savedActive}`, async () => {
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
		const layout = { tabs: [{ isActive: true, activePersistentProcessId: savedActive,
			terminals: ids.map(id => ({ relativeSize: 0.25, terminal: { id, pid: id + 1000, isOrphan: true } })) }] };
		const container = document.createElement('div');
		container.style.width = '1000px'; container.style.height = '400px'; document.body.appendChild(container);
		try {
			const recreation = Reflect.get(service, '_recreateTerminalGroups').call(service, layout) as Promise<ITerminalGroup[]>;
			deepStrictEqual(lookupIds, ids); strictEqual(groups.groups.length, 0);
			profileInput.complete(undefined);
			const completed = await recreation;
			strictEqual(completed.length, 1);
			const group = completed[0];
			deepStrictEqual(group.terminalInstances.map(t => t.persistentProcessId), ids);
			strictEqual(group.activeInstance?.persistentProcessId, savedActive);
			strictEqual(groups.activeGroup, group); strictEqual(groups.activeInstance, group.activeInstance);
			strictEqual(container.querySelectorAll('.split-view-view').length, 0);
			groups.setContainer(container);
			const splitViews = container.querySelectorAll('.monaco-split-view2');
			strictEqual(splitViews.length, 1, 'production creates a real SplitView');
			const panes = Array.from(splitViews[0].querySelectorAll('.split-view-view'));
			strictEqual(panes.length, 4);
			const domIds = panes.map(pane => Number(pane.querySelector<HTMLElement>('[data-late-attach-id]')!.dataset.lateAttachId));
			deepStrictEqual(group.terminalInstances.map(t => t.persistentProcessId), ids);
			strictEqual(group.activeInstance?.persistentProcessId, savedActive);
			strictEqual(groups.activeGroup, group); strictEqual(groups.activeInstance, group.activeInstance);
			deepStrictEqual(domIds, ids, JSON.stringify({ savedActive, expected: ids, actualMountedDom: domIds }));
		} finally {
			for (const group of groups.groups) { group.dispose(); } container.remove();
		}
	});
	}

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
		for (const { name, replyTime, shouldRestore } of [
			{ name: 'reopens the saved editor and panel after a prompt remote snapshot', replyTime: 50, shouldRestore: true },
			{ name: 'closes without persisting a late remote snapshot', replyTime: 5800, shouldRestore: false },
		]) {
			test(name, () => runWithFakedTimers({}, async () => {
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
				let replyCompleted = false;
				const backend = Object.assign(Object.create(RemoteTerminalBackend.prototype), {
					remoteAuthority: 'test-remote',
					_ptys: new Map([[editorDescriptor.id, { id: editorDescriptor.id }]]),
					_storageService: { store: (key: string, value: string) => storage.set(key, value) },
					_remoteTerminalChannel: {
						setTerminalLayoutInfo: async () => {},
						serializeTerminalState: async (ids: number[]) => {
							await timeout(replyTime);
							replyCompleted = true;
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
				strictEqual(replyCompleted, shouldRestore);
				strictEqual(atClose.has(TerminalStorageKeys.TerminalBufferState), shouldRestore);
				strictEqual(atClose.has(TerminalStorageKeys.TerminalLayoutInfo), shouldRestore);
				const snapshotAtClose = new Map(atClose);
				let restoredLayout: ITerminalsLayoutInfoById | undefined;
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
						setTerminalLayoutInfo: async (layout: ITerminalsLayoutInfoById) => { restoredLayout = layout; },
						getTerminalLayoutInfo: async () => restoredLayout
					}
				});
				await reopened.getTerminalLayoutInfo();
				await timeout(replyTime); // Settle any late reply from the closed window.
				strictEqual(replyCompleted, true);
				deepStrictEqual(storage, snapshotAtClose, 'a late snapshot must not write after shutdown');
				deepStrictEqual([...revived].sort((a, b) => a - b), shouldRestore ? [22, 23, editorDescriptor.id] : []);
				deepStrictEqual(restoredLayout?.tabs, shouldRestore ? tabs : undefined);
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

			deepStrictEqual(backend.titleUpdates, []);
			strictEqual(backend.iconUpdateCount, 0);
		}));

		test('should update pty host metadata for regular pty terminals', () => runWithFakedTimers({}, async () => {
			const instance = createTerminalInstance();

			updateTitle(terminalService, instance);
			updateIcon(terminalService, instance, true);
			await timeout(500);

			deepStrictEqual(backend.titleUpdates, [{ id: 13, title: 'terminal title', source: TitleEventSource.Process }]);
			strictEqual(backend.iconUpdateCount, 1);
			strictEqual(backend.lastIconUserInitiated, true);
		}));

		test('should deliver overlapping custom titles to both persistent terminals', () => runWithFakedTimers({}, async () => {
			const first = createTerminalInstance({ persistentProcessId: 13, staticTitle: 'restore-first' });
			const second = createTerminalInstance({ persistentProcessId: 14, staticTitle: 'restore-second' });

			updateTitle(terminalService, second);
			updateTitle(terminalService, first);
			await timeout(500);

			deepStrictEqual(backend.titleUpdates.sort((a, b) => a.id - b.id), [
				{ id: 13, title: 'restore-first', source: TitleEventSource.Api },
				{ id: 14, title: 'restore-second', source: TitleEventSource.Api },
			]);
		}));

		test('should flush metadata at the first deadline while titles keep changing', () => runWithFakedTimers({}, async () => {
			const waiting = createTerminalInstance({ persistentProcessId: 13, staticTitle: 'waiting' });
			const busy = createTerminalInstance({ persistentProcessId: 14 });

			updateTitle(terminalService, waiting);
			for (const title of ['first', 'second', 'latest']) {
				await timeout(100);
				Object.assign(busy, { staticTitle: title });
				updateTitle(terminalService, busy);
				updateIcon(terminalService, busy, title === 'first');
			}
			deepStrictEqual(backend.titleUpdates, []);
			deepStrictEqual(backend.iconUpdates, []);
			await timeout(200);

			deepStrictEqual(backend.titleUpdates, [
				{ id: 13, title: 'waiting', source: TitleEventSource.Api },
				{ id: 14, title: 'latest', source: TitleEventSource.Api },
			]);
			deepStrictEqual(backend.iconUpdates, [
				{ id: 14, userInitiated: true, icon: { id: 'remote' }, color: undefined },
			]);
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
	titleUpdates: { id: number; title: string; source: TitleEventSource }[] = [];
	iconUpdateCount = 0;
	lastIconUserInitiated: boolean | undefined;
	iconUpdates: { id: number; userInitiated: boolean; icon: TerminalIcon; color?: string }[] = [];

	async updateTitle(id: number, title: string, source: TitleEventSource): Promise<void> {
		this.titleUpdates.push({ id, title, source });
	}

	async updateIcon(id: number, userInitiated: boolean, icon: TerminalIcon, color?: string): Promise<void> {
		this.iconUpdateCount++;
		this.lastIconUserInitiated = userInitiated;
		this.iconUpdates.push({ id, userInitiated, icon, color });
	}
}

function createTerminalInstance(options?: { customPtyImplementation?: boolean; persistentProcessId?: number; staticTitle?: string; icon?: TerminalIcon; color?: string }): ITerminalInstance {
	return {
		persistentProcessId: options?.persistentProcessId ?? 13,
		title: 'terminal title',
		titleSource: TitleEventSource.Process,
		staticTitle: options?.staticTitle,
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
