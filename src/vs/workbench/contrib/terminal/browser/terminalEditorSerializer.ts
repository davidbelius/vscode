/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { isNumber, isObject } from '../../../../base/common/types.js';
import { IConfigurationService } from '../../../../platform/configuration/common/configuration.js';
import { IInstantiationService } from '../../../../platform/instantiation/common/instantiation.js';
import { TerminalSettingId } from '../../../../platform/terminal/common/terminal.js';
import { IEditorSerializer } from '../../../common/editor.js';
import { EditorInput } from '../../../common/editor/editorInput.js';
import { ISerializedTerminalEditorInput, ITerminalEditorService, ITerminalInstance, type IDeserializedTerminalEditorInput } from './terminal.js';
import { TaskSettingId } from '../../tasks/common/tasks.js';
import { TerminalEditorInput } from './terminalEditorInput.js';

export class TerminalInputSerializer implements IEditorSerializer {
	constructor(
		@ITerminalEditorService private readonly _terminalEditorService: ITerminalEditorService,
		@IConfigurationService private readonly _configurationService: IConfigurationService
	) { }

	public canSerialize(editorInput: TerminalEditorInput): editorInput is TerminalEditorInput & { readonly terminalInstance: ITerminalInstance } {
		const instance = editorInput.terminalInstance;
		return !!instance && (isNumber(instance.persistentProcessId) ? instance.shouldPersist : !!this._getPendingRemoteRestore(instance));
	}

	public serialize(editorInput: TerminalEditorInput): string | undefined {
		const instance = editorInput.terminalInstance;
		if (!instance) {
			return;
		}
		const id = instance.persistentProcessId;
		if (isNumber(id)) {
			return instance.shouldPersist ? JSON.stringify(this._toJson(instance, id)) : undefined;
		}
		const saved = this._getPendingRemoteRestore(instance);
		return saved && JSON.stringify({ ...saved, findRevivedId: undefined });
	}

	private _getPendingRemoteRestore(instance: ITerminalInstance) {
		const saved = instance.shellLaunchConfig.attachPersistentProcess;
		// The workbench can save its editor layout before the remote process has attached.
		// Reuse the descriptor from the previous window while this restored input is pending.
		if (!instance.hasRemoteAuthority || instance.isDisposed || instance.shellLaunchConfig.isTransient ||
			!saved?.findRevivedId || !isNumber(saved.id) ||
			!this._configurationService.getValue(TerminalSettingId.EnablePersistentSessions) ||
			(saved.reconnectionProperties && !this._configurationService.getValue(TaskSettingId.Reconnection))) {
			return;
		}
		return saved;
	}

	public deserialize(instantiationService: IInstantiationService, serializedEditorInput: string): EditorInput | undefined {
		const editorInput = JSON.parse(serializedEditorInput) as unknown;
		if (!isDeserializedTerminalEditorInput(editorInput)) {
			throw new Error(`Could not revive terminal editor input, ${editorInput}`);
		}
		return this._terminalEditorService.reviveInput(editorInput);
	}

	private _toJson(instance: ITerminalInstance, id: number): ISerializedTerminalEditorInput {
		return {
			id,
			pid: instance.processId || 0,
			title: instance.title,
			titleSource: instance.titleSource,
			cwd: '',
			icon: instance.icon,
			color: instance.color,
			hasChildProcesses: instance.hasChildProcesses,
			isFeatureTerminal: instance.shellLaunchConfig.isFeatureTerminal,
			hideFromUser: instance.shellLaunchConfig.hideFromUser,
			reconnectionProperties: instance.shellLaunchConfig.reconnectionProperties,
			shellIntegrationNonce: instance.shellIntegrationNonce
		};
	}
}

function isDeserializedTerminalEditorInput(obj: unknown): obj is IDeserializedTerminalEditorInput {
	return isObject(obj) && 'id' in obj && 'pid' in obj;
}
