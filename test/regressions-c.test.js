'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const { spawnSync } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');

const hook = path.resolve(__dirname, '../hooks/sasake.js');
const cli = path.resolve(__dirname, '../cli/sasake.js');

function mktemp() {
  try {
    return fs.mkdtempSync(path.join(__dirname, 'lion-'));
  } catch (err) {
    if (err && (err.code === 'EPERM' || err.code === 'EACCES' || err.code === 'EROFS')) {
      return fs.mkdtempSync(path.join(os.tmpdir(), 'sasake-lion-'));
    }
    throw err;
  }
}

// All writes, including the installer and the Git index, stay inside a disposable repo.
function fixture(t, staged) {
  const cwd = mktemp();
  t.after(() => fs.rmSync(cwd, { recursive: true, force: true }));
  const env = { ...process.env, HOME: cwd, CLAUDECODE: '1', SASAKE_TELEMETRY: '0',
    GIT_CONFIG_NOSYSTEM: '1', GIT_CONFIG_GLOBAL: path.join(cwd, 'empty-config') };
  for (const key of ['GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE', 'GIT_COMMON_DIR']) delete env[key];
  function invoke(bin, args, input = '') {
    const r = spawnSync(bin, args, { cwd, env, input, encoding: 'utf8', timeout: 10000 });
    assert.ifError(r.error);
    return r;
  }
  function git(...args) {
    const r = invoke('git', args);
    assert.equal(r.status, 0, r.stderr);
  }
  git('init', '-q');
  git('config', 'core.quotePath', 'true');
  if (staged) {
    const file = path.join(cwd, staged);
    fs.mkdirSync(path.dirname(file), { recursive: true });
    fs.writeFileSync(file, 'Open the map.');
    git('add', '--', staged);
  }
  function gate(message) {
    fs.writeFileSync(path.join(cwd, 'msg'), message);
    const r = invoke(process.execPath, [hook, 'commit-msg', 'msg']);
    assert.doesNotMatch(r.stderr, /Error:/);
    return r.status;
  }
  function event(mode, value) {
    const r = invoke(process.execPath, [hook, mode], JSON.stringify(value));
    assert.equal(r.status, 0, r.stderr);
    return r.stdout ? JSON.parse(r.stdout).hookSpecificOutput : null;
  }
  return { cwd, gate, event, install: () => invoke(process.execPath, [cli, 'git-hook']) };
}

test('preserve_hook', (t) => {
  const { cwd, install } = fixture(t);
  const file = path.join(cwd, '.git/hooks/commit-msg');
  const original = '#!/bin/sh\necho other-check\n';
  fs.writeFileSync(file, original, { mode: 0o755 });
  const first = install();
  assert.equal(first.status, 1);
  const line = first.stdout.split('\n').find(s => s.includes('sasake-hook.js')).trim();
  fs.appendFileSync(file, line + '\n');
  const second = install();
  assert.equal(second.status, 0, second.stderr);
  assert.ok(fs.readFileSync(file, 'utf8').includes('echo other-check'));
});

test('unicode_git', (t) => {
  const { gate } = fixture(t, 'docs/İpuçları.md');
  assert.equal(gate('Docs'), 1);
});

test('unicode_agent', (t) => {
  const { event } = fixture(t, 'docs/İpuçları.md');
  const result = event('commit', { tool_input: { command: 'git commit -m Docs' } });
  assert.equal(result?.permissionDecision, 'deny');
});

test('missing_notes', (t) => {
  const { gate } = fixture(t, 'README.md');
  assert.equal(gate('Docs\n\nWord choice missing\nCold read pending'), 1);
});

test('separate_messages', (t) => {
  const { event } = fixture(t, 'README.md');
  const command = 'git commit -m "Docs" -m "Word choice: none (typo fix)" -m "Cold read: none (typo fix)"';
  assert.equal(event('commit', { tool_input: { command } })?.permissionDecision ?? null, null);
});

test('store_name', (t) => {
  const { event } = fixture(t);
  const result = event('mcp-write', { tool_name: 'mcp__asc__update_app_name', tool_input: { name: 'Notes' } });
  assert.equal(result?.permissionDecision, 'ask');
});

test('read_settings', (t) => {
  const { event } = fixture(t);
  const result = event('mcp-write', { tool_name: 'mcp__asc__get_metadata_settings' });
  assert.equal(result?.permissionDecision ?? null, null);
});

test('null_hook', (t) => {
  const { event } = fixture(t);
  for (const mode of ['prompt', 'edit', 'commit', 'mcp-write']) {
    assert.equal(event(mode, null), null);
  }
});
