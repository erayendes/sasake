'use strict';
const test = require('node:test');
const assert = require('node:assert');
const { execFileSync } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { run, isUserFacing } = require('../hooks/sasake.js');

const j = (o) => JSON.stringify(o);

test('user-facing paths', () => {
  for (const p of ['README.md', 'docs/guide.md', 'CHANGELOG.md', 'fastlane/metadata/tr/release_notes.txt',
    'App/Localizable.xcstrings', 'app/src/main/res/values-tr/strings.xml', 'web/locales/de.json', 'lib/l10n/app_en.arb']) {
    assert.ok(isUserFacing(p), p);
  }
  for (const p of ['src/app.ts', 'package.json', 'notes/readme.md', 'node_modules/x/README.md', '.claude/x/README.md']) {
    assert.ok(!isUserFacing(p), p);
  }
});

test('prompt reminder', () => {
  assert.match(run('prompt', j({ prompt: "Write the What's New text for 2.5" })).hookSpecificOutput.additionalContext, /sasake/);
  assert.ok(run('prompt', j({ prompt: 'sürüm notlarını yaz' })));
  assert.strictEqual(run('prompt', j({ prompt: 'fix the crash in the parser' })), null);
});

test('edit reminder', () => {
  assert.ok(run('edit', j({ tool_name: 'Edit', tool_input: { file_path: '/p/README.md' } })));
  assert.strictEqual(run('edit', j({ tool_name: 'Edit', tool_input: { file_path: '/p/src/a.ts' } })), null);
  assert.ok(run('edit', j({ tool_name: 'mcp__asc__update_app_store_version_localization', tool_input: {} })));
  assert.strictEqual(run('edit', j({ tool_name: 'mcp__asc__list_app_store_version_localizations', tool_input: {} })), null);
});

test('commit gate', () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'sasake-'));
  const g = (...a) => execFileSync('git', a, { cwd: dir, stdio: 'ignore' });
  g('init', '-q');
  fs.writeFileSync(path.join(dir, 'README.md'), 'Hello\n');
  fs.writeFileSync(path.join(dir, 'a.js'), '1\n');
  const commit = (command) => run('commit', j({ cwd: dir, tool_input: { command } }));

  g('add', 'a.js');
  assert.strictEqual(commit('git commit -m "code only"'), null, 'code-only commit passes');

  g('add', 'README.md');
  const held = commit('git commit -m "Update readme"');
  assert.strictEqual(held.hookSpecificOutput.permissionDecision, 'deny');
  assert.match(held.hookSpecificOutput.permissionDecisionReason, /README\.md/);
  const noRead = commit('git commit -m "Update readme\n\nWord choice (en):\n- utilize → use"');
  assert.match(noRead.hookSpecificOutput.permissionDecisionReason, /no "Cold read/, 'word choice alone is not enough');
  assert.doesNotMatch(noRead.hookSpecificOutput.permissionDecisionReason, /no "Word choice/);
  assert.strictEqual(commit('git commit -m "Update readme\n\nWord choice (en):\n- utilize → use\nCold read (en): 1 round, 2 sentences rewritten"'), null);
  assert.strictEqual(commit('git commit -m "Fix typo\n\nKelime seçimi: yok (yazım düzeltmesi)\nSoğuk okuma: yok (yazım düzeltmesi)"'), null);
  assert.strictEqual(commit('git commit'), null, 'editor commit is not inspected');
  assert.strictEqual(commit('git status'), null);

  g('-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 'base', '--no-verify');
  const same = commit(`python3 -c 'open("README.md","a").write("x")' && git commit -am "Update"`);
  assert.strictEqual(same?.hookSpecificOutput.permissionDecision, 'deny', 'edit and commit in one command');
  fs.rmSync(dir, { recursive: true, force: true });
});

test('codex: apply_patch paths and argv commands', () => {
  const patch = '*** Begin Patch\n*** Update File: fastlane/metadata/en-US/release_notes.txt\n@@\n-a\n+b\n*** End Patch';
  assert.ok(run('edit', j({ tool_name: 'apply_patch', tool_input: { input: patch } })));
  assert.strictEqual(run('edit', j({ tool_name: 'apply_patch', tool_input: { input: '*** Update File: src/a.ts' } })), null);
  assert.strictEqual(run('commit', j({ tool_input: { command: ['bash', '-lc', 'ls'] } })), null);
});

test('git commit-msg hook holds the commit in any agent', () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'sasake-git-'));
  const g = (...a) => execFileSync('git', a, { cwd: dir, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] });
  g('init', '-q'); g('config', 'user.email', 't@t'); g('config', 'user.name', 't');
  execFileSync('node', [path.join(__dirname, '..', 'cli', 'sasake.js'), 'git-hook'], { cwd: dir, stdio: 'ignore' });
  fs.writeFileSync(path.join(dir, 'README.md'), 'Hi\n');
  g('add', 'README.md');
  assert.throws(() => g('commit', '-q', '-m', 'docs'), /Word choice/);
  assert.throws(() => g('commit', '-q', '-m', 'docs\n\nWord choice: none (first draft)'), /Cold read/);
  g('commit', '-q', '-m', 'docs\n\nWord choice: none (first draft)\nCold read: none (first draft)');
  fs.writeFileSync(path.join(dir, 'a.js'), '1\n');
  g('add', 'a.js');
  g('commit', '-q', '-m', 'code');
  fs.rmSync(dir, { recursive: true, force: true });
});

test('shell commands that write user-facing files', () => {
  const edit = (command) => run('edit', j({ tool_name: 'Bash', tool_input: { command } }));
  for (const c of ["cat > README.md <<'EOF'\nhi\nEOF", 'echo hi >> docs/guide.md', "sed -i '' 's/a/b/' CHANGELOG.md",
    'python3 - <<EOF\np="README.md"; open(p,"w").write(s)\nEOF', 'cp /tmp/notes.txt fastlane/metadata/tr/release_notes.txt',
    'echo x | tee locales/de.json']) {
    assert.ok(edit(c), c);
  }
  assert.ok(edit('echo x | tee CHANGELOG'), 'bare capital file name');
  for (const c of ['cat README.md', 'grep -n foo README.md', 'echo hi > /tmp/out.txt', 'npm test', 'cat README.md > /tmp/copy',
    'python3 - <<EOF\nkw=["changelog","readme"]; open("package.json","w").write(s)\nEOF']) {
    assert.strictEqual(edit(c), null, c);
  }
});
