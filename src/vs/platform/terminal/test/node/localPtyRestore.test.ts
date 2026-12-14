/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import assert from 'assert';
import { DeferredPromise } from '../../../../base/common/async.js';
import { completeLocalPtyRestore } from '../../common/localPtyRestore.js';

suite('Local terminal restore completion', () => {
	test('waits for registration and editor panel background claims including failed recreation', async () => {
		const group = new DeferredPromise<void>();
		const registration = new DeferredPromise<void>();
		const editor = new DeferredPromise<void>(); const panel = new DeferredPromise<void>(); const background = new DeferredPromise<void>();
		const seen: string[] = [];
		const claimsStarted = new DeferredPromise<void>();
		const completed = completeLocalPtyRestore([group.p], registration.p, () => { seen.push('claims'); claimsStarted.complete(); return [editor.p, panel.p, background.p]; }, async () => { seen.push('complete'); });
		await Promise.resolve(); assert.deepStrictEqual(seen, []);
		await group.error(new Error('group recreation failed'));
		await Promise.resolve(); assert.deepStrictEqual(seen, []);
		await registration.complete(); await claimsStarted.p;
		assert.deepStrictEqual(seen, ['claims']);
		await editor.complete(); await panel.error(new Error('panel claim failed')); await Promise.resolve();
		assert.deepStrictEqual(seen, ['claims']);
		await background.complete(); await completed;
		assert.deepStrictEqual(seen, ['claims', 'complete']);
	});
});
