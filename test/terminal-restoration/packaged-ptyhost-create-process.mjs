#!/usr/bin/env node
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const [serverRoot, sourceOut, mode] = process.argv.slice(2);
if (!serverRoot || !sourceOut) {
  throw new Error('usage: packaged-ptyhost-create-process.mjs SERVER_ROOT VSCODE_SOURCE_OUT');
}

const ipcModule = await import(pathToFileURL(path.join(sourceOut, 'vs/base/parts/ipc/node/ipc.cp.js')));
const commonIpc = await import(pathToFileURL(path.join(sourceOut, 'vs/base/parts/ipc/common/ipc.js')));
const bootstrapFork = path.join(serverRoot, 'out/bootstrap-fork.js');
const logsPath = path.join(process.env.HOME, '.local/state/vscode-packaged-ptyhost-test/logs');
const nlsConfig = JSON.stringify({
  userLocale: 'en',
  osLocale: 'en',
  resolvedLanguage: 'en',
  defaultMessagesFile: path.join(serverRoot, 'out/nls.messages.json'),
  locale: 'en',
  availableLanguages: {}
});

const client = new ipcModule.Client(bootstrapFork, {
  serverName: 'Packaged Pty Host Regression Test',
  args: ['--type=ptyHost', '--logsPath', logsPath],
  env: {
    VSCODE_ESM_ENTRYPOINT: 'vs/platform/terminal/node/ptyHostMain',
    VSCODE_NLS_CONFIG: nlsConfig,
    VSCODE_PIPE_LOGGING: 'true',
    VSCODE_VERBOSE_LOGGING: 'true',
    VSCODE_RECONNECT_GRACE_TIME: '0',
    VSCODE_RECONNECT_SHORT_GRACE_TIME: '0',
    VSCODE_RECONNECT_SCROLLBACK: '100'
  },
  timeout: 15000
});

const service = commonIpc.ProxyChannel.toService(client.getChannel('ptyHost'));
// A real terminal consumer keeps a data subscription for the entire session.
// Without it, IPC Client schedules idle disposal after createProcess; the
// subsequent listProcesses cancels that unobserved idle-delayer promise and
// raw Node exits on an unhandled cancellation before the assertion can run.
const dataSubscription = service.onProcessData(() => {});
const timeout = async (promise, label) => {
  let timer;
  try {
    return await Promise.race([
      promise,
      new Promise((_, reject) => { timer = setTimeout(() => reject(new Error(`${label} timed out`)), 10000); })
    ]);
  } finally {
    clearTimeout(timer);
  }
};

try {
  const shellLaunchConfig = {
    executable: '/bin/sh',
    args: ['-c', 'printf packaged-ptyhost-ok; sleep 30'],
    name: 'packaged-profile-name',
    cwd: process.cwd(),
    shellIntegrationEnvironmentReporting: false
  };
  const id = await timeout(service.createProcess(
    shellLaunchConfig,
    process.cwd(), 80, 24, '11', process.env, process.env,
    {
      shellIntegration: { enabled: false, suggestEnabled: false, nonce: '' },
      windowsUseConptyDll: false,
      environmentVariableCollections: undefined,
      workspaceFolder: undefined,
      isScreenReaderOptimized: false
    },
    mode === '--require-profile', 'packaged-ptyhost-test', 'packaged-ptyhost-test'
  ), 'createProcess');
  console.log(`PASS: packaged pty host answered createProcess for process ${id}`);
  if (mode === '--require-profile') {
    const processes = await timeout(service.listProcesses(), 'listProcesses');
    const details = processes.find(process => process.id === id);
    if (!details) {
      throw new Error(`persistent process ${id} was not returned by listProcesses`);
    }
    if (JSON.stringify(details.shellLaunchConfig) !== JSON.stringify(shellLaunchConfig)) {
      throw new Error(`shellLaunchConfig payload mismatch: ${JSON.stringify(details.shellLaunchConfig)}`);
    }
    console.log(`PASS: packaged pty host returned the original shellLaunchConfig for process ${id}`);
  }
} finally {
  client.dispose();
  dataSubscription.dispose();
}
