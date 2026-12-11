/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { deepStrictEqual, strictEqual } from 'assert';
import { RemoteTerminalBackend } from '../../browser/remoteTerminalBackend.js';

suite('RemoteTerminalBackend saved provenance', () => {
	function createBackend(reply: object | undefined, failure = false) {
		const calls: string[] = [];
		const created: number[] = [];
		const backend = Object.create(RemoteTerminalBackend.prototype) as RemoteTerminalBackend;
		Object.assign(backend, {
			_ptys: new Map(),
			_storageService: { get: () => undefined },
			_logService: { trace: () => { } },
			_instantiationService: { createInstance: (_type: unknown, id: number) => { created.push(id); return { id }; } },
			_remoteTerminalChannel: {
				attachToRevivedProcess: async (id: number, pid: number, nonce: string) => {
					calls.push(`atomic:${id}:${pid}:${nonce}`);
					if (failure) { throw new Error('connection lost'); }
					return reply;
				},
				attachToProcess: async () => { calls.push('legacy-attach'); },
				getRevivedPtyNewId: async () => { calls.push('legacy-map'); return 42; }
			}
		});
		// The old backend accepts only two parameters and ignores the saved nonce.
		const attach = backend.attachToRevivedProcess.bind(backend) as (id: number, pid: number, nonce?: string) => Promise<object | undefined>;
		return { attach, calls, backend, created };
	}

	test('complete saved history selects the revived target despite a current PID collision', async () => {
		const { attach, calls } = createBackend({ type: 'attached', protocolVersion: 1, id: 42, selection: 'revived' });
		deepStrictEqual(await attach(21, 72265, 'saved-nonce'), { id: 42 });
		deepStrictEqual(calls, ['atomic:21:72265:saved-nonce']);
	});

	for (const protocolVersion of [undefined, 2]) {
		test(`otherwise valid modern success with missing/unknown version refuses: ${protocolVersion}`, async () => {
			const { attach, calls, backend, created } = createBackend({ type: 'attached', protocolVersion, id: 42, selection: 'revived' });
			strictEqual(Reflect.get((await attach(21, 72265, 'saved-nonce'))!, 'type'), 'remoteRestoreRefused');
			deepStrictEqual(calls, ['atomic:21:72265:saved-nonce']);
			deepStrictEqual(created, []);
			strictEqual(Reflect.get(backend, '_ptys').size, 0);
		});
	}

	for (const reply of [undefined, 42, { type: 'refused', protocolVersion: 1, reason: 'ambiguous' }, { type: 'attached', protocolVersion: 1, id: -1, selection: 'current' }]) {
		test(`modern refusal or malformed reply never falls back: ${JSON.stringify(reply)}`, async () => {
			const { attach, calls } = createBackend(reply as object | undefined);
			strictEqual(Reflect.get((await attach(21, 72265, 'saved-nonce'))!, 'type'), 'remoteRestoreRefused');
			deepStrictEqual(calls, ['atomic:21:72265:saved-nonce']);
		});
	}

	test('a changed remote channel cannot accept an outstanding attachment reply or replay it', async () => {
		const { attach, calls, backend } = createBackend({ type: 'attached', protocolVersion: 1, id: 42, selection: 'revived' });
		const result = attach(21, 72265, 'saved-nonce');
		Reflect.set(backend, '_remoteTerminalChannel', { attachToRevivedProcess: () => { throw new Error('must not replay on a new channel'); } });
		strictEqual(Reflect.get((await result)!, 'type'), 'remoteRestoreRefused');
		deepStrictEqual(calls, ['atomic:21:72265:saved-nonce']);
	});

	test('transport failure refuses without a legacy attach', async () => {
		const { attach, calls } = createBackend(undefined, true);
		strictEqual(Reflect.get((await attach(21, 72265, 'saved-nonce'))!, 'type'), 'remoteRestoreRefused');
		deepStrictEqual(calls, ['atomic:21:72265:saved-nonce']);
	});

	for (const pid of [0, -1, NaN, Infinity, 1.5]) {
		test(`incomplete old saved PID retains the original legacy dispatch: ${pid}`, async () => {
			const { attach, calls } = createBackend(undefined);
			await attach(21, pid, 'saved-nonce');
			deepStrictEqual(calls, ['legacy-map', 'legacy-attach']);
		});
	}
});
