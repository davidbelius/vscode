/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import { deepStrictEqual, strictEqual } from 'assert';
import { Emitter, Event } from '../../../../../base/common/event.js';
import { Schemas } from '../../../../../base/common/network.js';
import { OperatingSystem } from '../../../../../base/common/platform.js';
import { URI } from '../../../../../base/common/uri.js';
import { ensureNoDisposablesAreLeakedInTestSuite } from '../../../../../base/test/common/utils.js';
import { IConfigurationService, type IConfigurationChangeEvent } from '../../../../../platform/configuration/common/configuration.js';
import { TestConfigurationService } from '../../../../../platform/configuration/test/common/testConfigurationService.js';
import { ITerminalChildProcess, ProcessPropertyType, TitleEventSource, type IProcessPropertyMap, type IShellLaunchConfig, type ITerminalBackend } from '../../../../../platform/terminal/common/terminal.js';
import { ITerminalInstanceService, ITerminalService } from '../../browser/terminal.js';
import { TerminalProcessManager } from '../../browser/terminalProcessManager.js';
import { IEnvironmentVariableService } from '../../common/environmentVariable.js';
import { workbenchInstantiationService } from '../../../../test/browser/workbenchTestServices.js';
import { IRemoteAgentService } from '../../../../services/remote/common/remoteAgentService.js';
import { IPathService } from '../../../../services/path/common/pathService.js';

function listenerCount(emitter: Emitter<unknown>): number {
	return (emitter as unknown as { _size: number })._size ?? 0;
}

class TestTerminalChildProcess implements ITerminalChildProcess {
	id: number = 0;
	get capabilities() { return []; }
	constructor(
		readonly shouldPersist: boolean
	) {
	}
	updateProperty(property: any, value: any): Promise<void> {
		throw new Error('Method not implemented.');
	}

	readonly onProcessOverrideDimensions?: Event<any> | undefined;
	readonly onProcessResolvedShellLaunchConfig?: Event<any> | undefined;
	readonly onDidChangeHasChildProcesses?: Event<any> | undefined;

	onDidChangeProperty = Event.None;
	onProcessData = Event.None;
	onProcessExit = Event.None;
	onProcessReady = Event.None;
	onProcessTitleChanged = Event.None;
	onProcessShellTypeChanged = Event.None;
	async start(): Promise<undefined> { return undefined; }
	shutdown(immediate: boolean): void { }
	input(data: string): void { }
	sendSignal(signal: string): void { }
	resize(cols: number, rows: number): void { }
	clearBuffer(): void { }
	acknowledgeDataEvent(charCount: number): void { }
	async setUnicodeVersion(version: '6' | '11'): Promise<void> { }
	async getInitialCwd(): Promise<string> { return ''; }
	async getCwd(): Promise<string> { return ''; }
	async processBinary(data: string): Promise<void> { }
	refreshProperty(property: any): Promise<any> { return Promise.resolve(''); }
}

class TestTerminalInstanceService implements Partial<ITerminalInstanceService> {
	readonly ptyHostRestartEmitter = new Emitter<void>();
	lastCreatedShellLaunchConfig: any;
	readonly attachToProcessCalls: number[] = [];
	readonly attachToRevivedProcessCalls: number[] = [];
	async getBackend() {
		return {
			onPtyHostExit: Event.None,
			onPtyHostUnresponsive: Event.None,
			onPtyHostResponsive: Event.None,
			onPtyHostRestart: this.ptyHostRestartEmitter.event,
			onDidMoveWindowInstance: Event.None,
			onDidRequestDetach: Event.None,
			createProcess: (
				shellLaunchConfig: any,
				cwd: string,
				cols: number,
				rows: number,
				unicodeVersion: '6' | '11',
				env: any,
				options: any,
				shouldPersist: boolean
			) => {
				this.lastCreatedShellLaunchConfig = { ...shellLaunchConfig };
				return new TestTerminalChildProcess(shouldPersist);
			},
			attachToProcess: (id: number) => { this.attachToProcessCalls.push(id); return Promise.resolve(undefined); },
			attachToRevivedProcess: (id: number) => { this.attachToRevivedProcessCalls.push(id); return Promise.resolve(undefined); },
			getLatency: () => Promise.resolve([]),
			getShellEnvironment: () => Promise.resolve({})
		} as unknown as ITerminalBackend;
	}
}

suite('Workbench - TerminalProcessManager', () => {
	let manager: TerminalProcessManager;
	let terminalInstanceService: TestTerminalInstanceService;
	let environmentVariableService: IEnvironmentVariableService;

	const store = ensureNoDisposablesAreLeakedInTestSuite();

	setup(async () => {
		const instantiationService = workbenchInstantiationService(undefined, store);
		const configurationService = instantiationService.get(IConfigurationService) as TestConfigurationService;
		await configurationService.setUserConfiguration('editor', { fontFamily: 'foo' });
		await configurationService.setUserConfiguration('terminal', {
			integrated: {
				fontFamily: 'bar',
				enablePersistentSessions: true,
				shellIntegration: {
					enabled: false
				}
			}
		});
		configurationService.onDidChangeConfigurationEmitter.fire({
			affectsConfiguration: () => true,
		} satisfies Partial<IConfigurationChangeEvent> as unknown as IConfigurationChangeEvent);
		terminalInstanceService = new TestTerminalInstanceService();
		store.add(terminalInstanceService.ptyHostRestartEmitter);
		instantiationService.stub(ITerminalInstanceService, terminalInstanceService);
		instantiationService.stub(ITerminalService, { setNextCommandId: async () => { } } as Partial<ITerminalService>);
		environmentVariableService = instantiationService.get(IEnvironmentVariableService);

		manager = store.add(instantiationService.createInstance(TerminalProcessManager, 1, undefined, undefined, undefined));
	});

	test('does not accumulate environment variable collection listeners when relaunching', async () => {
		const changeCollectionsEmitter = (environmentVariableService as unknown as { _onDidChangeCollections: Emitter<unknown> })._onDidChangeCollections;
		const initialListenerCount = listenerCount(changeCollectionsEmitter);

		await manager.createProcess({}, 80, 24, false);
		strictEqual(listenerCount(changeCollectionsEmitter), initialListenerCount + 1);

		for (let i = 0; i < 3; i++) {
			await manager.relaunch({}, 80, 24, false);
			strictEqual(listenerCount(changeCollectionsEmitter), initialListenerCount + 1);
		}
	});

	test('missing restored panel process relaunches its resolved profile command', async () => {
		await manager.createProcess({
			attachPersistentProcess: {
				id: 41,
				findRevivedId: true,
				shellLaunchConfig: {
					name: 'kept-name',
					executable: '/usr/bin/tmux',
					args: ['attach-session', '-t', '=ts-test-41'],
					cwd: '/workspace'
				}
			} as any
		}, 80, 24, false);

		strictEqual(terminalInstanceService.lastCreatedShellLaunchConfig.executable, '/usr/bin/tmux');
		deepStrictEqual(terminalInstanceService.lastCreatedShellLaunchConfig.args, ['attach-session', '-t', '=ts-test-41']);
		strictEqual(terminalInstanceService.lastCreatedShellLaunchConfig.name, 'kept-name');
	});

	test('remote restored process resolves its revived id before falling back', async () => {
		const instantiationService = workbenchInstantiationService(undefined, store);
		instantiationService.stub(ITerminalInstanceService, terminalInstanceService);
		instantiationService.stub(ITerminalService, { setNextCommandId: async () => { } } as Partial<ITerminalService>);
		instantiationService.stub(IRemoteAgentService, {
			getEnvironment: async () => ({ userHome: URI.file('/home/test'), os: OperatingSystem.Linux })
		} as Partial<IRemoteAgentService>);
		instantiationService.stub(IPathService, { userHome: async () => URI.file('/home/test') } as Partial<IPathService>);
		const remoteManager = store.add(instantiationService.createInstance(
			TerminalProcessManager, 2, URI.parse('vscode-remote://ssh-remote+test/workspace'), undefined, undefined));

		await remoteManager.createProcess({
			attachPersistentProcess: { id: 999999, findRevivedId: true }
		} as any, 80, 24, false);

		deepStrictEqual(terminalInstanceService.attachToRevivedProcessCalls, [999999]);
		deepStrictEqual(terminalInstanceService.attachToProcessCalls, []);
	});

	for (const remote of [false, true]) {
		test(`successful ${remote ? 'remote' : 'local'} reattachment restores original launch metadata before a later relaunch`, async () => {
			const original: IShellLaunchConfig = {
				executable: '/usr/bin/tmux', args: ['new-session', '-A', '-s', 'original-profile'],
				cwd: '/workspace', env: { ORIGINAL_PROFILE_MARKER: 'retained' }, useShellEnvironment: false
			};
			const attached = new class extends TestTerminalChildProcess {
				override async refreshProperty<T extends ProcessPropertyType>(type: T): Promise<IProcessPropertyMap[T]> {
					return (type === ProcessPropertyType.ResolvedShellLaunchConfig ? original : '') as IProcessPropertyMap[T];
				}
			}(true);
			const backend = await terminalInstanceService.getBackend();
			let attachments = 0;
			let creations = 0;
			backend.attachToProcess = async () => { attachments++; return attached; };
			backend.createProcess = async () => { creations++; return new TestTerminalChildProcess(true); };
			terminalInstanceService.getBackend = async () => backend;
			let restoredManager = manager;
			if (remote) {
				const instantiationService = workbenchInstantiationService(undefined, store);
				instantiationService.stub(ITerminalInstanceService, terminalInstanceService);
				instantiationService.stub(ITerminalService, { setNextCommandId: async () => { } } as Partial<ITerminalService>);
				instantiationService.stub(IRemoteAgentService, {
					getEnvironment: async () => ({ userHome: URI.file('/home/test'), os: OperatingSystem.Linux })
				} as Partial<IRemoteAgentService>);
				instantiationService.stub(IPathService, { userHome: async () => URI.file('/home/test') } as Partial<IPathService>);
				restoredManager = store.add(instantiationService.createInstance(
					TerminalProcessManager, 2, URI.parse('vscode-remote://ssh-remote+test/workspace'), undefined, undefined));
			}
			// Restored UI config can already contain defaults from shell-integration
			// setup. The successful attachment must publish the authoritative profile
			// back to the instance, not silently retain those unrelated defaults.
			const restored: IShellLaunchConfig = {
				executable: '/bin/bash', args: [], name: 'a',
				attachPersistentProcess: {
					id: 41, pid: 101, title: 'a', titleSource: TitleEventSource.Api,
					cwd: '/workspace', hasChildProcesses: false, shellIntegrationNonce: ''
				}
			};
			let resolved: IShellLaunchConfig | undefined;
			store.add(restoredManager.onDidChangeProperty(({ type, value }) => {
				if (type === ProcessPropertyType.ResolvedShellLaunchConfig) {
					resolved = value as IShellLaunchConfig;
				}
			}));
			await restoredManager.createProcess(restored, 80, 24, false);
			strictEqual(attachments, 1);
			strictEqual(creations, 0, 'reattachment must not create a replacement process');
			deepStrictEqual(resolved, original, 'the instance must receive original launch metadata for relaunch and serialization');
		});
	}

	suite('reattachment metadata safeguards', () => {
		const restoredConfig = (): IShellLaunchConfig => ({
			executable: '/bin/bash', name: 'a',
			attachPersistentProcess: {
				id: 41, pid: 101, title: 'a', titleSource: TitleEventSource.Api,
				cwd: '/workspace', shellIntegrationNonce: ''
			}
		});

		async function configureBackend(process: ITerminalChildProcess): Promise<void> {
			const backend = await terminalInstanceService.getBackend();
			backend.attachToProcess = async () => process;
			backend.createProcess = async () => process;
			terminalInstanceService.getBackend = async () => backend;
		}

		for (const response of [undefined, 'bash', {}, 'unsupported']) {
			test(`unavailable legacy metadata does not prevent attachment (${JSON.stringify(response)})`, async () => {
				let starts = 0;
				const process = new class extends TestTerminalChildProcess {
					override async refreshProperty<T extends ProcessPropertyType>(): Promise<IProcessPropertyMap[T]> {
						if (response === 'unsupported') { throw new Error('unsupported property'); }
						return response as unknown as IProcessPropertyMap[T];
					}
					override async start(): Promise<undefined> { starts++; return undefined; }
				}(true);
				await configureBackend(process);
				let metadataEvents = 0;
				store.add(manager.onDidChangeProperty(e => { if (e.type === ProcessPropertyType.ResolvedShellLaunchConfig) { metadataEvents++; } }));
				const config = restoredConfig();
				await manager.createProcess(config, 80, 24, false);
				strictEqual(starts, 1);
				strictEqual(metadataEvents, 0);
				strictEqual(config.name, 'a');
			});
		}

		test('a new process is not queried for reattachment metadata', async () => {
			let requests = 0;
			await configureBackend(new class extends TestTerminalChildProcess {
				override async refreshProperty<T extends ProcessPropertyType>(): Promise<IProcessPropertyMap[T]> { requests++; return undefined as unknown as IProcessPropertyMap[T]; }
			}(true));
			await manager.createProcess({ executable: '/bin/bash' }, 80, 24, false);
			strictEqual(requests, 0);
		});

		test('metadata is published before start and URI-valued cwd survives IPC', async () => {
			const sequence: string[] = [];
			await configureBackend(new class extends TestTerminalChildProcess {
				override async refreshProperty<T extends ProcessPropertyType>(): Promise<IProcessPropertyMap[T]> {
					return { executable: '/usr/bin/tmux', cwd: URI.file('/workspace').toJSON() } as unknown as IProcessPropertyMap[T];
				}
				override async start(): Promise<undefined> { sequence.push('start'); return undefined; }
			}(true));
			store.add(manager.onDidChangeProperty(e => {
				if (e.type === ProcessPropertyType.ResolvedShellLaunchConfig) {
					sequence.push('metadata');
					const config = e.value as IShellLaunchConfig;
					if (!URI.isUri(config.cwd)) { throw new Error('resolved cwd must be revived as a URI'); }
					strictEqual(config.cwd.toString(), URI.file('/workspace').toString());
				}
			}));
			await manager.createProcess(restoredConfig(), 80, 24, false);
			deepStrictEqual(sequence, ['metadata', 'start']);
		});

		test('disposal while fetching metadata does not publish or start the old process', async () => {
			let starts = 0;
			let metadataEvents = 0;
			await configureBackend(new class extends TestTerminalChildProcess {
				override async refreshProperty<T extends ProcessPropertyType>(): Promise<IProcessPropertyMap[T]> {
					await Promise.resolve();
					manager.dispose();
					return { executable: '/usr/bin/tmux' } as IProcessPropertyMap[T];
				}
				override async start(): Promise<undefined> { starts++; return undefined; }
			}(true));
			store.add(manager.onDidChangeProperty(e => { if (e.type === ProcessPropertyType.ResolvedShellLaunchConfig) { metadataEvents++; } }));
			await manager.createProcess(restoredConfig(), 80, 24, false);
			strictEqual(starts, 0);
			strictEqual(metadataEvents, 0);
		});
	});

	suite('process persistence', () => {
		suite('local', () => {
			test('regular terminal should persist', async () => {
				const p = await manager.createProcess({
				}, 1, 1, false);
				strictEqual(p, undefined);
				strictEqual(manager.shouldPersist, true);
			});
			test('task terminal should not persist', async () => {
				const p = await manager.createProcess({
					isFeatureTerminal: true
				}, 1, 1, false);
				strictEqual(p, undefined);
				strictEqual(manager.shouldPersist, false);
			});
		});
		suite('remote', () => {
			const remoteCwd = URI.from({
				scheme: Schemas.vscodeRemote,
				path: 'test/cwd'
			});

			test('regular terminal should persist', async () => {
				const p = await manager.createProcess({
					cwd: remoteCwd
				}, 1, 1, false);
				strictEqual(p, undefined);
				strictEqual(manager.shouldPersist, true);
			});
			test('task terminal should not persist', async () => {
				const p = await manager.createProcess({
					isFeatureTerminal: true,
					cwd: remoteCwd
				}, 1, 1, false);
				strictEqual(p, undefined);
				strictEqual(manager.shouldPersist, false);
			});
		});
	});

	suite('pty host restart', () => {
		async function fireRestartAndCaptureData(os: OperatingSystem, rows: number): Promise<string> {
			await manager.createProcess({}, 80, rows, false);
			manager.os = os;
			let captured: string | undefined;
			store.add(manager.onProcessData(e => captured = e.data));
			terminalInstanceService.ptyHostRestartEmitter.fire();
			return captured!;
		}

		test('appends viewport-clearing newlines and ESC[H on Windows', async () => {
			const data = await fireRestartAndCaptureData(OperatingSystem.Windows, 24);
			deepStrictEqual(
				{ endsWithViewportClear: data.endsWith('\r\n'.repeat(23) + '\x1b[H') },
				{ endsWithViewportClear: true }
			);
		});

		test('does not append viewport-clearing sequence on non-Windows', async () => {
			const data = await fireRestartAndCaptureData(OperatingSystem.Linux, 24);
			deepStrictEqual(
				{ containsCursorHome: data.includes('\x1b[H') },
				{ containsCursorHome: false }
			);
		});

		test('does not append viewport-clearing sequence on Windows when rows is 0', async () => {
			const data = await fireRestartAndCaptureData(OperatingSystem.Windows, 0);
			deepStrictEqual(
				{ containsCursorHome: data.includes('\x1b[H') },
				{ containsCursorHome: false }
			);
		});
	});
});
