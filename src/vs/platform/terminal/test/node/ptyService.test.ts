/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { deepStrictEqual, ok } from 'assert';
import { Event } from '../../../../base/common/event.js';
import { isWindows } from '../../../../base/common/platform.js';
import { generateUuid } from '../../../../base/common/uuid.js';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../../base/test/common/utils.js';
import { NullLogService } from '../../../log/common/log.js';
import product from '../../../product/common/product.js';
import { ISerializedTerminalState, TitleEventSource } from '../../common/terminal.js';
import { PtyService } from '../../node/ptyService.js';

suite('PtyService live process revival', () => {
	const store = ensureNoDisposablesAreLeakedInTestSuite();

	// The observed Remote SSH backend is Linux. This is a real shell-PTY boundary
	// test, not a mock of the revival implementation or a Terminal Sessions test.
	(isWindows ? test.skip : test)('a saved snapshot must not duplicate its still-live process', async function () {
		this.timeout(20000);
		const service = store.add(new PtyService(new NullLogService(), { _serviceBrand: undefined, ...product }, {
			graceTime: 60000, shortGraceTime: 6000, scrollback: 100
		}, 0));
		const workspaceId = generateUuid();
		const id = await service.createProcess(
			{ executable: '/bin/sh', args: ['-c', 'printf ready; exec sleep 120'] },
			'/tmp', 80, 24, '11', { PATH: '/usr/bin:/bin' }, {}, {
				shellIntegration: { enabled: false, suggestEnabled: false, nonce: generateUuid() },
				windowsUseConptyDll: false, environmentVariableCollections: undefined,
				workspaceFolder: undefined, isScreenReaderOptimized: false
			}, true, workspaceId, 'revival regression'
		);
		let revivedId: number | undefined;
		try {
			const ready = Event.toPromise(Event.filter(service.onProcessReady, e => e.id === id));
			const launch = await service.start(id);
			ok(!launch || !('message' in launch), `shell launch failed: ${JSON.stringify(launch)}`);
			const initial = await ready;
			await service.updateTitle(id, 'live-marker', TitleEventSource.Api);
			const saved: { state: ISerializedTerminalState[] } = JSON.parse(await service.serializeTerminalState([id]));
			deepStrictEqual(saved.state.map(t => ({ id: t.id, pid: t.processDetails.pid })), [{ id, pid: initial.event.pid }]);

			await service.reviveTerminalProcesses(workspaceId, saved.state, 'en');
			revivedId = await service.getRevivedPtyNewId(workspaceId, id);
			// Callers fall back to the original ID when no remapping is required.
			deepStrictEqual(revivedId ?? id, id, 'revival must reuse the original live PTY, not allocate an invisible second shell');
			deepStrictEqual((await service.listProcesses()).map(p => ({ id: p.id, pid: p.pid })),
				[{ id, pid: initial.event.pid }], 'no unrepresented shell process may remain');
		} finally {
			// Even the red implementation allocates a new PTY. Start that dormant
			// process so normal process-exit disposal can finish, then clean up both.
			if (revivedId !== undefined && revivedId !== id) {
				await service.start(revivedId);
				const exited = Event.toPromise(Event.filter(service.onProcessExit, e => e.id === revivedId));
				await service.shutdown(revivedId, true);
				await exited;
			}
			const exited = Event.toPromise(Event.filter(service.onProcessExit, e => e.id === id));
			await service.shutdown(id, true);
			await exited;
		}
	});
});
