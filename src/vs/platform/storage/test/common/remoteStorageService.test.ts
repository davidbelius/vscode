/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { strictEqual } from 'assert';
import { Event } from '../../../../base/common/event.js';
import { URI } from '../../../../base/common/uri.js';
import { IChannel } from '../../../../base/parts/ipc/common/ipc.js';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../../base/test/common/utils.js';
import { IEnvironmentService } from '../../../environment/common/environment.js';
import { IRemoteService } from '../../../ipc/common/services.js';
import { RemoteStorageService } from '../../common/storageService.js';
import { StorageScope, StorageTarget } from '../../common/storage.js';
import { IUserDataProfile } from '../../../userDataProfile/common/userDataProfile.js';
import { IAnyWorkspaceIdentifier } from '../../../workspace/common/workspace.js';

suite('RemoteStorageService', () => {
	const stores = new Map<string, Map<string, string>>();

	function storageKey(request: { workspace?: IAnyWorkspaceIdentifier; profile?: IUserDataProfile; applicationShared?: boolean }): string {
		if (request.workspace) {
			return `workspace:${request.workspace.id}`;
		}
		if (request.applicationShared) {
			return 'applicationShared';
		}
		return request.profile ? `profile:${request.profile.id}` : 'application';
	}

	const channel: IChannel = {
		listen: () => Event.None,
		call: async <T>(_command: string, request: { workspace?: IAnyWorkspaceIdentifier; profile?: IUserDataProfile; applicationShared?: boolean; insert?: [string, string][]; delete?: string[] }): Promise<T> => {
			const key = storageKey(request);
			const store = stores.get(key) ?? new Map<string, string>();
			stores.set(key, store);
			if (_command === 'getItems') {
				return Array.from(store) as T;
			}
			if (_command === 'updateItems') {
				for (const [itemKey, value] of request.insert ?? []) {
					store.set(itemKey, value);
				}
				for (const itemKey of request.delete ?? []) {
					store.delete(itemKey);
				}
			}
			return undefined as T;
		}
	};

	const remoteService: IRemoteService = {
		_serviceBrand: undefined,
		getChannel: () => channel,
		registerChannel: () => { }
	};
	const profile = { id: 'default', isDefault: true } as IUserDataProfile;
	const environmentService = {
		workspaceStorageHome: URI.file('/workspaceStorage'),
		appSharedDataHome: URI.file('/sharedStorage')
	} as IEnvironmentService;
	const oldWorkspace = { id: 'old', configPath: URI.file('/old.code-workspace') } as IAnyWorkspaceIdentifier;
	const newWorkspace = { id: 'new', configPath: URI.file('/new.code-workspace') } as IAnyWorkspaceIdentifier;

	setup(() => stores.clear());

	test('preserves workspace data before resolving a preserving switch', async () => {
		const service = new RemoteStorageService(oldWorkspace, { defaultProfile: profile, currentProfile: profile }, remoteService, environmentService);
		await service.initialize();
		service.store('terminal.editor.memento', 'persistent-process-7', StorageScope.WORKSPACE, StorageTarget.MACHINE);
		await service.flush();

		await service.switch(newWorkspace, true);

		strictEqual(service.get('terminal.editor.memento', StorageScope.WORKSPACE), 'persistent-process-7');
		strictEqual(stores.get('workspace:new')?.get('terminal.editor.memento'), 'persistent-process-7');
		await service.close();
		service.dispose();
	});

	test('does not preserve workspace data for a non-preserving switch', async () => {
		const service = new RemoteStorageService(oldWorkspace, { defaultProfile: profile, currentProfile: profile }, remoteService, environmentService);
		await service.initialize();
		service.store('old-only', 'value', StorageScope.WORKSPACE, StorageTarget.MACHINE);
		await service.flush();

		await service.switch(newWorkspace, false);

		strictEqual(service.get('old-only', StorageScope.WORKSPACE), undefined);
		await service.close();
		service.dispose();
	});

	ensureNoDisposablesAreLeakedInTestSuite();
});
