/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { deepStrictEqual } from 'assert';
import { Emitter, Event } from '../../../../../base/common/event.js';
import { toDisposable } from '../../../../../base/common/lifecycle.js';
import { mock } from '../../../../../base/test/common/mock.js';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../../../base/test/common/utils.js';
import { IStorageService, StorageScope, StorageTarget } from '../../../../../platform/storage/common/storage.js';
import { ITerminalChatService, ITerminalConfigurationService, ITerminalGroup, ITerminalGroupService, ITerminalInstance, ITerminalService } from '../../browser/terminal.js';
import { TerminalTabbedView } from '../../browser/terminalTabbedView.js';
import { TerminalTabsChatEntry } from '../../browser/terminalTabsChatEntry.js';
import { TerminalTabList, TerminalTabsListSizes } from '../../browser/terminalTabsList.js';
import { TerminalStorageKeys } from '../../common/terminalStorageKeys.js';
import { TestTerminalConfigurationService, TestTerminalGroupService, workbenchInstantiationService } from '../../../../test/browser/workbenchTestServices.js';

suite('Workbench - TerminalTabbedView resize', () => {

	const store = ensureNoDisposablesAreLeakedInTestSuite();

	for (const location of ['left', 'right'] as const) {
		for (const storedWidth of [undefined, TerminalTabsListSizes.NarrowViewWidth, 240]) {
			test(`reveals ${location} tabs directly at ${storedWidth ?? 'default'} width`, () => {
				const instantiationService = workbenchInstantiationService({}, store);
				const container = document.createElement('div');
				const terminalWidths: number[] = [];
				const changedInstances = store.add(new Emitter<void>());
				const groupService = new TestTerminalGroupService();
				groupService.instances = [new class extends mock<ITerminalInstance>() { }()];
				groupService.groups = [new class extends mock<ITerminalGroup>() {
					override layout(width: number): void { terminalWidths.push(width); }
				}()];
				groupService.onDidChangeInstances = changedInstances.event;
				instantiationService.stub(ITerminalGroupService, groupService);
				const terminalConfigurationService = instantiationService.get(ITerminalConfigurationService) as TestTerminalConfigurationService;
				terminalConfigurationService.setConfig({
					...terminalConfigurationService.config,
					tabs: { ...terminalConfigurationService.config.tabs, enabled: true, hideCondition: 'singleTerminal', location }
				});
				instantiationService.stub(ITerminalService, {
					setContainers: () => { },
					onDidChangeInstances: Event.None,
					onDidDisposeInstance: Event.None
				});
				instantiationService.stub(ITerminalChatService, {
					getToolSessionTerminalInstances: () => [],
					onDidRegisterTerminalInstanceWithToolSession: Event.None
				});
				instantiationService.stubInstance(TerminalTabList, {
					getHTMLElement: () => document.createElement('div'),
					layout: () => { },
					refresh: () => { },
					dispose: () => { }
				});
				instantiationService.stubInstance(TerminalTabsChatEntry, {
					element: document.createElement('div'),
					update: () => { },
					dispose: () => { }
				});
				if (storedWidth !== undefined) {
					instantiationService.get(IStorageService).store(TerminalStorageKeys.TabsListWidthHorizontal,
						storedWidth, StorageScope.PROFILE, StorageTarget.USER);
				}

				// Exercise the actual constructor, visibility listener and SplitView.
				// Only the terminal and list renderers are replaced with observers.
				const view = store.add(instantiationService.createInstance(TerminalTabbedView, container));
				const splitView = store.add(view['_splitView']);
				store.add(toDisposable(() => view['_removeSashListener']()));
				view.layout(700, 200);
				terminalWidths.length = 0;

				groupService.instances = [...groupService.instances, new class extends mock<ITerminalInstance>() { }()];
				changedInstances.fire();
				const listWidth = storedWidth ?? TerminalTabsListSizes.DefaultWidth;
				// The GUI diagnosis saw a temporary half-width allocation cross the
				// prompt-wrap boundary before the intended stored list width applied.
				// Those extra sizes reach real PTYs; the final width alone is insufficient.
				deepStrictEqual({
					terminalWidths,
					listWidth: splitView.getViewSize(location === 'left' ? 0 : 1)
				}, {
					terminalWidths: [700 - listWidth],
					listWidth
				});
			});
		}
	}
});
