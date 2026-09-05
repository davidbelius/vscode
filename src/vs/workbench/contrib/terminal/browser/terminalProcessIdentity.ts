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
	if (first.shellIntegrationNonce && second.shellIntegrationNonce) {
		return first.shellIntegrationNonce === second.shellIntegrationNonce;
	}
	if (first.pid && second.pid) {
		return first.pid === second.pid;
	}
	return first.id !== undefined && first.id === second.id;
}
