/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { strictEqual } from 'assert';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../../../base/test/common/utils.js';
import { TitleEventSource } from '../../../../../platform/terminal/common/terminal.js';
import { ITerminalInstance } from '../../browser/terminal.js';
import { TerminalEditorInput } from '../../browser/terminalEditorInput.js';
import { TerminalInputSerializer } from '../../browser/terminalEditorSerializer.js';

suite('Workbench - TerminalEditorSerializer', () => {
	ensureNoDisposablesAreLeakedInTestSuite();

	test('serializes a static title as explicit after a later process title event', () => {
		const instance = {
			persistentProcessId: 73,
			processId: 2988859,
			shouldPersist: true,
			title: 'renamed-terminal',
			staticTitle: 'renamed-terminal',
			titleSource: TitleEventSource.Process,
			shellLaunchConfig: {}
		} as unknown as ITerminalInstance;
		const editorInput = { terminalInstance: instance } as unknown as TerminalEditorInput;
		const serializer = new TerminalInputSerializer(null!);

		const serialized = serializer.serialize(editorInput);
		const revived = JSON.parse(serialized!) as { title: string; titleSource: TitleEventSource };

		strictEqual(revived.title, 'renamed-terminal');
		strictEqual(revived.titleSource, TitleEventSource.Api);
	});
});
