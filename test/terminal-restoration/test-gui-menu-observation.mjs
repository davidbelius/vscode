// Copyright (c) Microsoft Corporation. All rights reserved.
// Licensed under the MIT License.
import assert from 'node:assert/strict';
import { visibleMenuItems, visiblePanelTabs } from './gui_menu_observation.mjs';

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
