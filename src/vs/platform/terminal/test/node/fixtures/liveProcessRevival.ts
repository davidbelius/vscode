/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { deepStrictEqual, ok } from 'assert';
import { Event } from '../../../../../base/common/event.js';
import { DisposableStore } from '../../../../../base/common/lifecycle.js';
import { generateUuid } from '../../../../../base/common/uuid.js';
import { NullLogService } from '../../../../log/common/log.js';
import product from '../../../../product/common/product.js';
import { ISerializedTerminalState, TitleEventSource } from '../../../common/terminal.js';
import { PtyService } from '../../../node/ptyService.js';

globalThis._VSCODE_FILE_ROOT = process.env['VSCODE_TEST_FILE_ROOT']!;

// PtyService normally owns an entire host process. Keep that lifetime here,
// while explicitly waiting for every shell to exit before the host exits.
async function run(): Promise<void> {
	const scenario = process.argv[2] ?? 'matching';
	const store = new DisposableStore();
	try {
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

			if (scenario === 'missing') {
				const exited = Event.toPromise(Event.filter(service.onProcessExit, e => e.id === id));
				await service.shutdown(id, true);
				await exited;
			} else if (scenario === 'pid-mismatch') {
				saved.state[0].processDetails.pid += 1;
			} else if (scenario === 'nonce-mismatch') {
				saved.state[0].processDetails.shellIntegrationNonce = generateUuid();
			} else if (scenario === 'workspace-mismatch') {
				saved.state[0].processDetails.workspaceId = generateUuid();
			} else if (scenario === 'empty-nonce') {
				saved.state[0].processDetails.shellIntegrationNonce = '';
			}
			await service.reviveTerminalProcesses(workspaceId, saved.state, 'en');
			if (scenario === 'repeat') {
				await Promise.all(Array.from({ length: 4 }, () => service.reviveTerminalProcesses(workspaceId, saved.state, 'en')));
			}
			revivedId = await service.getRevivedPtyNewId(workspaceId, id);
			if (scenario === 'matching' || scenario === 'repeat') {
				// Callers fall back to the original ID when no remapping is required.
				deepStrictEqual(revivedId ?? id, id, 'revival must reuse the original live PTY, not allocate an invisible second shell');
				deepStrictEqual((await service.listProcesses()).map(p => ({ id: p.id, pid: p.pid })),
					[{ id, pid: initial.event.pid }], 'no unrepresented shell process may remain');
			} else {
				ok(revivedId !== undefined && revivedId !== id, 'a missing or different process must still be revived');
				const ready = Event.toPromise(Event.filter(service.onProcessReady, e => e.id === revivedId));
				await service.start(revivedId);
				ok((await ready).event.pid > 0, 'replacement shell must actually start');
			}
		} finally {
			// There is no frontend in this host: every remaining process is orphaned.
			// Include all processes allocated by the red concurrent implementation,
			// not just the last ID returned by its revival map.
			for (const remaining of await service.listProcesses()) {
				await service.start(remaining.id);
				const exited = Event.toPromise(Event.filter(service.onProcessExit, e => e.id === remaining.id));
				await service.shutdown(remaining.id, true);
				await exited;
			}
		}
	} finally {
		store.dispose();
	}
}

await run();
