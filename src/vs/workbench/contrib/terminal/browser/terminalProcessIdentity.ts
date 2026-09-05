/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

import type { IPtyHostAttachTarget } from '../../../../platform/terminal/common/terminal.js';

/** Returns whether two persistent-process attachment targets identify the same process. */
export function areSamePersistentProcess(first: Partial<IPtyHostAttachTarget> | undefined, second: Partial<IPtyHostAttachTarget> | undefined): boolean {
	if (!first || !second) {
		return false;
	}
	return first.id === second.id ||
		(!!first.pid && first.pid === second.pid) ||
		(!!first.shellIntegrationNonce && first.shellIntegrationNonce === second.shellIntegrationNonce);
}
