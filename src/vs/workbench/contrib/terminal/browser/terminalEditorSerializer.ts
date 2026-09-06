/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { isNumber, isObject } from '../../../../base/common/types.js';
import { IInstantiationService } from '../../../../platform/instantiation/common/instantiation.js';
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
		return {
			id: instance.persistentProcessId!,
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
