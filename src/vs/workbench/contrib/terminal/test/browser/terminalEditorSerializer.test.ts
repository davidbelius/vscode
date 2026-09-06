/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { deepStrictEqual, ok, strictEqual } from 'assert';
import { TitleEventSource } from '../../../../../platform/terminal/common/terminal.js';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../../../base/test/common/utils.js';
import { ITerminalEditorService, ITerminalInstance } from '../../browser/terminal.js';
import { TerminalEditorInput } from '../../browser/terminalEditorInput.js';
import { TerminalInputSerializer } from '../../browser/terminalEditorSerializer.js';

suite('Workbench - TerminalEditorSerializer', () => {
	ensureNoDisposablesAreLeakedInTestSuite();

	test('preserves the original launch command when the persistent pty is unavailable', () => {
		const instance = {
			persistentProcessId: 73,
			processId: 2988859,
			shouldPersist: true,
			title: 'a',
			titleSource: 0,
			icon: undefined,
			color: undefined,
			hasChildProcesses: false,
			shellIntegrationNonce: 'test-nonce',
			shellLaunchConfig: {
				name: 'workspace#5',
				executable: '/usr/bin/tmux',
				args: ['attach-session', '-t', '=ts-test-1'],
				cwd: '/workspace'
			}
		} as unknown as ITerminalInstance;
		const editorInput = { terminalInstance: instance } as unknown as TerminalEditorInput;
		const serializer = new TerminalInputSerializer(null!);

		const serialized = serializer.serialize(editorInput);
		ok(serialized);
		const revived = JSON.parse(serialized) as {
			shellLaunchConfig?: { name?: string; executable?: string; args?: string[]; cwd?: string };
		};

		// If attachToRevivedProcess cannot find the saved pty, this launch config
		// is the only way to recreate the original process instead of silently
		// opening the user's default shell.
		ok(revived.shellLaunchConfig);
		strictEqual(revived.shellLaunchConfig.executable, '/usr/bin/tmux');
		deepStrictEqual(revived.shellLaunchConfig.args, ['attach-session', '-t', '=ts-test-1']);
		strictEqual(revived.shellLaunchConfig.cwd, '/workspace');
		// If the revived pty is missing, the fallback launch must retain the
		// serialized explicit editor title rather than the original generated name.
		strictEqual(revived.shellLaunchConfig.name, 'a');
	});

	test('reapplies an explicit title when reviving a terminal editor', () => {
		const renameCalls: [string | undefined, TitleEventSource | undefined][] = [];
		const revivedEditor = {
			terminalInstance: {
				processReady: Promise.resolve(),
				shellLaunchConfig: {},
				rename: (title?: string, source?: TitleEventSource) => renameCalls.push([title, source])
			}
		} as unknown as TerminalEditorInput;
		const serializer = new TerminalInputSerializer({
			reviveInput: () => revivedEditor
		} as unknown as ITerminalEditorService);

		serializer.deserialize(null!, JSON.stringify({
			id: 73,
			pid: 2988859,
			title: 'explicit-name',
			titleSource: TitleEventSource.Api
		}));

		deepStrictEqual(renameCalls, [['explicit-name', undefined]]);
		deepStrictEqual(revivedEditor.terminalInstance?.shellLaunchConfig, { name: 'explicit-name' });
	});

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
		const revived = JSON.parse(serialized!) as {
			title: string;
			titleSource: TitleEventSource;
			shellLaunchConfig?: { name?: string };
		};

		strictEqual(revived.title, 'renamed-terminal');
		strictEqual(revived.titleSource, TitleEventSource.Api);
		strictEqual(revived.shellLaunchConfig?.name, 'renamed-terminal');
	});
});
