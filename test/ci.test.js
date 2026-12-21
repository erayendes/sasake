'use strict';
// The server gate (`sasake.js ci`), .sasake.json "skip", and the refusal text.
const test = require('node:test');
const assert = require('node:assert');
const { execFileSync, spawnSync } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { run, isUserFacing, userFacingState, missingNote } = require('../hooks/sasake.js');

const HOOK = path.join(__dirname, '..', 'hooks', 'sasake.js');
const CHECK = path.join(__dirname, '..', 'skills', 'sasake', 'scripts', 'check.py');
const NOTES = 'Word choice (en):\n- utilize → use (3.75 → 5.81)\nCold read (en): fresh subagent, 1 round, OK';

// A clean env: no GitHub event, no strict, no telemetry, so the explicit range decides.
function env(extra = {}) {
  const e = { ...process.env, SASAKE_TELEMETRY: '0' };
  for (const k of ['GITHUB_EVENT_PATH', 'GITHUB_BASE_REF', 'SASAKE_STRICT']) delete e[k];
  return { ...e, ...extra };
}

function repo() {
  const dir = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'sasake-ci-')));
  const g = (...a) => execFileSync('git', ['-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'commit.gpgsign=false', ...a],
    { cwd: dir, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] }).trim();
  g('init', '-q');
  const write = (file, text) => {
    fs.mkdirSync(path.dirname(path.join(dir, file)), { recursive: true });
    fs.writeFileSync(path.join(dir, file), text);
  };
  const commit = (file, text, msg) => { write(file, text); g('add', '-A'); g('commit', '-q', '--no-verify', '-m', msg); return g('rev-parse', 'HEAD'); };
  const ci = (...args) => spawnSync(process.execPath, [HOOK, 'ci', ...args], { cwd: dir, encoding: 'utf8', env: env() });
  const done = () => fs.rmSync(dir, { recursive: true, force: true });
  return { dir, g, write, commit, ci, done };
}

test('ci: a commit that changes README.md without notes fails, with ::error naming it', () => {
  const r = repo();
  const base = r.commit('src/a.js', '1\n', 'base');
  const bad = r.commit('README.md', 'Hello\n', 'Update readme');
  const res = r.ci(base, 'HEAD');
  assert.strictEqual(res.status, 1, res.stdout + res.stderr);
  const errors = res.stdout.split('\n').filter((l) => l.startsWith('::error'));
  assert.strictEqual(errors.length, 1, res.stdout);
  assert.match(errors[0], new RegExp(bad.slice(0, 7)));
  assert.match(errors[0], /"Update readme"/);
  assert.match(errors[0], /README\.md/);
  assert.match(errors[0], /no "Word choice \(<lang>\):" block and no "Cold read \(<lang>\):" line/);
  r.done();
});

test('ci: one note alone is not enough, and the error says which one is missing', () => {
  const r = repo();
  const base = r.commit('src/a.js', '1\n', 'base');
  r.commit('CHANGELOG.md', '## 1.0\n', 'Changelog\n\nWord choice: none (first draft)');
  const res = r.ci(base, 'HEAD');
  assert.strictEqual(res.status, 1);
  assert.match(res.stdout, /no "Cold read/);
  assert.doesNotMatch(res.stdout, /no "Word choice/);
  r.done();
});

test('ci: with both notes it passes', () => {
  const r = repo();
  const base = r.commit('src/a.js', '1\n', 'base');
  r.commit('README.md', 'Hello\n', `Update readme\n\n${NOTES}`);
  r.commit('docs/guide.md', 'Hi\n', 'Fix typo\n\nKelime seçimi: yok (yazım düzeltmesi)\nSoğuk okuma: yok (yazım düzeltmesi)');
  const res = r.ci(base, 'HEAD');
  assert.strictEqual(res.status, 0, res.stdout + res.stderr);
  assert.doesNotMatch(res.stdout, /::error/);
  assert.match(res.stdout, /2 commit\(s\).*2 change user-facing text, 0 lack/);
  r.done();
});

test('ci: a commit touching only src/x.js passes', () => {
  const r = repo();
  const base = r.commit('README.md', 'Hello\n', `docs\n\n${NOTES}`);
  r.commit('src/x.js', 'x\n', 'code only');
  const res = r.ci(base);
  assert.strictEqual(res.status, 0, res.stdout + res.stderr);
  assert.doesNotMatch(res.stdout, /::error/);
  r.done();
});

test('ci: only the commits in BASE..HEAD are checked, and a bad range is an error', () => {
  const r = repo();
  r.commit('README.md', 'Hello\n', 'old readme, before the gate');
  const base = r.commit('src/a.js', '1\n', 'base');
  r.commit('src/b.js', '2\n', 'code');
  assert.strictEqual(r.ci(base, 'HEAD').status, 0);
  const res = r.ci('no-such-ref', 'HEAD');
  assert.strictEqual(res.status, 2);
  assert.match(res.stdout, /::error .*fetch-depth: 0/);
  r.done();
});

test('ci: reads the pull request range from GITHUB_EVENT_PATH', () => {
  const r = repo();
  const base = r.commit('src/a.js', '1\n', 'base');
  const head = r.commit('README.md', 'Hello\n', 'Update readme');
  r.commit('src/c.js', '3\n', 'after the pull request head');
  const event = path.join(r.dir, '.git', 'event.json');
  fs.writeFileSync(event, JSON.stringify({ pull_request: { base: { sha: base }, head: { sha: head } } }));
  const res = spawnSync(process.execPath, [HOOK, 'ci'], { cwd: r.dir, encoding: 'utf8', env: env({ GITHUB_EVENT_PATH: event }) });
  assert.strictEqual(res.status, 1, res.stdout + res.stderr);
  assert.match(res.stdout, new RegExp(`::error .*${head.slice(0, 7)}`));
  r.done();
});

test('.sasake.json skip: a matching README-like path is not user-facing, and the gate says so', () => {
  const r = repo();
  r.write('.sasake.json', JSON.stringify({ skip: ['vendor/**', 'docs/legacy/*.md'] }));
  assert.strictEqual(userFacingState('vendor/lib/README.md', r.dir), 'skipped');
  assert.strictEqual(userFacingState('docs/legacy/old.md', r.dir), 'skipped');
  assert.ok(!isUserFacing(path.join(r.dir, 'vendor', 'README.md')));
  assert.ok(isUserFacing('README.md', r.dir), 'files outside skip still count');
  assert.ok(isUserFacing('docs/legacy/deep/new.md', r.dir), '* does not cross a folder');
  assert.ok(!isUserFacing('src/a.js', r.dir));

  const base = r.commit('src/a.js', '1\n', 'base');
  r.commit('vendor/lib/README.md', 'Vendored\n', 'Vendor a lib');
  const res = r.ci(base, 'HEAD');
  assert.strictEqual(res.status, 0, res.stdout + res.stderr);
  assert.match(res.stdout, /::notice .*\.sasake\.json "skip" leaves out 1 user-facing file\(s\).*vendor\/lib\/README\.md/);

  // The agent's commit gate also lets it through.
  r.write('vendor/lib/README.md', 'Vendored again\n');
  r.g('add', '-A');
  const held = run('commit', JSON.stringify({ cwd: r.dir, tool_input: { command: 'git commit -m "Vendor update"' } }));
  assert.ok(!held || !held.hookSpecificOutput, 'not denied');
  r.done();
});

test('.sasake.json: a broken file is ignored, no crash', () => {
  const r = repo();
  r.write('.sasake.json', '{ not json');
  assert.ok(isUserFacing('README.md', r.dir));
  const base = r.commit('src/a.js', '1\n', 'base');
  r.commit('README.md', 'Hi\n', 'readme');
  assert.strictEqual(r.ci(base, 'HEAD').status, 1);
  r.done();
});

test('ci: without "lang" in .sasake.json the sentence scan is skipped with a notice', () => {
  const r = repo();
  const base = r.commit('src/a.js', '1\n', 'base');
  r.commit('README.md', 'Hello\n', `readme\n\n${NOTES}`);
  const res = r.ci(base, 'HEAD');
  assert.strictEqual(res.status, 0);
  assert.match(res.stdout, /::notice .*sentence scan was skipped/);
  r.done();
});

const hasUv = spawnSync('uv', ['--version'], { stdio: 'ignore' }).status === 0;
const hasFormat = fs.readFileSync(CHECK, 'utf8').includes('--format');
test('ci: the scan reports in GitHub format and fails only with SASAKE_STRICT=1', { skip: !(hasUv && hasFormat) && 'needs uv and check.py --format' }, () => {
  const r = repo();
  r.write('.sasake.json', JSON.stringify({ lang: 'tr' }));
  const base = r.commit('src/a.js', '1\n', 'base');
  r.commit('README.md', 'Sadece bir uygulama değil, aynı zamanda bir rehber.\n', `readme\n\n${NOTES}`);
  const soft = r.ci(base, 'HEAD');
  assert.strictEqual(soft.status, 0, soft.stdout + soft.stderr);
  assert.match(soft.stdout, /::warning file=README\.md,line=1,title=sasake [^:]*contrast/);
  const strict = spawnSync(process.execPath, [HOOK, 'ci', base, 'HEAD'], { cwd: r.dir, encoding: 'utf8', env: env({ SASAKE_STRICT: '1' }) });
  assert.strictEqual(strict.status, 1, strict.stdout + strict.stderr);
  r.done();
});

test('the refusal lists each missing step and warns against --no-verify', () => {
  const both = missingNote(['README.md'], ['"Word choice (<lang>):" block', '"Cold read (<lang>):" line']);
  assert.match(both, /README\.md/);
  assert.match(both, /To fix it:\n {2}1\. /);
  assert.match(both, /Word choice \(en\):\n\s+- utilize → use/);
  assert.match(both, /Cold read \(en\): fresh subagent/);
  assert.match(both, /Word choice: none \(typo fix\)\n\s+Cold read: none \(typo fix\)/);
  assert.match(both, /Do not bypass this with --no-verify/);
  assert.match(both, /commit again/);

  const readOnly = missingNote(['README.md'], ['"Cold read (<lang>):" line']);
  assert.match(readOnly, /no "Cold read/);
  assert.doesNotMatch(readOnly, /no "Word choice/);
  assert.doesNotMatch(readOnly, /Add a "Word choice/, 'only the missing note gets a step');
  assert.match(readOnly, /Add a "Cold read/);
  assert.match(readOnly, /--no-verify/);
});
