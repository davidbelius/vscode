/*---------------------------------------------------------------------------------------------
 * Copyright (c) Microsoft Corporation. All rights reserved.
 * Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/
import { deepStrictEqual, strictEqual } from 'assert';
import { createSandbox } from 'sinon';
import { Event } from '../../../base/common/event.js';
import { toDisposable } from '../../../base/common/lifecycle.js';
import { upcastPartial } from '../../../base/test/common/mock.js';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../base/test/common/utils.js';
import { NullLogService } from '../../../platform/log/common/log.js';
import { IProductService } from '../../../platform/product/common/productService.js';
import { ISerializedTerminalState, TitleEventSource } from '../../../platform/terminal/common/terminal.js';
import { PtyService } from '../../../platform/terminal/node/ptyService.js';
import { RemoteTerminalChannel } from '../../node/remoteTerminalChannel.js';
import { RemoteTerminalChannelClient } from '../../../workbench/contrib/terminal/common/remote/remoteTerminalChannel.js';
import { RemoteTerminalChannelRequest } from '../../../workbench/contrib/terminal/common/remote/terminal.js';

suite('Remote terminal revival real channel', () => {
	const store = ensureNoDisposablesAreLeakedInTestSuite();
	async function fixture() {
		const service = store.add(new PtyService(new NullLogService(), upcastPartial<IProductService>({}), { graceTime: 60000, shortGraceTime: 6000, scrollback: 100 }, 0));
		const sandbox = createSandbox(); store.add(toDisposable(() => sandbox.restore()));
		const ptys: Map<number, { pid: number; title: string | undefined; titleSource: TitleEventSource; attach(): Promise<void>; shutdown(): void }> = Reflect.get(service, '_ptys');
		const attached: number[] = [];
		let next = 10;
		const create = sandbox.stub(service, 'createProcess').callsFake(async config => {
			const id = ++next;
			ptys.set(id, { pid: 1000 + id, title: config.name, titleSource: TitleEventSource.Api, attach: async () => { attached.push(id); }, shutdown: () => {} });
			return id;
		});
		const server = store.add(new RemoteTerminalChannel(upcastPartial({}), new NullLogService(), upcastPartial(service), upcastPartial({}), upcastPartial({}), upcastPartial({})));
		const calls: { command: string; args: unknown }[] = [];
		const client = (workspace: string) => new RemoteTerminalChannelClient('ssh-remote+test', {
			call: async (command, args) => { calls.push({ command, args }); return server.call(upcastPartial({ remoteAuthority: 'ssh-remote+test' }), command as RemoteTerminalChannelRequest, args); },
			listen: () => Event.None
		}, upcastPartial({}), upcastPartial({ getWorkspace: () => ({ id: workspace, folders: [] }) }), upcastPartial({}), upcastPartial({}), upcastPartial({}), upcastPartial(new NullLogService()), upcastPartial({}), upcastPartial({}), upcastPartial({}));
		for (const workspace of ['workspace-a', 'workspace-b']) {
			await service.reviveTerminalProcesses(workspace, [upcastPartial<ISerializedTerminalState>({ id: 10, shellLaunchConfig: {}, processDetails: upcastPartial({ cwd: '/workspace', workspaceId: workspace, workspaceName: workspace, title: workspace + '-custom', titleSource: TitleEventSource.Api }), processLaunchConfig: { env: {}, executableEnv: {}, options: upcastPartial({}) }, unicodeVersion: '6', replayEvent: upcastPartial({ events: [{ cols: 80, rows: 24, data: '' }] }) })], 'en');
		}
		return { service, ptys, attached, create, calls, client };
	}
	test('sends the exact workspace and old ID through the actual channel', async () => {
		const f = await fixture(); await f.client('workspace-a').getRevivedPtyNewId(10);
		deepStrictEqual(f.calls.at(-1), { command: RemoteTerminalChannelRequest.GetRevivedPtyNewId, args: ['workspace-a', 10] });
	});
	test('isolates shared old IDs and attaches mapped named PTYs without a new shell', async () => {
		const f = await fixture();
		for (const [workspace, expected] of [['workspace-a', 11], ['workspace-b', 12]] as const) {
			const client = f.client(workspace); const mapped = await client.getRevivedPtyNewId(10);
			strictEqual(mapped, expected); await client.attachToProcess(mapped!);
			strictEqual(f.ptys.get(expected)!.title, workspace + '-custom'); strictEqual(f.ptys.get(expected)!.titleSource, TitleEventSource.Api);
		}
		strictEqual(await f.client('foreign-workspace').getRevivedPtyNewId(10), undefined);
		deepStrictEqual(f.attached, [11, 12]); strictEqual(f.create.callCount, 2);
	});
});
