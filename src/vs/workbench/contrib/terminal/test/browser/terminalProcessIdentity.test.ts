/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { strictEqual } from 'assert';
import { areSamePersistentProcess } from '../../browser/terminalProcessIdentity.js';

suite('Terminal persistent process identity', () => {
	test('does not match a reused pty id when shell integration nonces differ', () => {
		strictEqual(areSamePersistentProcess(
			{ id: 3, pid: 101, shellIntegrationNonce: 'panel-process' },
			{ id: 3, pid: 202, shellIntegrationNonce: 'editor-process' }
		), false);
	});

	test('matches a revived process by nonce when pty id and pid change', () => {
		strictEqual(areSamePersistentProcess(
			{ id: 3, pid: 101, shellIntegrationNonce: 'same-process' },
			{ id: 8, pid: 202, shellIntegrationNonce: 'same-process' }
		), true);
	});

	test('uses pid before a legacy pty id when nonces are unavailable', () => {
		strictEqual(areSamePersistentProcess({ id: 3, pid: 101 }, { id: 3, pid: 202 }), false);
		strictEqual(areSamePersistentProcess({ id: 3, pid: 101 }, { id: 8, pid: 101 }), true);
	});

	test('falls back to the pty id when stronger identities are unavailable', () => {
		strictEqual(areSamePersistentProcess({ id: 3 }, { id: 3 }), true);
		strictEqual(areSamePersistentProcess({ id: 3 }, { id: 8 }), false);
	});
});
