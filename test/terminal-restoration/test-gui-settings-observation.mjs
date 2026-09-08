// Copyright (c) Microsoft Corporation. All rights reserved.
// Licensed under the MIT License.
import assert from 'node:assert/strict';
import test from 'node:test';
import { observeWorkspaceSetting } from './gui_settings_observation.mjs';

function element(attributes, x, y, width = 20, height = 10) {
	return {
		getAttribute: name => attributes[name] ?? null,
		getBoundingClientRect: () => ({ x: x - width / 2, y: y - height / 2, width, height })
	};
}

function fixture(setting = 'terminal.integrated.enablePersistentSessions') {
	const workspace = element({ 'aria-label': 'Workspace', 'aria-selected': 'false' }, 443, 195);
	const search = element({}, 300, 160);
	search.querySelector = selector => {
		assert.equal(selector, '.view-lines');
		return { textContent: `@id:${setting}` };
	};
	const checkbox = element({ 'aria-label': setting, 'aria-checked': 'true' }, 384, 269);
	const root = element({}, 600, 400);
	const targets = {
		'.search-container .monaco-editor': [search],
		'[role="tab"]': [
			element({ 'aria-label': 'User', 'aria-selected': 'true' }, 180, 195),
			element({ 'aria-label': 'Remote [SSH: archsurface-test]', 'aria-selected': 'false' }, 303, 195), workspace
		],
		'[role="checkbox"]': [checkbox]
	};
	root.querySelectorAll = selector => {
		assert.ok(Object.hasOwn(targets, selector), selector);
		return targets[selector];
	};
	const documentRoot = { querySelectorAll: selector => {
		assert.equal(selector, '.settings-editor');
		return [root];
	} };
	return { documentRoot, targets, workspace };
}

test('remote scope is not Workspace, and client coordinates are not screenshot pixels', () => {
	const { documentRoot } = fixture();
	assert.deepEqual(observeWorkspaceSetting(documentRoot, 'terminal.integrated.enablePersistentSessions'), {
		roots: 1,
		search: [{ x: 300, y: 160, value: '@id:terminal.integrated.enablePersistentSessions' }],
		workspace: [{ x: 443, y: 195, selected: false }],
		checkbox: [{ x: 384, y: 269, checked: true, disabled: false }]
	});
});

test('setting labels are compared as data, never interpolated into a selector', () => {
	const setting = 'quote"[example]';
	const { documentRoot } = fixture(setting);
	assert.equal(observeWorkspaceSetting(documentRoot, setting).checkbox.length, 1);
});

test('hidden duplicates are excluded, visible duplicates stay ambiguous', () => {
	const { documentRoot, targets, workspace } = fixture();
	targets['[role="tab"]'].push(element({ 'aria-label': 'Workspace' }, 443, 195, 0, 0));
	assert.equal(observeWorkspaceSetting(documentRoot, '').workspace.length, 1);
	targets['[role="tab"]'].push(workspace);
	assert.equal(observeWorkspaceSetting(documentRoot, '').workspace.length, 2);
});

test('missing Settings is not treated as a usable observation', () => {
	assert.deepEqual(observeWorkspaceSetting({ querySelectorAll: () => [] }, ''), {
		roots: 0, search: [], workspace: [], checkbox: []
	});
});
