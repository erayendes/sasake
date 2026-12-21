'use strict';
// Failing tests for bugs found in the 1.0.0 full test pass. Each test describes the expected behaviour.
const test = require('node:test');
const assert = require('node:assert/strict');
const { execFileSync, spawnSync } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { run, commitMsg, failedReads } = require('../hooks/sasake.js');

const HOOK = path.join(__dirname, '..', 'hooks', 'sasake.js');
const CLI = path.join(__dirname, '..', 'cli', 'sasake.js');
const HOOK_LINE = 'node "$(dirname "$0")/sasake-hook.js" commit-msg "$1" || exit 1';
const j = (o) => JSON.stringify(o);
const git = (cwd, ...a) => execFileSync('git', a, { cwd, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] });

function repo(t, dir = fs.mkdtempSync(path.join(os.tmpdir(), 'sasake-lion-'))) {
  fs.mkdirSync(dir, { recursive: true });
  git(dir, 'init', '-q');
  git(dir, 'config', 'core.quotepath', 'true'); // git's default, set here so a global setting cannot hide the bug
  t.after(() => fs.rmSync(dir, { recursive: true, force: true }));
  return dir;
}

function withoutCodexEnv(t) {
  const saved = {};
  for (const k of ['CODEX_PLUGIN_ROOT', 'CODEX_THREAD_ID', 'CODEX_SANDBOX']) { saved[k] = process.env[k]; delete process.env[k]; }
  t.after(() => { for (const [k, v] of Object.entries(saved)) if (v !== undefined) process.env[k] = v; });
}

test('git-hook keeps the lines of an existing commit-msg hook after the user adds the sasake line', (t) => {
  const dir = repo(t);
  git(dir, 'config', 'core.hooksPath', '.githooks');
  const file = path.join(dir, '.githooks', 'commit-msg');
  fs.mkdirSync(path.dirname(file));
  fs.writeFileSync(file, '#!/bin/sh\nnpx --no -- commitlint --edit "$1"\n', { mode: 0o755 });
  const first = spawnSync(process.execPath, [CLI, 'git-hook'], { cwd: dir, encoding: 'utf8' });
  assert.equal(first.status, 1, 'first run asks the user to add the line');
  fs.appendFileSync(file, `${HOOK_LINE}\n`); // what the first run tells the user to do
  spawnSync(process.execPath, [CLI, 'git-hook'], { cwd: dir, encoding: 'utf8' }); // "then run this command again"
  assert.match(fs.readFileSync(file, 'utf8'), /commitlint/, 'the user\'s own hook line is gone');
});

test('commit gate reads a message given on stdin with -F -', (t) => {
  const dir = repo(t);
  fs.writeFileSync(path.join(dir, 'README.md'), 'Hello\n');
  git(dir, 'add', 'README.md');
  const out = run('commit', j({ cwd: dir, tool_input: { command: "git commit -F - <<'EOF'\nUpdate readme\nEOF" } }));
  assert.equal(out?.hookSpecificOutput?.permissionDecision, 'deny');
});

test('commit gate checks the repository named by git -C', (t) => {
  const outer = fs.mkdtempSync(path.join(os.tmpdir(), 'sasake-lion-outer-'));
  t.after(() => fs.rmSync(outer, { recursive: true, force: true }));
  const dir = repo(t, path.join(outer, 'app'));
  fs.writeFileSync(path.join(dir, 'README.md'), 'Hello\n');
  git(dir, 'add', 'README.md');
  const out = run('commit', j({ cwd: outer, tool_input: { command: 'git -C app commit -m "Update readme"' } }));
  assert.equal(out?.hookSpecificOutput?.permissionDecision, 'deny');
});

test('commit gate sees staged user-facing files with non-ASCII names', (t) => {
  const dir = repo(t);
  fs.mkdirSync(path.join(dir, 'docs'));
  fs.writeFileSync(path.join(dir, 'docs', 'başlangıç.md'), 'Merhaba\n');
  git(dir, 'add', 'docs');
  const out = run('commit', j({ cwd: dir, tool_input: { command: 'git commit -m "Belgeleri güncelle"' } }));
  assert.equal(out?.hookSpecificOutput?.permissionDecision, 'deny', 'agent gate');
  const msg = path.join(dir, 'MSG');
  fs.writeFileSync(msg, 'Belgeleri güncelle\n');
  assert.ok(commitMsg(msg, dir), 'git commit-msg hook');
});

test('commit gate accepts notes given as separate -m paragraphs', (t) => {
  const dir = repo(t);
  fs.writeFileSync(path.join(dir, 'README.md'), 'Hello\n');
  git(dir, 'add', 'README.md');
  const command = 'git commit -m "Update readme" -m "Word choice (en):\n- utilize → use" '
    + '-m "Cold read (en): fresh subagent, 1 round, PASSED, 42/50"';
  assert.equal(run('commit', j({ cwd: dir, tool_input: { command } })), null);
});

test('a Cold read line that says FAILED, or PASSED under 35/50, holds the commit in any field shape', () => {
  for (const line of [
    'Cold read (en): codex, 1 round, FAILED (critical finding left), 28/50',
    'Cold read (en): codex, 1 round, FAILED 28/50',
    'Soğuk okuma (tr): codex, 1 tur, KALDI (kritik bulgu), 20/50',
    'Cold read (en): codex, 2 rounds, PASSED (after fixes), 20/50',
  ]) {
    assert.equal(failedReads(`Update readme\n\nWord choice (en):\n- utilize → use\n${line}`).length, 1, line);
  }
});

test('store write hook: read tools pass, a write tool named with modify asks', (t) => {
  withoutCodexEnv(t);
  for (const tool of ['mcp__seo__compute_keyword_difficulty', 'mcp__huggingface__get_dataset_metadata',
    'mcp__asc__get_localization_settings']) {
    assert.equal(run('mcp-write', j({ tool_name: tool, tool_input: { keyword: 'notes app' } })), null, tool);
    assert.equal(run('edit', j({ tool_name: tool, tool_input: {} })), null, `edit ${tool}`);
  }
  const ask = run('mcp-write', j({ tool_name: 'mcp__asc__modify_app_store_version_localization',
    tool_input: { whatsNew: 'Faster sync.' } }));
  assert.equal(ask?.hookSpecificOutput?.permissionDecision, 'ask');
});

test('edit hook judges the path inside the project, not the folders above it', () => {
  // Claude Code passes absolute paths. A project under C:\temp or ~/notes is not skipped.
  for (const p of ['C:\\temp\\myapp\\README.md', '/home/u/notes/blog/README.md']) {
    assert.ok(run('edit', j({ tool_name: 'Edit', tool_input: { file_path: p } })), p);
  }
  // A project cloned into a folder named i18n is not all user-facing.
  assert.equal(run('edit', j({ tool_name: 'Edit', tool_input: { file_path: '/home/u/i18n/src/index.ts' } })), null);
});

test('hook does not crash on a JSON null on stdin', () => {
  for (const mode of ['prompt', 'edit', 'commit', 'mcp-write']) {
    const r = spawnSync(process.execPath, [HOOK, mode], { input: 'null', encoding: 'utf8' });
    assert.equal(r.status, 0, `${mode}: ${r.stderr}`);
    assert.doesNotMatch(r.stderr, /TypeError/);
  }
});
