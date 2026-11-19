/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { Emitter, Event } from '../../../base/common/event.js';
import { Disposable, DisposableStore, toDisposable } from '../../../base/common/lifecycle.js';
import { ICodeWindow, ILoadEvent } from '../../window/electron-main/window.js';
import { toWorkspaceIdentifier } from '../../workspace/common/workspace.js';
import { ILocalPtyOwner, ILocalPtyOwnerEpoch } from '../common/terminal.js';

/** Main-document commit and committed-workspace gate for local terminal ports. */
export class LocalPtyOwnerWindow extends Disposable {
	private generation = 1;
	private finishedGeneration: number | undefined;
	private workspaceId: string | undefined;
	private preparing: { generation: number; workspaceId: string | undefined; previous: string | undefined; ambiguous: boolean } | undefined;
	private closed = false;
	private readonly onChange = this._register(new Emitter<void>());

	constructor(private readonly window: ICodeWindow, private readonly publish: (epoch: ILocalPtyOwnerEpoch) => void, private readonly didDispose?: () => void) {
		super();
		const contents = window.win!.webContents;
		this._register(window.onWillLoad(event => this.prepare(event)));
		this._register(Event.fromNodeEventEmitter(contents, 'did-navigate')(() => {
			this.generation++;
			this.finishedGeneration = undefined;
			this.workspaceId = undefined;
			this.publishEpoch();
		}));
		this._register(Event.fromNodeEventEmitter(contents, 'did-finish-load')(() => {
			this.finishedGeneration = this.generation;
			this.finish();
		}));
		// Electron can still report loading at did-finish-load; retry only that observed finish.
		this._register(Event.fromNodeEventEmitter(contents, 'did-stop-loading')(() => this.finish()));
		const failure = (_event: object, _code: number, _description: string, _url: string, isMainFrame: boolean) => {
			if (!isMainFrame || contents.isLoadingMainFrame() || !this.preparing) { return; }
			if (this.preparing.generation === this.generation && !this.preparing.ambiguous) {
				this.workspaceId = this.preparing.previous;
				this.preparing = undefined;
				this.onChange.fire();
			}
		};
		contents.on('did-fail-load', failure);
		contents.on('did-fail-provisional-load', failure);
		this._register(toDisposable(() => {
			contents.removeListener('did-fail-load', failure);
			contents.removeListener('did-fail-provisional-load', failure);
		}));
		this._register(window.onDidClose(() => this.dispose()));
		this._register(window.onDidDestroy(() => this.dispose()));
		if (!contents.isLoadingMainFrame() && window.config) { this.workspaceId = this.committedWorkspace(); }
		this.publishEpoch();
	}

	publishEpoch(): void {
		this.publish({ kind: 'localPtyOwnerEpoch', windowId: this.window.id, generation: this.generation });
	}

	private committedWorkspace(): string {
		return this.window.openedWorkspace?.id ?? toWorkspaceIdentifier(this.window.backupPath, this.window.isExtensionDevelopmentHost).id;
	}

	private prepare(event: ILoadEvent): void {
		this.finishedGeneration = undefined;
		const ambiguous = !!this.preparing;
		this.preparing = { generation: this.generation, workspaceId: event.workspace?.id, previous: this.workspaceId, ambiguous };
		this.workspaceId = undefined;
	}

	private finish(): void {
		const contents = this.window.win?.webContents;
		if (this.closed || this.finishedGeneration !== this.generation || !contents || contents.isDestroyed() || contents.isLoadingMainFrame() || !this.window.config || this.preparing?.ambiguous) { return; }
		if (this.preparing && (this.preparing.generation === this.generation || this.preparing.workspaceId !== this.window.openedWorkspace?.id)) { return; }
		this.workspaceId = this.committedWorkspace();
		this.preparing = undefined;
		this.onChange.fire();
	}

	current(owner: ILocalPtyOwner): boolean {
		const contents = this.window.win?.webContents;
		return !this.closed && !!contents && !contents.isDestroyed() && !contents.isLoadingMainFrame() && !!this.workspaceId
			&& owner.windowId === this.window.id && owner.generation === this.generation && owner.workspaceId === this.workspaceId;
	}

	async acquire(timeoutMilliseconds = 10000): Promise<ILocalPtyOwner | undefined> {
		const getOwner = (): ILocalPtyOwner | undefined => this.workspaceId ? Object.freeze({ windowId: this.window.id, generation: this.generation, workspaceId: this.workspaceId }) : undefined;
		const current = getOwner();
		if (current && this.current(current)) { return current; }
		if (this.closed) { return undefined; }
		return new Promise(resolve => {
			const pending = new DisposableStore();
			const finish = () => {
				const owner = getOwner();
				if (this.closed || owner && this.current(owner)) {
					pending.dispose();
					resolve(this.closed ? undefined : owner);
				}
			};
			pending.add(this.onChange.event(finish));
			const timer = setTimeout(() => { pending.dispose(); resolve(undefined); }, timeoutMilliseconds);
			pending.add(toDisposable(() => clearTimeout(timer)));
		});
	}

	override dispose(): void {
		if (!this.closed) {
			this.closed = true;
			this.workspaceId = undefined;
			this.generation++;
			this.publishEpoch();
			this.onChange.fire();
			this.didDispose?.();
		}
		super.dispose();
	}
}
