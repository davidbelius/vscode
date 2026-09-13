/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

const vscode = require('vscode');

function activate(context) {
	let counter = 0;
	for (const kind of ['bash', 'tmux']) {
		context.subscriptions.push(vscode.window.registerTerminalProfileProvider(
			`contributedProfileFocus.${kind}`, {
				async provideTerminalProfile() {
					const name = `regression-${kind}-${++counter}`;
					return new vscode.TerminalProfile({
						name,
						shellPath: kind === 'bash' ? '/bin/bash' : '/usr/bin/tmux',
						shellArgs: kind === 'bash' ? [] : [
							'new-session', '-A', '-s', `profile-focus-${process.pid}-${counter}`,
							'-c', vscode.workspace.workspaceFolders[0].uri.fsPath
						],
						iconPath: new vscode.ThemeIcon('terminal-bash')
					});
				}
			}
		));
	}
}

module.exports = { activate };
