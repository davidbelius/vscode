import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { stripTypeScriptTypes } from 'node:module';

function definition(source, anchor, end) {
	const begin = source.indexOf(anchor);
	const finish = source.indexOf(end, begin + anchor.length);
	assert(begin >= 0 && finish > begin, anchor);
	return source.slice(begin, finish + end.length);
}

const decorators = readFileSync('src/vs/base/common/decorators.ts', 'utf8');
const service = readFileSync('src/vs/workbench/contrib/terminal/browser/terminalService.ts', 'utf8');
const pty = readFileSync('src/vs/platform/terminal/node/ptyService.ts', 'utf8');
assert(service.includes('@debounce(500)\n\tprivate _updateTitle('), 'Expected the baseline title debounce');
const helperSource = definition(decorators, 'function createDecorator(', '\n}') +
	'\n' + definition(decorators, 'function debounce<T>', '\n}');
const buildDebounce = Function('setTimeout', 'clearTimeout', stripTypeScriptTypes(helperSource) + '\nreturn debounce;');
const api = { Api: 0 };
const interaction = { None: 'None', Session: 'Session' };
function classFrom(methods, dependencies) {
	const names = Object.keys(dependencies);
	const source = stripTypeScriptTypes('class Probe {\n' + methods.join('\n') + '\n}');
	return Function(...names, source + '\nreturn Probe;')(...Object.values(dependencies));
}
const Client = classFrom([definition(service, '\tprivate _updateTitle(', '\n\t}')], { TitleEventSource: api });
const Pty = classFrom([
	definition(pty, '\tsetTitle(title: string, titleSource:', '\n\t}'),
	definition(pty, '\tasync detach(forcePersist?: boolean)', '\n\t}')
], { TitleEventSource: api, InteractionState: interaction });

async function simulate(separation) {
	let now = 0;
	let nextTimer = 0;
	const timers = new Map();
	const debounce = buildDebounce((fn, delay) => {
		timers.set(++nextTimer, { fn, due: now + delay });
		return nextTimer;
	}, id => timers.delete(id));
	function advance(to) {
		for (;;) {
			const earliest = [...timers].sort((a, b) => a[1].due - b[1].due)[0];
			if (!earliest || earliest[1].due > to) {
				break;
			}
			const [id, { fn, due }] = earliest;
			now = due;
			timers.delete(id);
			fn();
		}
		now = to;
	}
	const sent = [];
	const kept = new Map();
	const terminals = [6, 7].map(id => ({
		shellLaunchConfig: {}, persistentProcessId: id, title: 'bash', staticTitle: 'bash'
	}));
	const remote = new Map(terminals.map(({ persistentProcessId: id }) => [id, Object.assign(new Pty(), {
		shouldPersistTerminal: true,
		_interactionState: { value: interaction.None, setValue(value) { this.value = value; } },
		_serializer: { freeRawReviveBuffer() {} },
		_disconnectRunner1: { schedule() { kept.set(id, true); } },
		shutdown() { kept.set(id, false); }
	})]));
	const client = Object.assign(new Client(), {
		_terminalConfigurationService: { config: { enablePersistentSessions: true } },
		_primaryBackend: {
			updateTitle(id, title, source) {
				sent.push([id, title]);
				remote.get(id).setTitle(title, source);
			}
		}
	});
	const descriptor = Object.getOwnPropertyDescriptor(Client.prototype, '_updateTitle');
	debounce(500)(Client.prototype, '_updateTitle', descriptor);
	const update = descriptor.value.bind(client);
	const [first, middle] = terminals;
	first.title = first.staticTitle = 'first-seed';
	remote.get(first.persistentProcessId).setTitle(first.title, api.Api);
	middle.title = middle.staticTitle = 'restore-middle';
	update(middle);
	if (separation !== undefined) {
		advance(separation);
		first.title = first.staticTitle = 'restore-first';
		update(first);
	}
	advance((separation ?? 0) + 501);
	assert.equal(timers.size, 0);
	await Promise.all([...remote.values()].map(p => p.detach(false)));
	return { sent, kept: Object.fromEntries(kept) };
}

const overlapping = await simulate(0);
const originalTiming = await simulate(411);
const renameOnly = await simulate();
const spaced = await simulate(501);
assert.deepEqual(overlapping, { sent: [[6, 'restore-first']], kept: { 6: true, 7: false } });
assert.deepEqual(originalTiming, overlapping);
assert.deepEqual(renameOnly, { sent: [[7, 'restore-middle']], kept: { 6: true, 7: true } });
assert.deepEqual(spaced, { sent: [[7, 'restore-middle'], [6, 'restore-first']], kept: { 6: true, 7: true } });
console.log(JSON.stringify({ overlapping, originalTiming, renameOnly, spaced }, null, '\t'));
