/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { execFile } from 'child_process';
import { promisify } from 'util';
import { fileURLToPath } from 'url';
import { isWindows } from '../../../../base/common/platform.js';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../../base/test/common/utils.js';

suite('PtyService live process revival', () => {
	ensureNoDisposablesAreLeakedInTestSuite();

	// Use the real process-host lifetime, not a mocked revival implementation.
	// The backend in both remote GUI configurations is Linux.
	(isWindows ? test.skip : test)('a saved snapshot must not duplicate its still-live process', async function () {
		this.timeout(25000);
		await promisify(execFile)(process.execPath, [
			fileURLToPath(new URL('./fixtures/liveProcessRevival.js', import.meta.url))
		], {
			env: { ...process.env, ELECTRON_RUN_AS_NODE: '1', NODE_OPTIONS: '', VSCODE_TEST_FILE_ROOT: globalThis._VSCODE_FILE_ROOT },
			timeout: 20000
		});
	});
});
