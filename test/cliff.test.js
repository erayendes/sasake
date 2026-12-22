'use strict';
// The git-cliff template in docs/commit-gate.md renders the Word choice lines under each entry, indented.
const test = require('node:test');
const assert = require('node:assert');
const { execFileSync, spawnSync } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');

const hasCliff = spawnSync('git-cliff', ['--version'], { stdio: 'ignore' }).status === 0;
test('docs git-cliff template', { skip: !hasCliff && 'needs git-cliff on PATH' }, () => {
  const doc = fs.readFileSync(path.join(__dirname, '..', 'docs', 'commit-gate.md'), 'utf8');
  const toml = doc.match(/```toml\n([\s\S]*?)```/)[1];
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'sasake-cliff-'));
  const g = (...a) => execFileSync('git', ['-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'commit.gpgsign=false', ...a], { cwd: dir });
  g('init', '-q');
  g('commit', '-q', '--allow-empty', '-m', 'feat: Shorter store text\n\nWord choice (en):\n- utilize → use (3.75 → 5.81)\nCold read (en): fresh, 1 round, PASSED, 41/50');
  fs.writeFileSync(path.join(dir, 'cliff.toml'), `${toml}\n[git]\nconventional_commits = true\ncommit_parsers = [{ message = "^feat", group = "features" }]\n`);
  const out = execFileSync('git-cliff', ['-c', 'cliff.toml'], { cwd: dir, encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] });
  assert.match(out, /- Shorter store text\n {2}Word choice \(en\):\n {2}- utilize → use \(3\.75 → 5\.81\)/);
  assert.doesNotMatch(out, /Cold read/);
  fs.rmSync(dir, { recursive: true, force: true });
});
