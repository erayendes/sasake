'use strict';
// The cold read result line (0.5.0): PASSED and none (...) pass, FAILED is held in every gate,
// the old free-form line still passes, and the Turkish GEÇTİ/KALDI forms count the same.
process.env.SASAKE_TELEMETRY = '0';
const test = require('node:test');
const assert = require('node:assert');
const { execFileSync, spawnSync } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { run, commitMsg, missingNote, coldReads, failedReads } = require('../hooks/sasake.js');

const HOOK = path.join(__dirname, '..', 'hooks', 'sasake.js');
const WORD = 'Word choice (en):\n- utilize → use (3.75 → 5.81)';
const j = (o) => JSON.stringify(o);

const PASS = [
  ['new form', `${WORD}\nCold read (tr): codex, 2 rounds, PASSED, 41/50`],
  ['new form with a rejected finding', `${WORD}\nCold read (en): fresh subagent, 1 round, PASSED, 44/50\nRejected: "Face ID" → "face scan" (product name)`],
  ['typo fix', 'Word choice: none (typo fix)\nCold read (en): none (typo fix)'],
  ['typo fix, no language', 'Word choice: none (typo fix)\nCold read: none (typo fix)'],
  ['old free form', `${WORD}\nCold read (en): fresh subagent, 1 round, OK`],
  ['old free form, rewritten lines', `${WORD}\nCold read (tr): codex, 2 rounds, 4 of 31 lines rewritten`],
  ['Turkish GEÇTİ', 'Kelime seçimi (tr):\n- platform → site (4.34 → 5.19)\nSoğuk okuma (tr): codex, 2 tur, GEÇTİ, 41/50'],
  ['Turkish geçti, lower case', 'Kelime seçimi (tr):\n- platform → site\nSoğuk okuma (tr): codex, 1 tur, geçti, 38/50'],
  ['Turkish yok', 'Kelime seçimi: yok (yazım düzeltmesi)\nSoğuk okuma (tr): yok (yazım düzeltmesi)'],
];
const FAIL = [
  ['FAILED', `${WORD}\nCold read (en): codex, 3 rounds, FAILED, 31/50`],
  ['FAILED without a score', `${WORD}\nCold read (en): codex, 3 rounds, FAILED`],
  ['PASSED with a score under 35', `${WORD}\nCold read (en): codex, 1 round, PASSED, 30/50`],
  ['one language passes, the other fails', `${WORD}\nCold read (en): codex, 1 round, PASSED, 42/50\nCold read (tr): codex, 3 rounds, FAILED, 33/50`],
  ['Turkish KALDI', 'Kelime seçimi (tr):\n- platform → site\nSoğuk okuma (tr): codex, 3 tur, KALDI, 30/50'],
  ['Turkish kaldı, lower case', 'Kelime seçimi (tr):\n- platform → site\nSoğuk okuma (tr): codex, 3 tur, kaldı'],
];

test('coldReads: reads the state, language and score of each line', () => {
  assert.deepStrictEqual(coldReads('x\n\nCold read (tr): codex, 2 rounds, PASSED, 41/50').map((r) => [r.lang, r.state, r.score]), [['tr', 'passed', 41]]);
  assert.strictEqual(coldReads('Cold read: none (typo fix)')[0].state, 'none');
  assert.strictEqual(coldReads('Cold read (en): fresh subagent, 1 round, OK')[0].state, 'legacy');
  assert.strictEqual(coldReads('Soğuk okuma (tr): codex, 2 tur, GEÇTİ, 41/50')[0].state, 'passed');
  assert.strictEqual(coldReads('Soğuk okuma (tr): codex, 3 tur, KALDI, 30/50')[0].state, 'failed');
  // A word inside a free-form field is not a result: "2 lines failed" is not FAILED.
  assert.strictEqual(coldReads('Cold read (en): codex, 1 round, 2 lines failed the first pass')[0].state, 'legacy');
  assert.strictEqual(coldReads('Soğuk okuma (tr): codex, 1 tur, 2 satır kaldı')[0].state, 'legacy');
  assert.deepStrictEqual(coldReads('no notes here'), []);
  for (const [name, msg] of PASS) assert.deepStrictEqual(failedReads(msg), [], name);
  for (const [name, msg] of FAIL) assert.ok(failedReads(msg).length, name);
});

function repo() {
  const dir = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'sasake-cold-')));
  const g = (...a) => execFileSync('git', ['-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'commit.gpgsign=false', ...a],
    { cwd: dir, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] }).trim();
  g('init', '-q');
  const done = () => fs.rmSync(dir, { recursive: true, force: true });
  return { dir, g, done };
}

test('agent gate (PreToolUse): PASSED, none and the old form pass, FAILED is refused with steps', () => {
  const r = repo();
  fs.writeFileSync(path.join(r.dir, 'README.md'), 'Hello\n');
  r.g('add', 'README.md');
  const commit = (msg) => run('commit', j({ cwd: r.dir, tool_input: { command: `git commit -m "Update readme\n\n${msg}"` } }));
  for (const [name, msg] of PASS) assert.strictEqual(commit(msg), null, name);
  for (const [name, msg] of FAIL) {
    const held = commit(msg);
    assert.strictEqual(held?.hookSpecificOutput.permissionDecision, 'deny', name);
    const why = held.hookSpecificOutput.permissionDecisionReason;
    assert.match(why, /README\.md/, name);
    assert.match(why, /cold read did not pass/, name);
    assert.doesNotMatch(why, /has no/, `${name}: nothing is missing, so the note does not say so`);
    assert.match(why, /Fix the text/, name);
    assert.match(why, /another cold read round/, name);
    assert.match(why, /Rejected: /, name);
    assert.match(why, /PASSED, 42\/50/, name);
    assert.match(why, /--no-verify/, name);
  }
  // A FAILED line does not hold a commit with no text for end users.
  r.g('commit', '-q', '--no-verify', '-m', 'base');
  fs.writeFileSync(path.join(r.dir, 'a.js'), '1\n');
  r.g('add', 'a.js');
  assert.strictEqual(commit(FAIL[0][1]), null, 'code-only commit passes');
  r.done();
});

test('commit-msg mode: FAILED is refused, PASSED and the old form pass', () => {
  const r = repo();
  fs.writeFileSync(path.join(r.dir, 'README.md'), 'Hello\n');
  r.g('add', 'README.md');
  const file = path.join(r.dir, '.git', 'COMMIT_EDITMSG');
  const check = (msg) => { fs.writeFileSync(file, `Update readme\n\n${msg}\n`); return commitMsg(file, r.dir); };
  for (const [name, msg] of PASS) assert.strictEqual(check(msg), null, name);
  for (const [name, msg] of FAIL) assert.match(check(msg) || '', /cold read did not pass/, name);
  // A FAILED line in a git comment is not part of the message.
  assert.strictEqual(check(`${WORD}\nCold read (en): codex, 1 round, PASSED, 42/50\n# Cold read (en): codex, 1 round, FAILED, 20/50`), null);
  // The process exits 1 with the note on stderr, as git expects.
  fs.writeFileSync(file, `Update readme\n\n${FAIL[0][1]}\n`);
  const res = spawnSync(process.execPath, [HOOK, 'commit-msg', file], { cwd: r.dir, encoding: 'utf8', env: { ...process.env, SASAKE_TELEMETRY: '0' } });
  assert.strictEqual(res.status, 1, res.stdout + res.stderr);
  assert.match(res.stderr, /cold read did not pass/);
  r.done();
});

test('ci mode: a FAILED commit fails the range, PASSED passes, the old form passes with a notice', () => {
  const r = repo();
  const env = { ...process.env, SASAKE_TELEMETRY: '0' };
  for (const k of ['GITHUB_EVENT_PATH', 'GITHUB_BASE_REF', 'SASAKE_STRICT']) delete env[k];
  const commit = (text, msg) => { fs.writeFileSync(path.join(r.dir, 'README.md'), text); r.g('add', '-A'); r.g('commit', '-q', '--no-verify', '-m', msg); return r.g('rev-parse', 'HEAD'); };
  const ci = (base) => spawnSync(process.execPath, [HOOK, 'ci', base, 'HEAD'], { cwd: r.dir, encoding: 'utf8', env });
  fs.writeFileSync(path.join(r.dir, 'a.js'), '1\n');
  r.g('add', '-A'); r.g('commit', '-q', '--no-verify', '-m', 'base');
  const base = r.g('rev-parse', 'HEAD');

  commit('One\n', `Readme\n\n${PASS[0][1]}`);
  let res = ci(base);
  assert.strictEqual(res.status, 0, res.stdout + res.stderr);
  assert.doesNotMatch(res.stdout, /::error/);

  const old = commit('Two\n', `Readme\n\n${PASS[4][1]}`);
  res = ci(base);
  assert.strictEqual(res.status, 0, res.stdout + res.stderr);
  assert.match(res.stdout, new RegExp(`::notice .*${old.slice(0, 7)} uses the old cold read line.*PASSED`));

  const bad = commit('Three\n', `Readme\n\n${FAIL[0][1]}`);
  res = ci(base);
  assert.strictEqual(res.status, 1, res.stdout + res.stderr);
  const errors = res.stdout.split('\n').filter((l) => l.startsWith('::error'));
  assert.strictEqual(errors.length, 1, res.stdout);
  assert.match(errors[0], new RegExp(`${bad.slice(0, 7)} failed its cold read`));
  assert.match(errors[0], /FAILED/);
  r.done();
});

test('missingNote keeps its 0.4.0 shape and shows the new line form', () => {
  const both = missingNote(['README.md'], ['"Word choice (<lang>):" block', '"Cold read (<lang>):" line']);
  assert.match(both, /has no "Word choice \(<lang>\):" block and no "Cold read \(<lang>\):" line/);
  assert.match(both, /Cold read \(en\): fresh subagent, 1 round, PASSED, 42\/50/);
  assert.match(both, /Cold read: none \(typo fix\)/);
  assert.doesNotMatch(both, /did not pass/);

  const failed = failedReads(`${WORD}\nCold read (en): codex, 3 rounds, FAILED, 31/50`);
  const mixed = missingNote(['README.md'], ['"Word choice (<lang>):" block'], failed);
  assert.match(mixed, /has no "Word choice \(<lang>\):" block, and its cold read did not pass/);
  assert.match(mixed, /To fix it:\n {2}1\. /);
  assert.match(mixed, /at least 6\/10 on each criterion/);
});
