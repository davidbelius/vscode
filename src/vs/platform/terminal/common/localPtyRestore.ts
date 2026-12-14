/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *  Licensed under the MIT License. See License.txt in the project root for license information.
 *--------------------------------------------------------------------------------------------*/

/** Settle local restore consumers before releasing the unclaimed owner generation. */
export async function completeLocalPtyRestore(
	recreation: Iterable<PromiseLike<unknown> | undefined>,
	editorRegistration: Promise<void>,
	claims: () => Iterable<Promise<void>>,
	complete: () => Promise<void>
): Promise<void> {
	await Promise.allSettled(recreation);
	await Promise.allSettled([editorRegistration]);
	await Promise.allSettled(claims());
	await complete();
}
