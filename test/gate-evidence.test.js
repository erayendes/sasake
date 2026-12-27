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
const PLAY = 'Wordplay (tr):\n- Aklınızda tutmayın, not tutun. → Hatırlamak için yazın; rahatlatıcı';
const APPROVED = 'Source approved (tr): owner';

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

test('Source approved and Wordplay fit beside the usual evidence without being required', (t) => {
  const r = repo();
  t.after(r.done);
  r.stage('README.md', 'Aklınızda tutmayın, not tutun.\nTake a note. Take a load off your mind.\n');
  const en = 'Wordplay (en):\n- Take a note. Take a load off your mind. → Write it down; reassuring';
  for (const extra of [`${APPROVED}\n${PLAY}\n${en}`, PLAY, '']) {
    assert.strictEqual(r.gate(`docs\n\n${WORD}\n${READ}\n${extra}`), null, extra);
  }
  assert.match(r.gate(`docs\n\n${WORD}\n${APPROVED}\n${PLAY}`) || '', /no "Cold read/);
  for (const line of ['Wordplay: kept, the name of the game', 'Source approved → Source confirmed', '- sözcük oyunu → kelime oyunu']) {
    assert.strictEqual(r.gate(`docs\n\nWord choice:\n${line}\n${READ}`), null, line);
  }
});

test('Wordplay alone cannot supply missing or empty Word choice evidence', (t) => {
  const r = repo();
  t.after(r.done);
  r.stage('README.md', 'Aklınızda tutmayın, not tutun.\n');
  for (const block of [PLAY, `${READ}\n${PLAY}`, `${READ}\nWord choice (tr):\n${PLAY}`,
    `${READ}\nWord choice:\nWordplay:\n- Take a note. → Write it down; light`,
    `${READ}\nWord choice (tr):\n${APPROVED}\n${PLAY}`]) {
    assert.match(r.gate(`docs\n\n${block}`) || '', /no "Word choice/, block);
  }
});

test('Source approved cannot fill an empty Word choice block in another language', (t) => {
  const r = repo();
  t.after(r.done);
  r.stage('README.md', 'İzinleri ayarlayın.\n');
  const msg = `docs\n\n${WORD}\n${READ}\nKELİME SEÇİMİ (tr):\r\n  ${APPROVED}`;
  assert.match(r.gate(msg) || '', /no "Word choice/);
});

const reference = (file) => fs.readFileSync(path.join(__dirname, '..', 'skills', 'sasake', 'references', file), 'utf8').replace(/\r\n/g, '\n');

test('wordplay needs a fresh yes for a changed source and stays out of sensitive copy', () => {
  const guide = reference('wordplay.md');
  assert.match(guide, /single language.*skip the approval/i);
  assert.match(guide, /clear yes in the chat to that exact text/i);
  assert.match(guide, /source changes.*new yes/i);
  for (const file of ['wordplay.md', 'ui-copy.md']) {
    assert.match(reference(file), /errors, payments, permissions and legal text/i, file);
  }
});

test('the separate reader gets only the style rules and final lines and answers three questions', () => {
  assert.ok(reference('cold-read.md').includes('wordplay.md#a-separate-cold-read'));
  const prompt = reference('wordplay.md').split('```text\n')[1].split('```')[0];
  assert.ok(prompt);
  assert.deepStrictEqual(prompt.match(/\[[^\]]+\]/g), ['[project style rules]', '[final lines]']);
  assert.match(prompt, /what does it mean/i);
  assert.match(prompt, /play on words/i);
  assert.match(prompt, /odd or offensive/i);
  assert.doesNotMatch(prompt, /sasake|draft|source|joke|score|rejected/i);
});

test('the owner sees the source, a different play on words and a plain fallback in the summary', () => {
  const guide = reference('wordplay.md');
  assert.ok(guide.includes(APPROVED));
  assert.match(guide, /git log --grep/);
  for (const [lang, result] of [['tr', 'korundu'], ['en', 'farklı'], ['de', 'düz']]) {
    const row = guide.split('\n').find((line) => line.startsWith(`| ${lang} |`));
    assert.ok(row, lang);
    const cells = row.split('|').slice(1, -1).map((s) => s.trim());
    assert.strictEqual(cells.length, 4);
    assert.ok(cells[1] && cells[2] && cells[3].includes(result), row);
    const mark = `Wordplay (${lang}):\n- ${cells[1]} → `;
    assert.strictEqual(guide.includes(mark), lang !== 'de', row);
  }
});

test('the checks finish before the owner is asked, and the summary always comes last', () => {
  const guide = reference('wordplay.md');
  const skill = fs.readFileSync(path.join(__dirname, '..', 'skills', 'sasake', 'SKILL.md'), 'utf8');
  for (const text of [guide, skill]) {
    assert.match(text, /before you ask for (the owner's )?approval.*word check.*scan.*both cold reads/i);
    assert.match(text, /summary table.*(every time|always)/i);
  }
  assert.match(guide, /kept, weaker or dropped/i);
  assert.ok(guide.split('\n').some((line) => /^\| en \|.*zayıfladı/.test(line)));
});

test('the evidence block stays out of the chat unless store text is about to be sent', () => {
  const skill = fs.readFileSync(path.join(__dirname, '..', 'skills', 'sasake', 'SKILL.md'), 'utf8');
  assert.match(skill, /keep the evidence block out of the reply/i);
  assert.match(skill, /failed or was skipped, say so/i);
  assert.match(skill, /before an MCP tool sends store text.*show the block/i);
  assert.doesNotMatch(skill, /give the same block to the user/i);
  assert.match(reference('wordplay.md'), /results in one line/i);
});

test('voice learning distinguishes what the owner wrote from approval and pasted text', () => {
  const voice = reference('voice.md');
  assert.match(voice, /copy the owner types in (the )?chat/i);
  assert.match(voice, /only the words (the owner|they) change/i);
  assert.match(voice, /leave out.*approved.*pasted/i);
  assert.match(voice, /unsure.*(ask|leave it out)/i);
});

test('the voice note records the kind and frequency of wordplay and lets the owner stop learning', () => {
  const voice = reference('voice.md');
  assert.match(voice, /^\| Wordplay \| .*kind.*how often/m);
  assert.match(voice, /^- Wordplay: /m);
  assert.match(voice, /Learning: off/);
});

test('the two rules about headings and lists are writing advice only', () => {
  const rules = reference('sentences.md');
  assert.match(rules, /^\| [^|]*heading or list \| .*two or three sentences.*\| Ban \| .*paragraph/im);
  assert.match(rules, /steps.*options.*reference/i);
  assert.match(rules, /^\| [^|]*heading [^|]*\| .*Performance matters\..*Performans.*\| Ban \| .*content/im);
  assert.match(rules, /heading.*list.*no scan mark/i);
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
  assert.match(r.gate('docs') || '', /could not read the list of changed files/i);
  const agent = spawnSync(process.execPath, [HOOK, 'commit'], { encoding: 'utf8', env: { ...process.env, SASAKE_TELEMETRY: '0' },
    input: JSON.stringify({ cwd: r.dir, tool_input: { command: 'git commit -m "docs"' } }) });
  const out = JSON.parse(agent.stdout).hookSpecificOutput;
  assert.strictEqual(out.permissionDecision, 'deny');
  assert.match(out.permissionDecisionReason, /could not read the list of changed files/i);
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

// From the second review of 1.0.0 (GPT-6.3 Astra, Gemini Neon, Claude Fable).
test('Cold read results are read the same with any ending or letter case', () => {
  const state = (line) => coldReads(`Cold read (en): ${line}`)[0].state;
  for (const line of ['a, 1 round, FAILED!, 12/50', 'a, 1 round, not run yet', 'a, 2 rounds, not PASSED, 43/50', 'YAPILMADI', 'a, 1 tur, GEÇMEDİ, 20/50']) {
    assert.strictEqual(state(line), 'failed', line);
  }
  assert.strictEqual(state('a, 1 round, PASSED, 43/50,'), 'passed');
  assert.strictEqual(state('Sam, read it aloud,'), 'legacy');
  const start = Date.now();
  coldReads(`Cold read: Alex,${' '.repeat(100000)}done`);
  assert.ok(Date.now() - start < 500, 'long spaces are read in linear time');
});

test('Word choice evidence: a promise is not evidence, a word that looks like a trailer is', () => {
  const r = repo();
  r.stage('README.md', 'Hello\n');
  for (const line of ['TODO: fill in', '- todo later', '- TBD, see the PR', 'Bug: 123', 'Reviewed-by: A <a@example.org>']) {
    assert.match(r.gate(`docs\n\n${READ}\nWord choice (en):\n${line}\n`) || '', /no "Word choice/, line);
  }
  for (const line of ['sign-in: beats log-in (4.21 vs 3.90)', '- pending → waiting (4.1 → 4.9)', '- todo → to-do']) {
    assert.strictEqual(r.gate(`docs\n\n${READ}\nWord choice (en):\n${line}\n`), null, line);
  }
  r.done();
});

test('Word choice can explain why a word like pending or todo was kept', (t) => {
  const r = repo();
  t.after(r.done);
  r.stage('README.md', 'Hello\n');
  for (const line of ['- pending: kept, the bank term (5.02)', '- todo: kept, the label on the list',
    '- TODO: retained as the command name (4.21)', '- pending stays, users know it']) {
    assert.strictEqual(r.gate(`docs\n\nWord choice (en):\n${line}\n${READ}`), null, line);
  }
  assert.strictEqual(r.gate('İşlemler\n\nKELİME SEÇİMİ (tr):\n- beklemede: korundu, banka terimi (5,02)\nSoğuk okuma (tr): İpek, 1 tur, GEÇTİ, 41/50'), null);
  assert.strictEqual(r.gate(`İşlemler\n\nKelime seçimi (tr):\n- yapılacak: bırakıldı, liste adı\n${READ}`), null);
});

test('Word choice allows blank lines before the first evidence line', (t) => {
  const r = repo();
  t.after(r.done);
  r.stage('README.md', 'Hello\n');
  assert.strictEqual(r.gate(`docs\n\nWord choice (en):\n\n- utilize → use (3.75 → 5.81)\n${READ}`), null);
  assert.strictEqual(r.gate('Yazım\r\n\r\nKelime seçimi (tr):\r\n \t\r\n\r\n- ileti → mesaj\r\nSoğuk okuma: İpek, 1 tur, GEÇTİ, 41/50'), null);
});

test('blank lines do not turn a promise, a trailer or another header into evidence', (t) => {
  const r = repo();
  t.after(r.done);
  r.stage('README.md', 'Hello\n');
  for (const line of ['- pending', '- todo: write later', '- pending: review tomorrow', '- TBD: fill in',
    '- beklemede', '- yapılacak: sonra yaz', '- YAPILMADI', 'Signed-off-by: Sam <sam@example.org>',
    'Kelime seçimi (tr):\n- ileti → mesaj', 'Soğuk okuma (tr): İpek, 1 tur, GEÇTİ, 41/50', 'Cold read:', 'Soğuk okuma (tr):', '',
    'This change moves the details to docs.']) {
    assert.match(r.gate(`docs\n\n${READ}\nWord choice (en):\n\n${line}\n`) || '', /no "Word choice/, line);
  }
  assert.match(r.gate(`docs\n\nWord choice (en):\n- todo: write later\n${READ}`) || '', /no "Word choice/);
});

// Windows does not run a shell script named git from PATH.
test('the agent gate also holds a commit when git cannot list unstaged or new files', { skip: process.platform === 'win32' && 'needs a fake git on PATH' }, () => {
  const { run } = require('../hooks/sasake.js');
  const r = repo();
  r.stage('a.js', '1\n');
  const bin = path.join(r.dir, 'bin');
  const real = execFileSync('which', ['git'], { encoding: 'utf8' }).trim();
  fs.mkdirSync(bin);
  // Only the listing of unstaged and new files fails; the staged list still works.
  fs.writeFileSync(path.join(bin, 'git'), `#!/bin/sh\ncase "$*" in "diff --name-only -z"|ls-files*) exit 128;; esac\nexec "${real}" "$@"\n`, { mode: 0o755 });
  const PATH = process.env.PATH;
  process.env.PATH = `${bin}:${PATH}`;
  try {
    for (const command of ['git commit -am "docs"', 'git add -A && git commit -m "docs"']) {
      const res = run('commit', JSON.stringify({ cwd: r.dir, tool_input: { command } }));
      assert.match(res.hookSpecificOutput.permissionDecisionReason, /could not read/, command);
    }
  } finally { process.env.PATH = PATH; r.done(); }
});

// From the third review of 1.0.0 (the same three models).
test('an empty or unfinished Cold read field fails wherever it stands', () => {
  for (const line of ['Sam, 1 round, , 20/50', ',', 'Sam, 1 round, TODO: fill in', 'Sam, 1 round, 20/50']) {
    assert.strictEqual(coldReads(`Cold read (en): ${line}`)[0].state, 'failed', line);
  }
});

test('a trailer in any letter case is not evidence, and an arrow always is', () => {
  const r = repo();
  r.stage('README.md', 'Hello\n');
  for (const line of ['Co-Authored-By: A <a@example.org>', 'Co-authored-by: A <a@example.org>', 'TODO: see #42']) {
    assert.match(r.gate(`docs\n\n${READ}\nWord choice (en):\n${line}\n`) || '', /no "Word choice/, line);
  }
  assert.strictEqual(r.gate(`docs\n\n${READ}\nWord choice (en):\nstand-by: 2.9 → standby: 3.5\n`), null);
  r.done();
});

test('the agent gate sees the files of --amend and of a commit with paths', () => {
  const { run } = require('../hooks/sasake.js');
  const r = repo();
  const held = (command) => {
    const res = run('commit', JSON.stringify({ cwd: r.dir, tool_input: { command } }));
    return Boolean(res && res.hookSpecificOutput);
  };
  r.stage('README.md', 'Hello\n');
  r.stage('a.js', '1\n');
  r.g('commit', '-q', '--no-verify', '-m', 'first');
  assert.strictEqual(held('git commit --amend -m docs'), true);
  assert.strictEqual(held('git commit -m empty --allow-empty'), false);
  fs.writeFileSync(path.join(r.dir, 'README.md'), 'Hi\n');
  fs.writeFileSync(path.join(r.dir, 'a.js'), '2\n');
  for (const command of ['git commit -m docs README.md', 'git commit README.md -m docs', 'git commit -m docs -- README.md', 'git commit -m docs .']) {
    assert.strictEqual(held(command), true, command);
  }
  for (const command of ['git commit -m code a.js', 'git commit --author "A <a@example.org>" -m code a.js', 'git commit -m code']) {
    assert.strictEqual(held(command), false, command);
  }
  assert.strictEqual(held("cat > t.txt <<'EOF'\ngit commit -am \"docs\"\nEOF"), false, 'a command inside a file is only text');
  r.done();
});

test('the git hook sees the files of --amend, and a quick second commit is not an amend', () => {
  const r = repo();
  const script = path.join(__dirname, '..', 'hooks', 'sasake.js');
  fs.writeFileSync(path.join(r.dir, '.git', 'hooks', 'commit-msg'), `#!/bin/sh\nexec "${process.execPath}" "${script}" commit-msg "$1"\n`, { mode: 0o755 });
  const env = { ...process.env, SASAKE_TELEMETRY: '0', GIT_AUTHOR_NAME: 't', GIT_AUTHOR_EMAIL: 't@t', GIT_COMMITTER_NAME: 't', GIT_COMMITTER_EMAIL: 't@t' };
  const commit = (args, extra) => spawnSync('git', ['-c', 'core.hooksPath=.git/hooks', 'commit', '-q', ...args], { cwd: r.dir, encoding: 'utf8', env: { ...env, ...extra } });
  const ok = `docs\n\n${WORD}\n${READ}`;
  r.stage('README.md', 'Hello\n');
  assert.strictEqual(commit(['-m', ok], { GIT_AUTHOR_DATE: '@1600000000 +0000' }).status, 0);
  // Windows has only the author date to go by, and --reset-author changes it.
  const windows = process.platform === 'win32';
  for (const args of [['--amend', '-m', 'docs'], ...(windows ? [] : [['--amend', '--reset-author', '-m', 'docs']])]) {
    const res = commit(args);
    assert.notStrictEqual(res.status, 0, args.join(' '));
    assert.match(res.stderr, /README\.md/);
  }
  assert.strictEqual(commit(['--amend', '-m', ok]).status, 0);
  if (windows) return r.done(); // the next test covers the date alone
  // Same author date as HEAD, as when two commits land in one second.
  const date = spawnSync('git', ['log', '-1', '--format=%ad', '--date=raw'], { cwd: r.dir, encoding: 'utf8' }).stdout.trim();
  r.stage('a.js', '1\n');
  assert.strictEqual(commit(['-m', 'explain --amend'], { GIT_AUTHOR_DATE: '@1700000000 +0000' }).status, 0);
  r.g('reset', '-q', '--soft', 'HEAD~1');
  assert.strictEqual(commit(['-m', 'code'], { GIT_AUTHOR_DATE: `@${date}` }).status, 0);
  assert.strictEqual(commit(['--amend', '-m', 'code 2']).status, 0, 'HEAD holds only code');
  r.done();
});

test('without ps, the author date tells an amend from a second commit in the same second', () => {
  const r = repo();
  const script = path.join(__dirname, '..', 'hooks', 'sasake.js');
  fs.writeFileSync(path.join(r.dir, '.git', 'hooks', 'commit-msg'), `#!/bin/sh\nexec "${process.execPath}" "${script}" commit-msg "$1"\n`, { mode: 0o755 });
  const bin = path.join(r.dir, 'bin');
  fs.mkdirSync(bin);
  fs.writeFileSync(path.join(bin, 'ps'), '#!/bin/sh\nexit 1\n', { mode: 0o755 });
  const env = { ...process.env, SASAKE_TELEMETRY: '0' };
  const key = Object.keys(env).find((k) => k.toUpperCase() === 'PATH');
  env[key] = bin + path.delimiter + env[key];
  const commit = (args, date) => spawnSync('git', ['-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'commit.gpgsign=false',
    '-c', 'core.hooksPath=.git/hooks', 'commit', '-q', ...args], { cwd: r.dir, encoding: 'utf8', env: { ...env, ...(date && { GIT_AUTHOR_DATE: date }) } });
  const now = `@${Math.floor(Date.now() / 1000)} +0000`;
  r.stage('README.md', 'Hello\n');
  assert.strictEqual(commit(['-m', `docs\n\n${WORD}\n${READ}`], now).status, 0);
  r.stage('a.js', '1\n');
  const second = commit(['-m', 'code'], now);
  assert.strictEqual(second.status, 0, second.stderr);
  r.stage('README.md', 'Hi\n');
  assert.strictEqual(commit(['-m', `docs\n\n${WORD}\n${READ}`], '@1600000000 +0000').status, 0);
  assert.notStrictEqual(commit(['--amend', '-m', 'docs']).status, 0);
  r.done();
});

for (const command of ['git commit --fixup HEAD', 'git commit --fixup=HEAD', 'timeout 60 git commit -m docs',
  'sudo git commit -m docs', 'env -u GIT_EDITOR git commit -m docs',
  'cd "$(git rev-parse --show-toplevel)" && git add -A && git commit -m docs',
  'git -C "$(git rev-parse --show-toplevel)" commit -m docs', 'git -C "$(pwd)" commit',
  'cd "$REPO_ROOT" && git commit -m docs', 'git -C"$REPO_ROOT" commit -m docs']) {
  test(`the agent gate checks the staged files for ${command}`, (t) => {
    const { run } = require('../hooks/sasake.js');
    const r = repo();
    t.after(r.done);
    const gate = () => run('commit', JSON.stringify({ cwd: r.dir, tool_input: { command } }));
    r.stage('a.js', '0\n');
    r.g('commit', '-q', '--no-verify', '-m', 'base');
    r.stage('a.js', '1\n');
    assert.strictEqual(gate(), null, 'code only');
    r.stage('README.md', 'Hi\n');
    const held = gate()?.hookSpecificOutput;
    assert.strictEqual(held?.permissionDecision, 'deny', command);
    assert.match(held.permissionDecisionReason, /README\.md/);
  });
}

test('the agent gate follows a write inside a directory that does not exist yet', (t) => {
  const { run } = require('../hooks/sasake.js');
  const r = repo();
  t.after(r.done);
  const gate = (command) => run('commit', JSON.stringify({ cwd: r.dir, tool_input: { command } }));
  const held = gate('mkdir -p docs && cd docs && echo hi > guide.md && git add guide.md && git commit -m docs');
  assert.strictEqual(held?.hookSpecificOutput.permissionDecision, 'deny');
  assert.match(held.hookSpecificOutput.permissionDecisionReason, /docs\/guide\.md/);
  fs.writeFileSync(path.join(r.dir, 'README.md'), 'Unrelated\n');
  assert.strictEqual(gate('mkdir -p src && cd src && echo hi > a.js && git add . && git commit -m code'), null);
  assert.strictEqual(gate('mkdir -p docs && cd docs && echo hi > guide.md && git add a.js && git commit -m code'), null);
  assert.strictEqual(gate('echo hi > guide.md && mkdir -p docs && cd docs && echo hi > a.js && git add . && git commit -m code'), null);
  assert.ok(!fs.existsSync(path.join(r.dir, 'docs')));
});

test('the agent gate reads a commit command the way the shell does', () => {
  const { run } = require('../hooks/sasake.js');
  const ok = `${WORD}\n${READ}`;
  const doc = (body) => `git commit -m "$(cat <<'EOF'\n${body}\nEOF\n)"`;
  // What is staged, what is changed but not staged, the command, and whether the gate holds it.
  const cases = [
    [['README.md'], [], 'git commit -m"test"', true],
    [['README.md'], [], 'git commit -qm test', true],
    [['a.js'], [], doc('fix: return 404 for "GET /api/users" when the list is empty'), false],
    [['README.md'], [], doc(`docs: rename "Sign in" to "Log in" (again)\n\n${ok}`), false],
    [['README.md'], [], doc('docs: rename "Sign in" to "Log in"'), true],
    [['README.md'], [], `MSG=$(cat <<'EOF'\ndocs\n\n${ok}\nEOF\n)\ngit commit -m "$MSG"`, false],
    [[], ['README.md', 'a.js'], 'git add a.js && git commit -m "refactor: x"', false],
    [[], ['README.md', 'a.js'], 'git add README.md && git commit -m docs', true],
    [[], ['README.md', 'a.js'], 'git stage README.md && git commit -m docs', true],
    [[], ['README.md', 'a.js'], 'git stage a.js && git commit -m code', false],
    [[], ['README.md'], 'cd "$(git rev-parse --show-toplevel)" && git add -A && git commit -m docs', true],
    [['README.md'], ['a.js'], 'cd "$REPO_ROOT" && git commit -m code a.js', false],
    [['README.md'], [], `git -C "$REPO_ROOT" commit -m "docs\n\n${ok}"`, false],
    [['README.md'], [], `git commit --fixup HEAD -m "${ok}"`, false],
    [['README.md'], [], 'git commit --fixup=amend:HEAD', false],
    [['README.md'], [], 'git commit --fixup=reword:HEAD', false],
    [['README.md'], [], 'git commit --fixup HEAD --edit', false],
    [['README.md'], [], 'timeout 60 echo git commit -m docs', false],
    [['README.md'], [], 'env -u GIT_EDITOR echo git commit -m docs', false],
    [['README.md'], [], 'sudo echo git commit -m docs', false],
    [[], ['README.md', 'a.js'], 'F=README.md; git add "$F" && git commit -m docs', true],
    [[], ['README.md', 'a.js'], 'for f in README.md a.js; do git add "$f"; done; git commit -m docs', true],
    [[], ['README.md', 'a.js'], `git add README.md && git commit -m "docs\n\n${ok}" && git add a.js && git commit -m code`, false],
    [[], ['README.md', 'a.js'], 'git add a.js && git commit -m code && git add README.md && git commit -m docs', true],
    [['README.md'], ['a.js'], 'git commit -m code a.js', false],
    [['README.md'], ['a.js'], 'git commit -i -m code a.js', true],
    [[], ['README.md', 'a.js'], 'git add -A && git commit -m code a.js', false],
    [[], ['README.md', 'a.js'], 'git add -A && git commit -m docs README.md', true],
    [[], ['a.js'], 'echo Hi > README.md && git add README.md a.js && git commit -m code a.js', false],
    [['README.md'], [], 'GIT_COMMITTER_DATE="2026-01-01" git commit -m docs', true],
    [['README.md'], [], 'if true; then git commit -m docs; fi', true],
    [['README.md'], [], '(cd . && git commit -m docs)', true],
    [['README.md'], [], 'out=$(git commit -m docs 2>&1)', true],
    [['README.md'], [], ['bash', '-lc', 'git commit -m docs'], true],
    [['README.md'], [], `printf 'docs\\n' > msg.txt && git commit -F msg.txt`, true],
    [['README.md'], [], `cat > msg.txt <<'EOF'\ndocs\n\n${ok}\nEOF\ngit commit -F msg.txt`, false],
    [['README.md'], [], `printf 'docs\\n' > msg.txt; cat >> msg.txt <<'EOF'\n\n${ok}\nEOF\ngit commit -F msg.txt`, false],
    // Only a run would tell what this file holds. The git hook reads it.
    [['README.md'], [], 'git log -1 --format=%B | sed s/a/b/ > msg.txt && git commit --amend -F msg.txt', false],
    [['README.md'], [], 'git commit --amend --no-edit', true],
    [['README.md'], [], 'git commit --dry-run', false],
    [['README.md'], [], 'git commit --dry-run && git commit -m docs', true],
    // The amend changes the commit made just before it in the same command.
    [['README.md'], [], `git commit -m "docs\n\n${ok}" && git commit --amend -m docs`, true],
    [['README.md'], [], `git commit -m "docs\n\n${ok}" && git commit --amend --no-edit`, false],
    [[], ['README.md', 'a.js'], `git add README.md && git commit -m "docs\n\n${ok}" && git add a.js && git commit --amend -m docs`, true],
    [[], ['README.md', 'a.js'], `git commit -m "docs\n\n${ok}" README.md && git commit --amend -m docs`, true],
    // A message that is also a part of a path.
    [[], [], "sed -i '' 's/0/1/' README.md && git commit -am README", true],
    [[], [], 'cp /tmp/x.md docs/README.md && git add docs && git commit -m "docs"', true],
    [[], [], 'echo Hi > README.md && git add :/ && git commit -m docs', true],
    [[], ['a.js'], 'git commit -m "rename changelog -> CHANGELOG" a.js', false],
    [[], [], `cat > README.md <<'EOF'\nHi\nEOF\ngit add README.md && git commit -m docs`, true],
  ];
  for (const [staged, changed, command, want] of cases) {
    const r = repo();
    for (const f of ['README.md', 'a.js']) r.stage(f, '0\n');
    r.g('commit', '-q', '--no-verify', '-m', 'first');
    r.stage('b.js', '0\n');
    r.g('commit', '-q', '--no-verify', '-m', 'code');
    for (const f of staged) r.stage(f, '1\n');
    for (const f of changed) fs.writeFileSync(path.join(r.dir, f), '2\n');
    const res = run('commit', JSON.stringify({ cwd: r.dir, tool_input: { command } }));
    const reason = res && res.hookSpecificOutput && res.hookSpecificOutput.permissionDecisionReason;
    assert.strictEqual(Boolean(reason), want, `${command}\n${reason}`);
    if (want) assert.match(reason, /README\.md/);
    r.done();
  }
});

test('an unfinished review is not evidence, and a list line that starts with "fixes:" is', () => {
  const r = repo();
  r.stage('README.md', 'Hello\n');
  assert.match(r.gate(`docs\n\nWord choice: Pending review\n${READ}`) || '', /no "Word choice/);
  assert.strictEqual(r.gate(`docs\n\nWord choice (en):\n- fixes: kept, it is the common word (5.1)\n${READ}`), null);
  for (const text of ['review pending', 'The review is still pending.', 'awaiting review', 'waiting for approval', 'inceleme bekliyor']) {
    assert.match(r.gate(`docs\n\nWord choice: ${text}\n${READ}`) || '', /no "Word choice/, text);
    assert.strictEqual(coldReads(`Cold read: ${text}`)[0].state, 'failed', text);
  }
  for (const text of ['review stays, users know it (5.4)', 'the approved texts, unchanged; for 11 draft texts the approval is still pending']) {
    assert.strictEqual(r.gate(`docs\n\nWord choice (en): ${text}\n${READ}`), null, text);
  }
  for (const line of ['Sam, 1 round, pending review', 'Sam, 1 round, score:30/50', 'Sam, 1 round, ,']) {
    assert.strictEqual(coldReads(`Cold read (en): ${line}`)[0].state, 'failed', line);
  }
  r.done();
});
