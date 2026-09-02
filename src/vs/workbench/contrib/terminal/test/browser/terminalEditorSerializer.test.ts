/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { deepStrictEqual } from 'assert';
import { TitleEventSource } from '../../../../../platform/terminal/common/terminal.js';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../../../base/test/common/utils.js';
import { ITerminalEditorService } from '../../browser/terminal.js';
import { TerminalEditorInput } from '../../browser/terminalEditorInput.js';
import { TerminalInputSerializer } from '../../browser/terminalEditorSerializer.js';

suite('Workbench - TerminalEditorSerializer', () => {
	ensureNoDisposablesAreLeakedInTestSuite();

	test('reapplies an explicit title when reviving a terminal editor', () => {
		const renameCalls: [string | undefined, TitleEventSource | undefined][] = [];
		const revivedEditor = {
			terminalInstance: {
				shellLaunchConfig: {},
				rename: (title?: string, source?: TitleEventSource) => {
					renameCalls.push([title, source]);
				}
			}
		} as unknown as TerminalEditorInput;
		const terminalEditorService = {
			reviveInput: () => revivedEditor
		} as unknown as ITerminalEditorService;
		const serializer = new TerminalInputSerializer(terminalEditorService);

		serializer.deserialize(null!, JSON.stringify({
			id: 73,
			pid: 2988859,
			title: 'explicit-name',
			titleSource: TitleEventSource.Api
		}));

		deepStrictEqual(renameCalls, [['explicit-name', undefined]]);
		deepStrictEqual(revivedEditor.terminalInstance?.shellLaunchConfig, { name: 'explicit-name' });
	});
});
