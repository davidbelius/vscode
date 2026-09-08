/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { deepStrictEqual } from 'assert';
import { Event } from '../../../../../base/common/event.js';
import { IChannel } from '../../../../../base/parts/ipc/common/ipc.js';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../../../base/test/common/utils.js';
import { IWorkspaceContextService } from '../../../../../platform/workspace/common/workspace.js';
import { workbenchInstantiationService } from '../../../../test/browser/workbenchTestServices.js';
import { RemoteTerminalChannelClient } from '../../common/remote/remoteTerminalChannel.js';
import { RemoteTerminalChannelRequest } from '../../common/remote/terminal.js';

suite('RemoteTerminalChannel - revived process workspace identity', () => {
	const store = ensureNoDisposablesAreLeakedInTestSuite();

	test('sends the workspace ID before the old PTY ID to the remote service', async () => {
		const instantiationService = workbenchInstantiationService(undefined, store);
		const workspaceId = instantiationService.invokeFunction(accessor => accessor.get(IWorkspaceContextService).getWorkspace().id);
		const calls: { command: string; args: unknown }[] = [];
		const channel: IChannel = {
			listen: () => Event.None,
			call: async <T>(command: string, args?: unknown): Promise<T> => {
				calls.push({ command, args });
				return 101 as T;
			}
		};
		const client = instantiationService.createInstance(RemoteTerminalChannelClient, 'test-remote', channel);
		const revivedId = await client.getRevivedPtyNewId(41);
		deepStrictEqual({ calls, revivedId }, {
			calls: [{ command: RemoteTerminalChannelRequest.GetRevivedPtyNewId, args: [workspaceId, 41] }],
			revivedId: 101
		});
	});
});
