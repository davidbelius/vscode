/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { isNumber, isObject } from '../../../../base/common/types.js';
import { IInstantiationService } from '../../../../platform/instantiation/common/instantiation.js';
import { TitleEventSource } from '../../../../platform/terminal/common/terminal.js';
import { IEditorSerializer } from '../../../common/editor.js';
import { EditorInput } from '../../../common/editor/editorInput.js';
import { ISerializedTerminalEditorInput, ITerminalEditorService, ITerminalInstance, type IDeserializedTerminalEditorInput } from './terminal.js';
import { TerminalEditorInput } from './terminalEditorInput.js';

export class TerminalInputSerializer implements IEditorSerializer {
	private readonly _pendingRevivedInputs = new WeakMap<TerminalEditorInput, string>();

	constructor(
		@ITerminalEditorService private readonly _terminalEditorService: ITerminalEditorService
	) { }

	public canSerialize(editorInput: TerminalEditorInput): editorInput is TerminalEditorInput & { readonly terminalInstance: ITerminalInstance } {
		return (isNumber(editorInput.terminalInstance?.persistentProcessId) && editorInput.terminalInstance.shouldPersist)
			|| this._getPendingRevivedInput(editorInput) !== undefined;
	}

	public serialize(editorInput: TerminalEditorInput): string | undefined {
		const pendingInput = this._getPendingRevivedInput(editorInput);
		if (pendingInput !== undefined) {
			return pendingInput;
		}
		if (!this.canSerialize(editorInput)) {
			return;
		}
		return JSON.stringify(this._toJson(editorInput.terminalInstance));
	}

	public deserialize(instantiationService: IInstantiationService, serializedEditorInput: string): EditorInput | undefined {
		const editorInput = JSON.parse(serializedEditorInput) as unknown;
		if (!isDeserializedTerminalEditorInput(editorInput)) {
			throw new Error(`Could not revive terminal editor input, ${editorInput}`);
		}
		const revivedInput = this._terminalEditorService.reviveInput(editorInput) as TerminalEditorInput;
		const instance = revivedInput.terminalInstance;
		if (instance && !isNumber(instance.persistentProcessId)) {
			// Remote attachment is asynchronous. Saving the editor group before it
			// finishes must not erase an input that was already persisted. Once the
			// process is ready, serialize its authoritative live identity instead.
			this._pendingRevivedInputs.set(revivedInput, serializedEditorInput);
			const clearPendingInput = () => this._pendingRevivedInputs.delete(revivedInput);
			void instance.processReady.then(clearPendingInput, clearPendingInput);
		}
		// Reapply user/API titles after creating the revived instance. The process
		// manager can replace a missing persistent pty with a fresh process before
		// the instance finishes initializing; without restoring the static title
		// here, that process's title can overwrite the persisted editor name.
		if (editorInput.titleSource === TitleEventSource.Api) {
			const instance = (revivedInput as TerminalEditorInput).terminalInstance;
			if (instance) {
				instance.shellLaunchConfig.name = editorInput.title;
				void instance.rename(editorInput.title);
			}
		}
		return revivedInput;
	}

	private _getPendingRevivedInput(editorInput: TerminalEditorInput): string | undefined {
		if (!this._pendingRevivedInputs.has(editorInput)) {
			return undefined;
		}
		const instance = editorInput.terminalInstance;
		if (!instance || editorInput.isDisposed() || instance.isDisposed || instance.shellLaunchConfig.isTransient
			|| (instance.reconnectionProperties && !instance.shouldPersist)
			|| isNumber(instance.persistentProcessId)) {
			return undefined;
		}
		return this._pendingRevivedInputs.get(editorInput);
	}

	private _toJson(instance: ITerminalInstance): ISerializedTerminalEditorInput {
		const shellLaunchConfig = instance.shellLaunchConfig;
		const staticTitle = instance.staticTitle;
		return {
			id: instance.persistentProcessId!,
			pid: instance.processId || 0,
			// A later process/sequence title event can change titleSource while a
			// user rename remains authoritative in staticTitle. Serialize that title
			// as explicit so revival reapplies it to a replacement process.
			title: staticTitle ?? instance.title,
			titleSource: staticTitle !== undefined ? TitleEventSource.Api : instance.titleSource,
			cwd: '',
			icon: instance.icon,
			color: instance.color,
			hasChildProcesses: instance.hasChildProcesses,
			isFeatureTerminal: instance.shellLaunchConfig.isFeatureTerminal,
			hideFromUser: instance.shellLaunchConfig.hideFromUser,
			reconnectionProperties: instance.shellLaunchConfig.reconnectionProperties,
			shellIntegrationNonce: instance.shellIntegrationNonce,
			shellLaunchConfig: {
				// When the revived pty is unavailable, this launch configuration is
				// used to recreate the process. Preserve an explicit editor rename as
				// its initial name instead of reverting to a generated profile name.
				name: staticTitle ?? (instance.titleSource === TitleEventSource.Api ? instance.title : shellLaunchConfig.name),
				executable: shellLaunchConfig.executable,
				args: shellLaunchConfig.args,
				cwd: shellLaunchConfig.cwd,
				env: shellLaunchConfig.env,
				useShellEnvironment: shellLaunchConfig.useShellEnvironment,
				hideFromUser: shellLaunchConfig.hideFromUser,
				reconnectionProperties: shellLaunchConfig.reconnectionProperties,
				type: shellLaunchConfig.type,
				isFeatureTerminal: shellLaunchConfig.isFeatureTerminal,
				forceShellIntegration: shellLaunchConfig.forceShellIntegration,
				tabActions: shellLaunchConfig.tabActions,
				shellIntegrationEnvironmentReporting: shellLaunchConfig.shellIntegrationEnvironmentReporting,
				titleTemplate: shellLaunchConfig.titleTemplate
			}
		};
	}
}

function isDeserializedTerminalEditorInput(obj: unknown): obj is IDeserializedTerminalEditorInput {
	return isObject(obj) && 'id' in obj && 'pid' in obj;
}
