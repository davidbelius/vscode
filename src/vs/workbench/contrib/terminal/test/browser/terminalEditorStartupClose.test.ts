/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { deepStrictEqual, strictEqual } from 'assert';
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

	for (const state of ['disposed editor', 'disposed terminal', 'detached editor', 'transient terminal'] as const) {
		test(`does not retain a ${state} while attachment is pending`, () => {
			const instance = {
				processReady: new Promise<void>(() => { }),
				isDisposed: state === 'disposed terminal',
				shellLaunchConfig: { isTransient: state === 'transient terminal' }
			};
			const input = {
				isDisposed: () => state === 'disposed editor',
				terminalInstance: state === 'detached editor' ? undefined : instance
			} as unknown as TerminalEditorInput;
			const serializer = new TerminalInputSerializer({ reviveInput: () => input } as unknown as ITerminalEditorService);
			serializer.deserialize(null!, JSON.stringify({ id: 7, pid: 1234 }));

			deepStrictEqual([serializer.canSerialize(input), serializer.serialize(input)], [false, undefined]);
		});
	}

	test('drops the saved input after readiness even if the process subsequently disappears', async () => {
		let ready!: () => void;
		const processReady = new Promise<void>(resolve => ready = resolve);
		const input = {
			isDisposed: () => false,
			terminalInstance: { processReady, shellLaunchConfig: {} }
		} as unknown as TerminalEditorInput;
		const serializer = new TerminalInputSerializer({ reviveInput: () => input } as unknown as ITerminalEditorService);
		serializer.deserialize(null!, JSON.stringify({ id: 7, pid: 1234 }));
		ready();
		await processReady;

		deepStrictEqual([serializer.canSerialize(input), serializer.serialize(input)], [false, undefined]);
	});

	test('does not override disabled task reconnection during pending attachment', () => {
		const input = {
			isDisposed: () => false,
			terminalInstance: {
				processReady: new Promise<void>(() => { }),
				reconnectionProperties: { ownerId: 'task' },
				shouldPersist: false,
				shellLaunchConfig: {}
			}
		} as unknown as TerminalEditorInput;
		const serializer = new TerminalInputSerializer({ reviveInput: () => input } as unknown as ITerminalEditorService);
		serializer.deserialize(null!, JSON.stringify({ id: 7, pid: 1234 }));

		deepStrictEqual([serializer.canSerialize(input), serializer.serialize(input)], [false, undefined]);
	});

	test('uses the authoritative live identity as soon as attachment completes', () => {
		const instance = {
			processReady: new Promise<void>(() => { }),
			persistentProcessId: undefined as number | undefined,
			shouldPersist: false,
			shellLaunchConfig: {}
		};
		const input = { isDisposed: () => false, terminalInstance: instance } as unknown as TerminalEditorInput;
		const serializer = new TerminalInputSerializer({ reviveInput: () => input } as unknown as ITerminalEditorService);
		serializer.deserialize(null!, JSON.stringify({ id: 7, pid: 1234 }));
		instance.persistentProcessId = 18;
		instance.shouldPersist = true;

		strictEqual(JSON.parse(serializer.serialize(input)!).id, 18);
	});
});
