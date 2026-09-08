// Copyright (c) Microsoft Corporation. All rights reserved.
// Licensed under the MIT License.
// Read-only geometry in browser/client coordinates, never screenshot pixels.

export function observeWorkspaceSetting(documentRoot, setting) {
	const visible = element => {
		const rect = element.getBoundingClientRect();
		return rect.width > 0 && rect.height > 0;
	};
	const point = element => {
		const rect = element.getBoundingClientRect();
		return { x: rect.x + rect.width / 2, y: rect.y + rect.height / 2 };
	};
	const roots = [...documentRoot.querySelectorAll('.settings-editor')].filter(visible);
	if (roots.length !== 1) {
		return { roots: roots.length, search: [], workspace: [], checkbox: [] };
	}
	const root = roots[0];
	return {
		roots: 1,
		search: [...root.querySelectorAll('.search-container .monaco-editor')].filter(visible).map(element => ({
			...point(element), value: (element.querySelector('.view-lines')?.textContent || '').replaceAll('\u00a0', ' ').trim()
		})),
		workspace: [...root.querySelectorAll('[role="tab"]')].filter(element => visible(element) && element.getAttribute('aria-label') === 'Workspace').map(element => ({
			...point(element), selected: element.getAttribute('aria-selected') === 'true'
		})),
		checkbox: [...root.querySelectorAll('[role="checkbox"]')].filter(element => visible(element) && element.getAttribute('aria-label') === setting).map(element => ({
			...point(element), checked: element.getAttribute('aria-checked') === 'true', disabled: element.getAttribute('aria-disabled') === 'true'
		}))
	};
}
