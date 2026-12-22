'use strict';
process.env.SASAKE_TELEMETRY = '0';
const test = require('node:test');
const assert = require('node:assert');
const { execFileSync, spawnSync } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { run, commitMsg } = require('../hooks/sasake.js');

const HOOK = path.join(__dirname, '..', 'hooks', 'sasake.js');

function makeRepo() {
  const dir = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'sasake-lion-')));
  const git = (...a) => execFileSync(
    'git',
    ['-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'commit.gpgsign=false', ...a],
    { cwd: dir, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] },
  ).trim();
  git('init', '-q');
  return { dir, git, cleanup: () => fs.rmSync(dir, { recursive: true, force: true }) };
}

test('non-ASCII user-facing file paths do not bypass commit-msg or agent commit gates', () => {
  const r = makeRepo();
  try {
    fs.mkdirSync(path.join(r.dir, 'docs'));
    fs.writeFileSync(path.join(r.dir, 'docs', 'başlangıç.md'), 'Merhaba\n');
    r.git('add', 'docs/başlangıç.md');

    const msgFile = path.join(r.dir, '.git', 'COMMIT_EDITMSG');
    fs.writeFileSync(msgFile, 'Add Turkish guide without notes\n');
    const refusal = commitMsg(msgFile, r.dir);
    assert.ok(refusal, 'git commit-msg hook must block docs/başlangıç.md without Word choice and Cold read');

    const agentRes = run('commit', JSON.stringify({
      cwd: r.dir,
      tool_name: 'Bash',
      tool_input: { command: 'git commit -m "Add Turkish guide without notes"' },
    }));
    assert.strictEqual(agentRes?.hookSpecificOutput?.permissionDecision, 'deny');
  } finally {
    r.cleanup();
  }
});

test('untracked user-facing files staged with git add && git commit do not bypass agent commit gate', () => {
  const r = makeRepo();
  try {
    fs.writeFileSync(path.join(r.dir, 'CHANGELOG.md'), '## 1.0.0\n');
    const res = run('commit', JSON.stringify({
      cwd: r.dir,
      tool_name: 'Bash',
      tool_input: { command: 'git add CHANGELOG.md && git commit -m "Add changelog without notes"' },
    }));
    assert.strictEqual(res?.hookSpecificOutput?.permissionDecision, 'deny');
  } finally {
    r.cleanup();
  }
});

test('Turkish uppercase KELİME SEÇİMİ header is recognized by WORD regex', () => {
  const r = makeRepo();
  try {
    fs.writeFileSync(path.join(r.dir, 'README.md'), 'Merhaba\n');
    r.git('add', 'README.md');
    const msgFile = path.join(r.dir, '.git', 'COMMIT_EDITMSG');
    fs.writeFileSync(
      msgFile,
      'Güncelleme\n\nKELİME SEÇİMİ (tr):\n- platform -> site\nSOĞUK OKUMA (tr): codex, 1 tur, GEÇTİ, 41/50\n',
    );
    const res = spawnSync(process.execPath, [HOOK, 'commit-msg', msgFile], {
      cwd: r.dir,
      encoding: 'utf8',
      env: { ...process.env, SASAKE_TELEMETRY: '0' },
    });
    assert.strictEqual(res.status, 0, res.stderr);
  } finally {
    r.cleanup();
  }
});
