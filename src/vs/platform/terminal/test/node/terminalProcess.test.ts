/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { deepStrictEqual } from 'assert';
import { mock } from '../../../../base/test/common/mock.js';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../../base/test/common/utils.js';
import { NullLogService } from '../../../log/common/log.js';
import { IProductService } from '../../../product/common/productService.js';
import { ProcessPropertyType, type IShellLaunchConfig } from '../../common/terminal.js';
import { TerminalProcess } from '../../node/terminalProcess.js';

suite('TerminalProcess - original launch metadata', () => {
	const store = ensureNoDisposablesAreLeakedInTestSuite();

	test('resolved launch configuration property returns the original command, not the shell type', async () => {
		const shellLaunchConfig: IShellLaunchConfig = {
			executable: '/usr/bin/tmux',
			args: ['new-session', '-A', '-s', 'native-relaunch-regression'],
			cwd: '/workspace',
			env: { ORIGINAL_PROFILE_MARKER: 'retained' },
			useShellEnvironment: false
		};
		// This only constructs the backend process object. It never starts a
		// shell, requires tmux, modifies storage, or invokes an extension.
		const process = store.add(new TerminalProcess(
			shellLaunchConfig, '/workspace', 80, 24, {}, {}, {
				shellIntegration: { enabled: false, suggestEnabled: false, nonce: '' },
				windowsUseConptyDll: false,
				environmentVariableCollections: undefined,
				workspaceFolder: undefined,
				isScreenReaderOptimized: false
			}, new NullLogService(), new class extends mock<IProductService>() { }
		));

		deepStrictEqual(
			await process.refreshProperty(ProcessPropertyType.ResolvedShellLaunchConfig),
			shellLaunchConfig
		);
	});
});
