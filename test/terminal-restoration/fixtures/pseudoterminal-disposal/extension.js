// Copyright (c) Microsoft Corporation. All rights reserved.
// Licensed under the MIT License.
const vscode = require('vscode');

function trackedEvent() {
	const listeners = new Set();
	return {
		event(listener, thisArgs, disposables) {
			const entry = { listener, thisArgs };
			listeners.add(entry);
			const disposable = new vscode.Disposable(() => listeners.delete(entry));
			disposables?.push(disposable);
			return disposable;
		},
		fire(value) {
			for (const entry of [...listeners]) {
				entry.listener.call(entry.thisArgs, value);
			}
		},
		count() { return listeners.size; },
		clear() { listeners.clear(); }
	};
}

function activate(context) {
	const records = [];
	context.subscriptions.push(vscode.commands.registerCommand('disposalRegression.create', () => {
		const events = { write: trackedEvent(), close: trackedEvent(), dimensions: trackedEvent(), name: trackedEvent() };
		const record = { name: `disposal-probe-${records.length + 1}`, events, opened: 0, closeCalls: 0, terminalClosed: false };
		records.push(record);
		const terminal = vscode.window.createTerminal({
			name: record.name,
			location: vscode.TerminalLocation.Panel,
			pty: {
				onDidWrite: events.write.event,
				onDidClose: events.close.event,
				onDidOverrideDimensions: events.dimensions.event,
				onDidChangeName: events.name.event,
				open() {
					record.opened++;
					events.write.fire('Disposal regression ready. Close this terminal with its trash button.\r\n');
				},
				close() { record.closeCalls++; },
				handleInput(data) { events.write.fire(data); }
			}
		});
		record.terminal = terminal;
		terminal.show();
	}));
	context.subscriptions.push(vscode.window.onDidCloseTerminal(terminal => {
		const record = records.find(item => item.terminal === terminal);
		if (record) { record.terminalClosed = true; }
	}));
	context.subscriptions.push(vscode.commands.registerCommand('disposalRegression.report', async () => {
		const report = records.map(record => ({
			name: record.name, opened: record.opened, closeCalls: record.closeCalls,
			terminalClosed: record.terminalClosed,
			liveTerminal: vscode.window.terminals.includes(record.terminal),
			subscriptions: Object.fromEntries(Object.entries(record.events).map(([name, event]) => [name, event.count()]))
		}));
		const content = report.map(item => [item.name,
			`opened=${item.opened} closeCalls=${item.closeCalls} terminalClosed=${item.terminalClosed} liveTerminal=${item.liveTerminal}`,
			`subscriptions write=${item.subscriptions.write} close=${item.subscriptions.close} dimensions=${item.subscriptions.dimensions} name=${item.subscriptions.name}`
		].join('\n')).join('\n\n');
		const document = await vscode.workspace.openTextDocument({ language: 'plaintext', content: content || 'NO DISPOSAL TERMINALS CREATED' });
		await vscode.window.showTextDocument(document, { preview: false });
	}));
	context.subscriptions.push(new vscode.Disposable(() => {
		for (const record of records) {
			record.terminal.dispose();
			for (const event of Object.values(record.events)) { event.clear(); }
		}
	}));
}

module.exports = { activate };
