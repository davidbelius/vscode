/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { IEnvironmentMainService } from '../../environment/electron-main/environmentMainService.js';
import { parsePtyHostDebugPort } from '../../environment/node/environmentService.js';
import { ILifecycleMainService } from '../../lifecycle/electron-main/lifecycleMainService.js';
import { ILogService } from '../../log/common/log.js';
import { NullTelemetryService } from '../../telemetry/common/telemetryUtils.js';
import { ILocalPtyOwner, ILocalPtyReloadControl, LocalPtyReloadRenewInterval, IReconnectConstants, TerminalIpcChannels, TerminalSettingId } from '../common/terminal.js';
import { IPtyHostConnection, IPtyHostStarter } from '../node/ptyHost.js';
import { UtilityProcess } from '../../utilityProcess/electron-main/utilityProcess.js';
import { Client as MessagePortClient } from '../../../base/parts/ipc/electron-main/ipc.mp.js';
import { BrowserWindow, IpcMainEvent } from 'electron';
import { validatedIpcMain } from '../../../base/parts/ipc/electron-main/ipcMain.js';
import { Disposable, DisposableStore, toDisposable } from '../../../base/common/lifecycle.js';
import { Emitter } from '../../../base/common/event.js';
import { deepClone } from '../../../base/common/objects.js';
import { isNumber } from '../../../base/common/types.js';
import { IConfigurationService } from '../../configuration/common/configuration.js';
import { Schemas } from '../../../base/common/network.js';
import { IWindowsMainService } from '../../windows/electron-main/windows.js';
import { ProxyChannel } from '../../../base/parts/ipc/common/ipc.js';
import { ICodeWindow, UnloadReason } from '../../window/electron-main/window.js';
import { LocalPtyOwnerWindow } from './localPtyOwnerWindow.js';

interface LocalReloadTransaction {
	readonly windowId: number;
	readonly unloadId: number;
	readonly store: DisposableStore;
	owner?: ILocalPtyOwner;
	control?: ILocalPtyReloadControl;
}

export class ElectronPtyHostStarter extends Disposable implements IPtyHostStarter {

	private utilityProcess: UtilityProcess | undefined = undefined;
	private readonly ownerWindows = new Map<number, LocalPtyOwnerWindow>();
	private reloadControl: ILocalPtyReloadControl | undefined;
	private readonly reloads = new Map<number, LocalReloadTransaction>();

	private readonly _onRequestConnection = this._register(new Emitter<void>());
	readonly onRequestConnection = this._onRequestConnection.event;
	private readonly _onWillShutdown = this._register(new Emitter<void>());
	readonly onWillShutdown = this._onWillShutdown.event;

	constructor(
		private readonly _reconnectConstants: IReconnectConstants,
		@IConfigurationService private readonly _configurationService: IConfigurationService,
		@IEnvironmentMainService private readonly _environmentMainService: IEnvironmentMainService,
		@ILifecycleMainService private readonly _lifecycleMainService: ILifecycleMainService,
		@ILogService private readonly _logService: ILogService,
		@IWindowsMainService private readonly _windowsMainService: IWindowsMainService
	) {
		super();

		this._register(this._lifecycleMainService.onWillShutdown(() => this._onWillShutdown.fire()));
		this._register(this._lifecycleMainService.onWillUnloadWindow(event => {
			if (event.reason !== UnloadReason.RELOAD) {
				const previous = this.reloads.get(event.window.id);
				if (previous) { void this.finishReload(previous, true); }
				return;
			}
			const gate = this.ownerWindows.get(event.window.id);
			if (!this.utilityProcess || !this.reloadControl || !gate) { return; }
			const previous = this.reloads.get(event.window.id);
			if (previous) { previous.store.dispose(); }
			const transaction: LocalReloadTransaction = { windowId: event.window.id, unloadId: event.unloadId, store: new DisposableStore() };
			this.reloads.set(event.window.id, transaction);
			event.join(this.prepareReload(event.window, gate, transaction));
		}));
		this._register(this._lifecycleMainService.onDidFailUnloadWindow(event => {
			const transaction = this.reloads.get(event.window.id);
			if (transaction?.unloadId === event.unloadId) { void this.finishReload(transaction, true); }
		}));
		this._register(toDisposable(() => {
			for (const transaction of this.reloads.values()) { void this.finishReload(transaction, true); }
		}));

		// Listen for new windows to establish connection directly to pty host
		validatedIpcMain.on('vscode:createPtyHostMessageChannel', (e, nonce) => {
			this._onWindowConnection(e, nonce).catch(error => this._logService.warn('Local pty connection failed', error));
		});
		this._register(toDisposable(() => {
			for (const gate of this.ownerWindows.values()) { gate.dispose(); }
			this.ownerWindows.clear();
		}));
		this._register(toDisposable(() => {
			validatedIpcMain.removeHandler('vscode:createPtyHostMessageChannel');
		}));
	}

	start(): IPtyHostConnection {
		this.utilityProcess = new UtilityProcess(this._logService, NullTelemetryService, this._lifecycleMainService);

		const inspectParams = parsePtyHostDebugPort(this._environmentMainService.args, this._environmentMainService.isBuilt);
		const execArgv = inspectParams.port ? [
			'--nolazy',
			`--inspect${inspectParams.break ? '-brk' : ''}=${inspectParams.port}`
		] : undefined;

		this.utilityProcess.start({
			type: 'ptyHost',
			name: 'pty-host',
			entryPoint: 'vs/platform/terminal/node/ptyHostMain',
			execArgv,
			args: ['--logsPath', this._environmentMainService.logsHome.with({ scheme: Schemas.file }).fsPath],
			env: this._createPtyHostConfiguration()
		});

		for (const gate of this.ownerWindows.values()) { gate.publishEpoch(); }
		const port = this.utilityProcess.connect();
		const client = new MessagePortClient(port, 'ptyHost');
		this.reloadControl = ProxyChannel.toService<ILocalPtyReloadControl>(client.getChannel(TerminalIpcChannels.LocalPtyReload));

		const store = new DisposableStore();
		store.add(client);
		store.add(toDisposable(() => {
			this.utilityProcess?.kill();
			this.utilityProcess?.dispose();
			this.utilityProcess = undefined;
			this.reloadControl = undefined;
			for (const transaction of this.reloads.values()) { void this.finishReload(transaction, false); }
		}));

		return {
			client,
			store,
			onDidProcessExit: this.utilityProcess.onExit
		};
	}

	private _createPtyHostConfiguration() {
		this._environmentMainService.unsetSnapExportedVariables();
		const config: { [key: string]: string } = {
			...deepClone(process.env),
			VSCODE_ESM_ENTRYPOINT: 'vs/platform/terminal/node/ptyHostMain',
			VSCODE_PIPE_LOGGING: 'true',
			VSCODE_VERBOSE_LOGGING: 'true', // transmit console logs from server to client,
			VSCODE_RECONNECT_GRACE_TIME: String(this._reconnectConstants.graceTime),
			VSCODE_RECONNECT_SHORT_GRACE_TIME: String(this._reconnectConstants.shortGraceTime),
			VSCODE_RECONNECT_SCROLLBACK: String(this._reconnectConstants.scrollback),
		};
		const simulatedLatency = this._configurationService.getValue(TerminalSettingId.DeveloperPtyHostLatency);
		if (simulatedLatency && isNumber(simulatedLatency)) {
			config.VSCODE_LATENCY = String(simulatedLatency);
		}
		const startupDelay = this._configurationService.getValue(TerminalSettingId.DeveloperPtyHostStartupDelay);
		if (startupDelay && isNumber(startupDelay)) {
			config.VSCODE_STARTUP_DELAY = String(startupDelay);
		}
		this._environmentMainService.restoreSnapExportedVariables();
		return config;
	}

	private async prepareReload(window: ICodeWindow, gate: LocalPtyOwnerWindow, transaction: LocalReloadTransaction): Promise<void> {
		const control = this.reloadControl!;
		transaction.control = control;
		const release = () => { void this.finishReload(transaction, true); };
		transaction.store.add(window.onDidClose(release));
		transaction.store.add(window.onDidDestroy(release));
		const workspaceId = window.openedWorkspace?.id;
		transaction.store.add(window.onWillLoad(event => { if (event.workspace?.id !== workspaceId) { release(); } }));
		const contents = window.win!.webContents;
		const failed = (_event: object, _code: number, _description: string, _url: string, isMainFrame: boolean) => { if (isMainFrame) { release(); } };
		contents.on('did-fail-load', failed); contents.on('did-fail-provisional-load', failed);
		transaction.store.add(toDisposable(() => { contents.removeListener('did-fail-load', failed); contents.removeListener('did-fail-provisional-load', failed); }));
		try {
			const owner = await gate.acquire();
			if (!owner || transaction.store.isDisposed || this.reloads.get(window.id) !== transaction || control !== this.reloadControl || !gate.current(owner)) { throw new Error('Local reload preparation was superseded'); }
			transaction.owner = owner;
			const prepared = await control.prepare(owner, transaction.unloadId);
			if (transaction.store.isDisposed || this.reloads.get(window.id) !== transaction || control !== this.reloadControl) {
				await control.release(owner, transaction.unloadId);
				throw new Error('Local reload preparation was canceled');
			}
			if (!prepared) { await this.finishReload(transaction, false); return; }
			const timer = setInterval(() => {
				if (this.reloads.get(window.id) !== transaction) { return; }
				control.renew(owner, transaction.unloadId).then(renewed => {
					if (!renewed) { void this.finishReload(transaction, false); }
				}, error => { this._logService.warn('Local reload renewal failed', error); void this.finishReload(transaction, true); });
			}, LocalPtyReloadRenewInterval);
			transaction.store.add(toDisposable(() => clearInterval(timer)));
		} catch (error) {
			await this.finishReload(transaction, true);
			throw error;
		}
	}

	private async finishReload(transaction: LocalReloadTransaction, release: boolean): Promise<void> {
		if (this.reloads.get(transaction.windowId) === transaction) { this.reloads.delete(transaction.windowId); }
		transaction.store.dispose();
		if (release && transaction.owner && transaction.control) {
			try { await transaction.control.release(transaction.owner, transaction.unloadId); }
			catch (error) { this._logService.warn('Local reload release failed', error); }
		}
	}

	private async _onWindowConnection(e: IpcMainEvent, nonce: string): Promise<void> {
		this._onRequestConnection.fire();
		const window = e.sender.isDestroyed() ? undefined : BrowserWindow.fromWebContents(e.sender);
		const codeWindow = window && this._windowsMainService.getWindowById(window.id);
		if (!window || window.isDestroyed() || !codeWindow || codeWindow.win !== window) {
			if (!e.sender.isDestroyed()) { e.sender.postMessage('vscode:createPtyHostMessageChannelResult', { nonce, error: 'Local terminal window is unavailable', fatal: true }); }
			return;
		}
		let gate = this.ownerWindows.get(window.id);
		if (!gate) {
			gate = new LocalPtyOwnerWindow(codeWindow, epoch => this.utilityProcess?.postMessage(epoch), () => this.ownerWindows.delete(window.id));
			this.ownerWindows.set(window.id, gate);
		}
		const owner = await gate.acquire();
		const utilityProcess = this.utilityProcess;
		if (!owner || !utilityProcess || !gate.current(owner) || e.sender.isDestroyed() || window.isDestroyed()) {
			if (!e.sender.isDestroyed()) { e.sender.postMessage('vscode:createPtyHostMessageChannelResult', { nonce, error: 'Local terminal owner is not ready', fatal: true }); }
			return;
		}
		const port = utilityProcess.connect({ kind: 'localPtyOwner', owner });
		if (utilityProcess !== this.utilityProcess || !gate.current(owner) || e.sender.isDestroyed() || window.isDestroyed()) {
			port.close();
			if (!e.sender.isDestroyed()) { e.sender.postMessage('vscode:createPtyHostMessageChannelResult', { nonce, error: 'Local terminal connection was superseded', fatal: true }); }
			return;
		}
		// Keep the existing document-specific nonce filter in the preload acquisition path.
		e.sender.postMessage('vscode:createPtyHostMessageChannelResult', nonce, [port]);
	}
}
