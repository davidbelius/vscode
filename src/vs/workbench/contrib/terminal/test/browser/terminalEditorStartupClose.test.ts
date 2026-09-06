/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { strictEqual } from 'assert';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../../../base/test/common/utils.js';
import { TitleEventSource } from '../../../../../platform/terminal/common/terminal.js';
import { ITerminalEditorService } from '../../browser/terminal.js';
import { TerminalEditorInput } from '../../browser/terminalEditorInput.js';
import { TerminalInputSerializer } from '../../browser/terminalEditorSerializer.js';

suite('Workbench - TerminalEditor startup close', () => {
	ensureNoDisposablesAreLeakedInTestSuite();

	test('retains a deserialized editor while its remote process has not attached yet', () => {
		const saved = { id: 7, pid: 1234, title: 'a', titleSource: TitleEventSource.Sequence, cwd: '', hasChildProcesses: true };
		const serialized = JSON.stringify(saved);
		// Real GUI diagnosis: deserialize creates the editor synchronously, but
		// remote attachment awaits backend/environment resolution. Closing in
		// that interval must not erase the original serialized editor identity.
		const input = {
			isDisposed: () => false,
			terminalInstance: {
				processReady: new Promise<void>(() => { }),
				persistentProcessId: undefined,
				shouldPersist: false,
				shellLaunchConfig: { attachPersistentProcess: { ...saved, findRevivedId: true } }
			}
		} as unknown as TerminalEditorInput;
		const serializer = new TerminalInputSerializer({
			reviveInput: () => input
		} as unknown as ITerminalEditorService);
		const revived = serializer.deserialize(null!, serialized) as TerminalEditorInput;

		strictEqual(serializer.serialize(revived), serialized);
	});
});
