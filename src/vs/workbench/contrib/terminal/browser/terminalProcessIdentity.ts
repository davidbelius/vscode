/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

interface IPersistentProcessIdentity {
	readonly id?: number;
	readonly pid?: number;
	readonly shellIntegrationNonce?: string;
}

/** Returns whether two persistent-process attachment targets identify the same process. */
export function areSamePersistentProcess(first: IPersistentProcessIdentity | undefined, second: IPersistentProcessIdentity | undefined): boolean {
	if (!first || !second) {
		return false;
	}
	return first.id === second.id ||
		(!!first.pid && first.pid === second.pid) ||
		(!!first.shellIntegrationNonce && first.shellIntegrationNonce === second.shellIntegrationNonce);
}
