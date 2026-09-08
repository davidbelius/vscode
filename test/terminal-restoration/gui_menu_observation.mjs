// Copyright (c) Microsoft Corporation. All rights reserved.
// Licensed under the MIT License.
// Read-only DOM geometry. Selection/activation belongs to OS mouse input.

export function observeCommandPalette(documentRoot) {
	const widget = [...documentRoot.querySelectorAll('.quick-input-widget')]
		.find(element => element.getBoundingClientRect().width > 0 && element.getBoundingClientRect().height > 0);
	if (!widget) {
		return { input: '', rows: [] };
	}
	return {
		input: widget.querySelector('input')?.value || '',
		rows: [...widget.querySelectorAll('.monaco-list-row')].flatMap(element => {
			const rect = element.getBoundingClientRect();
			const label = element.querySelector('.label-name')?.textContent.trim();
			return rect.width > 0 && rect.height > 0 && label ? [{
				label, x: rect.x + rect.width / 2, y: rect.y + rect.height / 2
			}] : [];
		})
	};
}

export function visiblePanelTabs(documentRoot) {
	return [...documentRoot.querySelectorAll('.terminal-tabs-entry')].flatMap(element => {
		const rect = element.getBoundingClientRect();
		return rect.width > 0 && rect.height > 0 ? [{
			label: (element.querySelector('.label-name')?.textContent || element.textContent || '').trim(),
			x: rect.x + rect.width / 3,
			y: rect.y + rect.height / 2
		}] : [];
	});
}

export function observePanelSelection(documentRoot) {
	const tabs = [...documentRoot.querySelectorAll('.terminal-tabs-entry')].flatMap(element => {
		const rect = element.getBoundingClientRect();
		return rect.width > 0 && rect.height > 0 ? [{
			label: (element.querySelector('.label-name')?.textContent || '').trim(),
			active: element.classList.contains('is-active')
		}] : [];
	});
	return { tabs, terminalInputFocused: documentRoot.activeElement?.classList.contains('xterm-helper-textarea') === true };
}

export function visibleTerminalLabels(documentRoot) {
	return [...documentRoot.querySelectorAll('.terminal-tabs-entry,.single-terminal-tab,.editor-group-container .tabs-container .tab')]
		.flatMap(element => {
			const rect = element.getBoundingClientRect();
			if (rect.width <= 0 || rect.height <= 0) {
				return [];
			}
			if (element.classList.contains('single-terminal-tab')) {
				// The single-tab toolbar renders title + separator + description as
				// text/icon nodes, not an IconLabel with a .label-name child.
				// Use rendered text: CSS collapses doubled separator whitespace.
				return [{ kind: 'single', label: element.innerText.trim() }];
			}
			const panel = element.classList.contains('terminal-tabs-entry');
			if (!panel && !element.querySelector('.terminal-tab')) {
				return [];
			}
			return [{ kind: panel ? 'panel' : 'editor', label: element.querySelector('.label-name')?.textContent.trim() ?? null }];
		});
}

export function visibleMenuItems(documentRoot) {
	const roots = [documentRoot];
	const seen = new Set(roots);
	for (const root of roots) {
		for (const element of root.querySelectorAll('*')) {
			if (element.shadowRoot && !seen.has(element.shadowRoot)) {
				seen.add(element.shadowRoot);
				roots.push(element.shadowRoot);
			}
		}
	}
	return roots.flatMap(root => [...root.querySelectorAll('.monaco-menu .action-label')])
		.flatMap(element => {
			const rect = element.getBoundingClientRect();
			return rect.width > 0 && rect.height > 0 ? [{
				label: (element.innerText || element.textContent || '').trim(),
				x: rect.x + rect.width / 2,
				y: rect.y + rect.height / 2
			}] : [];
		});
}
