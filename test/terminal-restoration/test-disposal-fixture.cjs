// Copyright (c) Microsoft Corporation. All rights reserved.
// Licensed under the MIT License.
// Fixture self-test only: does not claim a VS Code product result.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const commands = new Map();
const documents = [];
let closeObserver;
let options;
class Disposable {
	constructor(fn) { this.fn = fn; }
	dispose() { this.fn?.(); this.fn = undefined; }
}
const terminal = { show() {}, dispose() {} };
const api = {
	Disposable,
	TerminalLocation: { Panel: 1 },
	commands: { registerCommand(id, handler) { commands.set(id, handler); return new Disposable(() => commands.delete(id)); } },
	window: {
		terminals: [terminal],
		createTerminal(value) { options = value; return terminal; },
		onDidCloseTerminal(handler) { closeObserver = handler; return new Disposable(() => {}); },
		async showTextDocument() {}
	},
	workspace: { async openTextDocument(value) { documents.push(value); return value; } }
};
const exportsObject = { exports: {} };
vm.runInNewContext(fs.readFileSync(path.join(__dirname, 'fixtures/pseudoterminal-disposal/extension.js'), 'utf8'), {
	require(name) { assert.equal(name, 'vscode'); return api; }, module: exportsObject
});
const context = { subscriptions: [] };
exportsObject.exports.activate(context);
(async () => {
	await commands.get('disposalRegression.report')();
	assert.equal(documents.at(-1).content, 'NO DISPOSAL TERMINALS CREATED');
	commands.get('disposalRegression.create')();
	const subscriptions = ['onDidWrite', 'onDidClose', 'onDidOverrideDimensions', 'onDidChangeName'].map(name => options.pty[name](() => {}));
	options.pty.open();
	await commands.get('disposalRegression.report')();
	assert.match(documents.at(-1).content, /opened=1 closeCalls=0 terminalClosed=false liveTerminal=true/);
	assert.match(documents.at(-1).content, /subscriptions write=1 close=1 dimensions=1 name=1/);
	options.pty.close();
	api.window.terminals = [];
	closeObserver(terminal);
	await commands.get('disposalRegression.report')();
	assert.match(documents.at(-1).content, /opened=1 closeCalls=1 terminalClosed=true liveTerminal=false/);
	assert.match(documents.at(-1).content, /subscriptions write=1 close=1 dimensions=1 name=1/, 'fixture must not hide missing owner disposal');
	subscriptions.forEach(item => item.dispose());
	await commands.get('disposalRegression.report')();
	assert.match(documents.at(-1).content, /subscriptions write=0 close=0 dimensions=0 name=0/);
	context.subscriptions.forEach(item => item.dispose());
	console.log('PASS: fixture exposes retained subscriptions until owner disposal; empty/open/closed/released controls');
})().catch(error => { console.error(error); process.exitCode = 1; });
