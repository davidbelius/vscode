#!/usr/bin/env node
import { deepStrictEqual } from 'node:assert';
import { createRequire } from 'node:module';
import path from 'node:path';
import { addedConsoleCalls } from './check-source-test-console.mjs';

const source = process.argv[2];
if (!source) throw new Error('usage: test-source-test-console.mjs VSCODE_SOURCE');
const ts = createRequire(path.join(source, 'package.json'))('typescript');
const file = 'fixture.test.ts';
deepStrictEqual(addedConsoleCalls(ts, '', "console.log('diagnostic');", file),
  [{ file, method: 'log', line: 1 }]);
deepStrictEqual(addedConsoleCalls(ts, '', "// console.log('comment')\nconst text = `console.error('string')`;", file), []);
deepStrictEqual(addedConsoleCalls(ts, "console.log('existing');", "console.log('existing');", file), []);
deepStrictEqual(addedConsoleCalls(ts, "console.log('existing');", "console.log('existing');\nconsole.log('existing');", file),
  [{ file, method: 'log', line: 2 }]);
deepStrictEqual(addedConsoleCalls(ts, '', "console\n .warn(\n 'diagnostic'\n);", file),
  [{ file, method: 'warn', line: 1 }]);
deepStrictEqual(addedConsoleCalls(ts, '', "deepStrictEqual(actual, expected, JSON.stringify({ diagnostic: true }));", file), []);
console.log('PASS: six deliberate source-diagnostic guard fixtures');
