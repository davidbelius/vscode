#!/usr/bin/env node
// The desktop Electron test runner treats unexpected console output as an
// afterEach failure. Compare syntax nodes, not text matching in comments/strings.
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

export function consoleCalls(ts, text, filename) {
  const source = ts.createSourceFile(filename, text, ts.ScriptTarget.Latest, true);
  const calls = [];
  function visit(node) {
    if (ts.isCallExpression(node) && ts.isPropertyAccessExpression(node.expression) &&
        ts.isIdentifier(node.expression.expression) && node.expression.expression.text === 'console') {
      calls.push({ signature: node.getText(source), method: node.expression.name.text,
        line: source.getLineAndCharacterOfPosition(node.getStart(source)).line + 1 });
    }
    ts.forEachChild(node, visit);
  }
  visit(source);
  return calls;
}

export function addedConsoleCalls(ts, previous, current, filename) {
  const remaining = new Map();
  for (const call of consoleCalls(ts, previous, filename)) {
    remaining.set(call.signature, (remaining.get(call.signature) ?? 0) + 1);
  }
  return consoleCalls(ts, current, filename).filter(call => {
    const count = remaining.get(call.signature) ?? 0;
    if (count) { remaining.set(call.signature, count - 1); return false; }
    return true;
  }).map(({ method, line }) => ({ file: filename, method, line }));
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const [repository, source, baseline, commit] = process.argv.slice(2);
  if (!commit) throw new Error('usage: check-source-test-console.mjs REPOSITORY SOURCE BASELINE COMMIT');
  const ts = createRequire(path.join(source, 'package.json'))('typescript');
  const git = args => execFileSync('git', ['-C', repository, ...args], {
    encoding: 'utf8', timeout: 30000, maxBuffer: 5 * 1024 * 1024, stdio: ['ignore', 'pipe', 'pipe']
  });
  const files = git(['diff', '--name-status', '--diff-filter=AM', '--no-renames', baseline, commit,
    '--', 'src/**/*.test.ts']).trim().split('\n').filter(Boolean);
  const violations = [];
  for (const entry of files) {
    const [status, filename] = entry.split('\t');
    const previous = status === 'A' ? '' : git(['show', `${baseline}:${filename}`]);
    violations.push(...addedConsoleCalls(ts, previous, readFileSync(path.join(source, filename), 'utf8'), filename));
  }
  // Never print call arguments, environment values or entire source lines.
  console.log(JSON.stringify({ baseline, commit, files_checked: files.length, violations }));
}
