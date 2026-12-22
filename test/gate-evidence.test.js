'use strict';
// The commit gate must hold evidence that is empty or made up, and the copied git hook must point
// at a command that exists. Found in the 1.0.0 review (Codex and Gemini reviewers).
const test = require('node:test');
const assert = require('node:assert');
const { execFileSync, spawnSync } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { coldReads, failedReads, commitMsg } = require('../hooks/sasake.js');

const HOOK = path.join(__dirname, '..', 'hooks', 'sasake.js');
const CLI = path.join(__dirname, '..', 'cli', 'sasake.js');
const READ = 'Cold read (en): fresh subagent, 1 round, PASSED, 41/50';
const WORD = 'Word choice (en):\n- utilize → use (3.75 → 5.81)';

function repo() {
  const dir = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'sasake-gate-')));
  const g = (...a) => execFileSync('git', ['-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'commit.gpgsign=false', ...a],
    { cwd: dir, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] }).trim();
  g('init', '-q');
  const stage = (file, text) => { fs.writeFileSync(path.join(dir, file), text); g('add', file); };
  const gate = (msg) => { const f = path.join(dir, 'MSG'); fs.writeFileSync(f, msg); return commitMsg(f, dir); };
  return { dir, g, stage, gate, done: () => fs.rmSync(dir, { recursive: true, force: true }) };
}

test('an empty Word choice block is missing, not present', () => {
  const r = repo();
  r.stage('README.md', 'Hello\n');
  for (const msg of [`docs\n\nWord choice (en):\n${READ}`, `docs\n\nWord choice (en):\n\n${READ}`,
    `docs\n\nWord choice (en):   \n${READ}\n`, `docs\n\n${WORD}\nWord choice (tr):\n${READ}`]) {
    assert.match(r.gate(msg) || '', /no "Word choice/, JSON.stringify(msg));
  }
  for (const msg of [`docs\n\n${WORD}\n${READ}`, `docs\n\nWord choice (en): utilize → use\n${READ}`,
    'docs\n\nWord choice: none (typo fix)\nCold read: none (typo fix)',
    `docs\n\nKelime seçimi (tr):\n- kullanmak → kullanın\nSoğuk okuma (tr): yeni okur, 1 tur, GEÇTİ, 40/50`]) {
    assert.strictEqual(r.gate(msg), null, JSON.stringify(msg));
  }
  r.done();
});

test('a Cold read line that is a placeholder or an impossible score fails', () => {
  for (const line of ['Cold read (en): pending', 'Cold read (en): TODO', 'Cold read (en): tbd', 'Cold read (en): not run yet',
    'Cold read (en): skipped', 'Cold read (en): ...', 'Cold read (en): -', 'Soğuk okuma (tr): yapılmadı',
    'Cold read (en): fresh, 1 round, PASSED, 99/50', 'Cold read (en): fresh, 1 round, PASSED, 0/50']) {
    assert.strictEqual(failedReads(`x\n\n${WORD}\n${line}`).length, 1, line);
  }
  for (const line of [READ, 'Cold read (en): none (typo fix)', 'Cold read (en): fresh subagent, 1 round, OK',
    'Cold read (en): 1 round, 2 sentences rewritten', 'Cold read (en): fresh, 2 rounds, PASSED, 50/50']) {
    assert.strictEqual(failedReads(`x\n\n${WORD}\n${line}`).length, 0, line);
  }
  assert.match(coldReads(`x\n${'Cold read (en): pending'}`)[0].why, /placeholder/);
  assert.match(coldReads(`x\n${'Cold read (en): a, 1 round, PASSED, 99/50'}`)[0].why, /out of 50/);
});

test('every commit message in this release still passes the stricter gate', () => {
  const root = path.join(__dirname, '..');
  const has = (ref) => spawnSync('git', ['rev-parse', '--verify', '-q', ref], { cwd: root }).status === 0;
  if (!has('v0.2.1')) return;
  const log = execFileSync('git', ['log', '--format=%B%x00', 'v0.2.1..HEAD'], { cwd: root, encoding: 'utf8' });
  for (const msg of log.split('\0').map((m) => m.trim()).filter((m) => /Word choice|Cold read/i.test(m))) {
    assert.strictEqual(failedReads(msg).length, 0, msg.split('\n')[0]);
  }
});

test('ci with strict on fails when the sentence scan cannot run', () => {
  const r = repo();
  r.stage('a.js', '1\n');
  r.g('commit', '-q', '--no-verify', '-m', 'base');
  const base = r.g('rev-parse', 'HEAD');
  r.stage('README.md', 'Hello\n');
  r.g('commit', '-q', '--no-verify', '-m', `docs\n\n${WORD}\n${READ}`);
  const env = { ...process.env, SASAKE_TELEMETRY: '0', SASAKE_STRICT: '1' };
  delete env.GITHUB_EVENT_PATH;
  const res = spawnSync(process.execPath, [HOOK, 'ci', base, 'HEAD'], { cwd: r.dir, encoding: 'utf8', env });
  assert.strictEqual(res.status, 1, res.stdout + res.stderr);
  assert.match(res.stdout, /::error .*sentence scan/);
  r.done();
});

test('the git hook copied by `sasake git-hook` names a command that exists', () => {
  const r = repo();
  execFileSync(process.execPath, [CLI, 'git-hook'], { cwd: r.dir, stdio: 'ignore' });
  r.stage('README.md', 'Hello\n');
  fs.writeFileSync(path.join(r.dir, 'MSG'), 'docs\n');
  const res = spawnSync(process.execPath, [path.join(r.dir, '.git', 'hooks', 'sasake-hook.js'), 'commit-msg', 'MSG'],
    { cwd: r.dir, encoding: 'utf8', env: { ...process.env, SASAKE_TELEMETRY: '0' } });
  assert.strictEqual(res.status, 1);
  assert.doesNotMatch(res.stderr, /\.git[\\/]skills/, 'no path under .git/');
  assert.match(res.stderr, /npx sasake check --lang <code> "a\|b"/);
  r.done();
});

test('`sasake check-msg` checks a message before the commit is made', () => {
  const r = repo();
  r.stage('README.md', 'Hello\n');
  const env = { ...process.env, SASAKE_TELEMETRY: '0' };
  const bad = spawnSync(process.execPath, [CLI, 'check-msg'], { cwd: r.dir, encoding: 'utf8', input: 'docs\n', env });
  assert.strictEqual(bad.status, 1);
  assert.match(bad.stderr, /no "Word choice/);
  const good = spawnSync(process.execPath, [CLI, 'check-msg'], { cwd: r.dir, encoding: 'utf8', input: `docs\n\n${WORD}\n${READ}\n`, env });
  assert.strictEqual(good.status, 0, good.stderr);
  fs.writeFileSync(path.join(r.dir, 'MSG'), 'docs\n');
  assert.strictEqual(spawnSync(process.execPath, [CLI, 'check-msg', 'MSG'], { cwd: r.dir, env }).status, 1);
  r.done();
});

const hasUv = spawnSync('uv', ['--version'], { stdio: 'ignore' }).status === 0;
test('`sasake check` runs check.py with the same arguments', { skip: !hasUv && 'needs uv' }, () => {
  const res = spawnSync(process.execPath, [CLI, 'check', '--offline', '--lang', 'en', 'utilize|use'],
    { encoding: 'utf8', env: { ...process.env, SASAKE_TELEMETRY: '0' } });
  assert.strictEqual(res.status, 0, res.stderr);
  assert.match(res.stdout, /\buse\b/);
});

test('mcp-write: a {field, value} call (App Store Connect MCP) is measured against that field', () => {
  const { run } = require('../hooks/sasake.js');
  const value = 'x'.repeat(4001);
  const out = run('mcp-write', JSON.stringify({ tool_name: 'mcp__asc__update_app_store_version_localization',
    tool_input: { localizationId: 'abc123', field: 'whatsNew', value } }));
  const why = out.hookSpecificOutput.permissionDecisionReason;
  assert.match(why, /whatsNew \(App Store What's New\): 4001\/4000 characters, OVER THE LIMIT/);
});

// From the GPT-6.3 Astra review of 1.0.0.
test('a failed git command holds the message instead of passing it', () => {
  const r = repo();
  r.stage('README.md', 'Hello\n');
  fs.writeFileSync(path.join(r.dir, '.git', 'index'), 'broken');
  assert.match(r.gate('docs') || '', /could not read the staged files/i);
  const agent = spawnSync(process.execPath, [HOOK, 'commit'], { encoding: 'utf8', env: { ...process.env, SASAKE_TELEMETRY: '0' },
    input: JSON.stringify({ cwd: r.dir, tool_input: { command: 'git commit -m "docs"' } }) });
  const out = JSON.parse(agent.stdout).hookSpecificOutput;
  assert.strictEqual(out.permissionDecision, 'deny');
  assert.match(out.permissionDecisionReason, /could not read the staged files/i);
  r.done();
});

test('PASSED needs a score, and a placeholder in any field fails', () => {
  for (const line of ['fresh, 1 round, PASSED, TBD', 'fresh, 1 round, pending', 'fresh, 1 round, PASSED', 'fresh, 1 round, PASSED, -']) {
    assert.strictEqual(failedReads(`x\n\n${WORD}\nCold read (en): ${line}`).length, 1, line);
  }
  assert.strictEqual(failedReads('x\n\nCold read (en): codex, 1 round, later rewritten').length, 0);
});

test('a git trailer or a placeholder is not word choice evidence', () => {
  const r = repo();
  r.stage('README.md', 'Hello\n');
  for (const block of ['Word choice (en):\nSigned-off-by: A <a@example.org>', 'Word choice (en):\nChange-Id: I1', 'Word choice (en):\nFixes: #12',
    'Word choice (en): pending', 'Word choice (en):\n- TBD']) {
    assert.match(r.gate(`docs\n\n${READ}\n${block}\n`) || '', /no "Word choice/, block);
  }
  assert.strictEqual(r.gate(`docs\n\n${READ}\nWord choice (en):\n- later → afterwards (5.6 → 4.6)\n`), null);
  assert.strictEqual(r.gate(`docs\n\nWord choice: use\n${READ}`), null);
  r.done();
});

test('mcp-write: a short store name is measured even without spaces', () => {
  const { run } = require('../hooks/sasake.js');
  for (const field of ['name', 'subtitle']) {
    const res = run('mcp-write', JSON.stringify({ tool_name: 'mcp__asc__update_app_store_version_localization',
      tool_input: { localizationId: 'abc-123', field, value: 'x'.repeat(31) } }));
    assert.match(res.hookSpecificOutput.permissionDecisionReason, /31\/30 characters, OVER THE LIMIT/);
    assert.doesNotMatch(res.hookSpecificOutput.permissionDecisionReason, /localizationId/);
  }
});
