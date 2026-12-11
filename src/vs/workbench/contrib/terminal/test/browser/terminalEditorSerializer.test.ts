/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { deepStrictEqual, ok, strictEqual } from 'assert';
import { upcastPartial } from '../../../../../base/test/common/mock.js';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../../../base/test/common/utils.js';
import { TestConfigurationService } from '../../../../../platform/configuration/test/common/testConfigurationService.js';
import { TerminalSettingId, TitleEventSource } from '../../../../../platform/terminal/common/terminal.js';
import type { ITerminalEditorService, ITerminalInstance } from '../../browser/terminal.js';
import type { TerminalEditorInput } from '../../browser/terminalEditorInput.js';
import { TerminalInputSerializer } from '../../browser/terminalEditorSerializer.js';

suite('TerminalInputSerializer', () => {
	ensureNoDisposablesAreLeakedInTestSuite();

	test('closing during remote reattachment preserves the restored editor for the next reopen', async () => {
		const saved = { id: 56, pid: 1234, title: 'moved-twice 日本語', titleSource: TitleEventSource.Api, cwd: '', shellIntegrationNonce: 'saved-shell' };
		// reviveInput has reconstructed the tab, but the backend has yet to return its process.
		const instance = upcastPartial<ITerminalInstance>({
			hasRemoteAuthority: true,
			remoteAuthority: 'ssh-remote+regression',
			shellLaunchConfig: { attachPersistentProcess: { ...saved, findRevivedId: true } },
			persistentProcessId: undefined,
			shouldPersist: false,
			title: saved.title,
			titleSource: saved.titleSource
		});
		const input = upcastPartial<TerminalEditorInput>({ terminalInstance: instance });
		const configuration = new TestConfigurationService();
		await configuration.setUserConfiguration(TerminalSettingId.EnablePersistentSessions, true);
		const serializer = new TerminalInputSerializer(upcastPartial<ITerminalEditorService>({}), configuration);

		strictEqual(serializer.canSerialize(input), true);
		const serialized = serializer.serialize(input);
		ok(serialized, 'closing during reattachment dropped the restored editor');
		const { id, pid, title, titleSource, shellIntegrationNonce } = JSON.parse(serialized);
		deepStrictEqual({ id, pid, title, titleSource, shellIntegrationNonce }, {
			id: saved.id, pid: saved.pid, title: saved.title, titleSource: saved.titleSource, shellIntegrationNonce: saved.shellIntegrationNonce
		});

		const attached = upcastPartial<TerminalEditorInput>({
			terminalInstance: upcastPartial<ITerminalInstance>({
				...instance, persistentProcessId: 57, processId: 4321, shouldPersist: true, shellIntegrationNonce: 'attached-shell'
			})
		});
		strictEqual(serializer.canSerialize(attached), true);
		const serializedAttached = serializer.serialize(attached);
		ok(serializedAttached);
		const current = JSON.parse(serializedAttached);
		strictEqual(current.id, 57);
		strictEqual(current.pid, 4321);
		strictEqual(current.shellIntegrationNonce, 'attached-shell');

		await configuration.setUserConfiguration(TerminalSettingId.EnablePersistentSessions, false);
		strictEqual(serializer.canSerialize(input), false);
		strictEqual(serializer.serialize(input), undefined);
	});
});
