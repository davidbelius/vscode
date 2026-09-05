const vscode = require('vscode');
const crypto = require('crypto');

let sequence = 0;

function activate(context) {
  context.subscriptions.push(vscode.commands.registerCommand('apiTerminalRegression.create', () => {
    const folder = vscode.workspace.workspaceFolders?.[0];
    if (!folder) {
      throw new Error('Open a workspace folder before creating the regression terminal.');
    }
    const cwd = folder.uri.fsPath;
    const hash = crypto.createHash('sha256').update(cwd).digest('hex').slice(0, 8);
    const session = `handofftest-${hash}-${process.pid}-${Date.now()}-${++sequence}`;
    vscode.window.createTerminal({
      name: `api-regression-${sequence}`,
      shellPath: '/usr/bin/tmux',
      shellArgs: ['new-session', '-A', '-s', session, '-c', cwd],
      cwd,
      iconPath: new vscode.ThemeIcon('terminal-bash'),
    }).show();
  }));
}

module.exports = { activate };
