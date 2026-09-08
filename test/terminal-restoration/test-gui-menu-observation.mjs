// Copyright (c) Microsoft Corporation. All rights reserved.
// Licensed under the MIT License.
import assert from 'node:assert/strict';
import { observeCommandPalette, observePanelSelection, visibleMenuItems, visiblePanelTabs, visibleTerminalLabels } from './gui_menu_observation.mjs';

const item = (label, width = 100) => ({
	textContent: label,
	getBoundingClientRect: () => ({ x: 10, y: 20, width, height: 40 })
});
const root = (items = [], hosts = []) => ({
	querySelectorAll: selector => selector === '*' ? hosts : items
});
const expected = [{ label: 'Persistent Session', x: 60, y: 40 }];
assert.deepEqual(visibleMenuItems(root([item('Persistent Session')])), expected);
const shadow = root([item('Persistent Session'), item('hidden', 0)]);
assert.deepEqual(visibleMenuItems(root([], [{ shadowRoot: shadow }])), expected);
const nested = root([], [{ shadowRoot: root([], [{ shadowRoot: shadow }]) }]);
assert.deepEqual(visibleMenuItems(nested), expected);
assert.deepEqual(visibleMenuItems(root([], [{ shadowRoot: shadow }, { shadowRoot: shadow }])), expected);
assert.deepEqual(visibleMenuItems(root()), []);
console.log('PASS: light DOM, shadow DOM, nested roots, duplicate roots, and absent menu (5 cases)');
const panel = (label, width = 120) => ({
	textContent: label + 'workspace description',
	querySelector: () => ({ textContent: label }),
	getBoundingClientRect: () => ({ x: 10, y: 20, width, height: 40 })
});
assert.deepEqual(visiblePanelTabs(root([panel('a'), panel('hidden', 0)])), [{ label: 'a', x: 50, y: 40 }]);
assert.deepEqual(visiblePanelTabs(root([{ ...panel(''), textContent: '' }])), [{ label: '', x: 50, y: 40 }]);
console.log('PASS: visible panel labels exclude hidden templates, not visible blank names (2 cases)');

const row = (label, width = 100) => ({
	textContent: label + 'Ctrl+Xsimilar commands',
	querySelector: () => ({ textContent: label }),
	getBoundingClientRect: () => ({ x: 10, y: 20, width, height: 40 })
});
const widget = (rows, width = 300) => ({
	getBoundingClientRect: () => ({ width, height: 100 }),
	querySelector: () => ({ value: '>Create New Terminal (With Profile)' }),
	querySelectorAll: () => rows
});
const palette = { querySelectorAll: () => [widget([row('hidden')], 0),
	widget([row('Create New Terminal (With Profile)'), row('hidden', 0)])] };
assert.deepEqual(observeCommandPalette(palette), {
	input: '>Create New Terminal (With Profile)',
	rows: [{ label: 'Create New Terminal (With Profile)', x: 60, y: 40 }]
});
assert.deepEqual(observeCommandPalette({ querySelectorAll: () => [] }), { input: '', rows: [] });
console.log('PASS: palette labels exclude keybindings/separators/hidden rows; absent palette (2 cases)');

const terminalLabel = (kind, label, width = 100) => ({
	textContent: kind === 'single' ? label : label + 'workspace',
	innerText: label,
	classList: { contains: value => value === (kind === 'single' ? 'single-terminal-tab' : kind === 'panel' ? 'terminal-tabs-entry' : 'tab') },
	querySelector: selector => selector === '.terminal-tab' ? (kind === 'editor' ? {} : null) :
		selector === '.label-name' && kind !== 'single' ? { textContent: label } : null,
	getBoundingClientRect: () => ({ width, height: 20 })
});
assert.deepEqual(visibleTerminalLabels(root([terminalLabel('single', 'a - workspace')])), [{ kind: 'single', label: 'a - workspace' }]);
assert.deepEqual(visibleTerminalLabels(root([{ ...terminalLabel('single', 'a - workspace'), textContent: 'a  -  workspace' }])),
	[{ kind: 'single', label: 'a - workspace' }]);
assert.deepEqual(visibleTerminalLabels(root([terminalLabel('panel', 'a'), terminalLabel('editor', 'b')])),
	[{ kind: 'panel', label: 'a' }, { kind: 'editor', label: 'b' }]);
assert.deepEqual(visibleTerminalLabels(root([terminalLabel('file', 'README.md'), terminalLabel('editor', 'hidden', 0)])), []);
assert.deepEqual(visibleTerminalLabels(root([terminalLabel('panel', '')])), [{ kind: 'panel', label: '' }]);
assert.deepEqual(visibleTerminalLabels(root([terminalLabel('single', 'bash - workspace')])), [{ kind: 'single', label: 'bash - workspace' }]);
console.log('PASS: exact rendered single-toolbar, panel and editor labels; collapsed whitespace; hidden/nonterminal tabs excluded, blank/wrong names retained (6 cases)');

// The operator's discarded ad-hoc innerText reader included the icon's leading
// spacer. Require the same label-only observer in manual controls and matrices.
const decoratedPanelRows = ['bash', 'a', 'b'].map(label => ({
	...terminalLabel('panel', label), innerText: ` ${label}`
}));
assert.notDeepEqual(decoratedPanelRows.map(element => element.innerText), ['bash', 'a', 'b']);
assert.deepEqual(visibleTerminalLabels(root(decoratedPanelRows)),
	['bash', 'a', 'b'].map(label => ({ kind: 'panel', label })));
console.log('PASS: operator panel icon whitespace uses the shared exact-label contract (1 case)');

const selectionRow = (label, active, width = 120) => ({
	...panel(label, width), classList: { contains: value => value === 'is-active' && active }
});
const selectionDocument = (rows, inputFocused) => ({
	querySelectorAll: () => rows,
	activeElement: { classList: { contains: value => value === 'xterm-helper-textarea' && inputFocused } }
});
for (const [active, focused] of [[false, false], [true, false], [false, true], [true, true]]) {
	assert.deepEqual(observePanelSelection(selectionDocument([
		selectionRow('old', !active), selectionRow('new', active), selectionRow('hidden', true, 0)
	], focused)), { tabs: [{ label: 'old', active: !active }, { label: 'new', active }], terminalInputFocused: focused });
}
assert.deepEqual(observePanelSelection({ querySelectorAll: () => [], activeElement: null }), { tabs: [], terminalInputFocused: false });
console.log('PASS: distinguish previous/new selection from actual terminal keyboard focus, excluding hidden rows (5 cases)');
