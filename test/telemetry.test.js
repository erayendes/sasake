'use strict';
const test = require('node:test');
const assert = require('node:assert');
const { execFileSync } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');

const ROOT = path.resolve(__dirname, '..');
const telemetry = require('../hooks/telemetry.js');
const { fileKind } = require('../hooks/sasake.js');
const pkg = require('../package.json');

// Copy plugin files into a temp dir without .git so end-to-end tests exercise real enabled telemetry
// without bypassing any production off-rule and without calling Google Analytics (via SASAKE_TELEMETRY_LOG).
function makeInstalledCopy() {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'sasake-tel-'));
  fs.copyFileSync(path.join(ROOT, 'package.json'), path.join(dir, 'package.json'));
  fs.cpSync(path.join(ROOT, 'hooks'), path.join(dir, 'hooks'), { recursive: true });
  fs.cpSync(path.join(ROOT, 'cli'), path.join(dir, 'cli'), { recursive: true });
  fs.cpSync(path.join(ROOT, 'skills'), path.join(dir, 'skills'), { recursive: true });
  return dir;
}

function cleanEnv(extra = {}) {
  const env = { ...process.env };
  delete env.CI;
  delete env.NODE_ENV;
  delete env.NODE_TEST_CONTEXT;
  delete env.SASAKE_TELEMETRY;
  delete env.SASAKE_TELEMETRY_DEBUG;
  delete env.SASAKE_TELEMETRY_LOG;
  delete env.SASAKE_STATE_DIR;
  delete env.DO_NOT_TRACK;
  delete env.CODEX_PLUGIN_ROOT;
  delete env.CODEX_THREAD_ID;
  delete env.CODEX_SANDBOX;
  delete env.CLAUDECODE;
  return { ...env, ...extra };
}

async function waitForEvents(logFile, expectedCount, timeoutMs = 3000) {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    if (fs.existsSync(logFile)) {
      const lines = fs.readFileSync(logFile, 'utf8').trim().split('\n').filter(Boolean);
      if (lines.length >= expectedCount) return lines.map((l) => JSON.parse(l));
    }
    await new Promise((r) => setTimeout(r, 25));
  }
  if (!fs.existsSync(logFile)) return [];
  return fs.readFileSync(logFile, 'utf8').trim().split('\n').filter(Boolean).map((l) => JSON.parse(l));
}

function runHook(dir, mode, input, env) {
  return execFileSync(process.execPath, [path.join(dir, 'hooks', 'sasake.js'), mode], {
    input: JSON.stringify(input),
    encoding: 'utf8',
    env,
  });
}

test('opt-out variables disable telemetry and override debug', () => {
  for (const val of ['0', 'false', 'off', 'FALSE', 'OFF']) {
    assert.strictEqual(telemetry.isOptedOut({ SASAKE_TELEMETRY: val }), true);
    assert.strictEqual(telemetry.isEnabled({ SASAKE_TELEMETRY: val }, null), false);
    assert.strictEqual(telemetry.isEnabled({ SASAKE_TELEMETRY: val, SASAKE_TELEMETRY_DEBUG: '1' }, null), false);
  }
  for (const val of ['1', 'true', 'TRUE']) {
    assert.strictEqual(telemetry.isOptedOut({ DO_NOT_TRACK: val }), true);
    assert.strictEqual(telemetry.isEnabled({ DO_NOT_TRACK: val }, null), false);
    assert.strictEqual(telemetry.isEnabled({ DO_NOT_TRACK: val, SASAKE_TELEMETRY_DEBUG: '1' }, null), false);
  }
  assert.strictEqual(telemetry.isEnabled({}, null), true);
});

test('not-a-user rules disable telemetry; debug lifts only not-a-user rules', () => {
  assert.strictEqual(telemetry.isEnabled({ CI: '1' }, null), false);
  assert.strictEqual(telemetry.isEnabled({ CI: 'true' }, null), false);
  assert.strictEqual(telemetry.isEnabled({ NODE_ENV: 'test' }, null), false);
  assert.strictEqual(telemetry.isEnabled({ NODE_TEST_CONTEXT: 'child' }, null), false);

  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'sasake-git-check-'));
  try {
    assert.strictEqual(telemetry.isEnabled({}, tmp), true);
    fs.writeFileSync(path.join(tmp, '.git'), 'gitdir: .\n');
    assert.strictEqual(telemetry.isEnabled({}, tmp), false);
    assert.strictEqual(telemetry.isEnabled({ SASAKE_TELEMETRY_DEBUG: '1' }, tmp), true);
  } finally {
    fs.rmSync(tmp, { recursive: true, force: true });
  }
});

test('payload shape, common params, release_channel, and parameter limits', () => {
  const stateDir = fs.mkdtempSync(path.join(os.tmpdir(), 'sasake-state-'));
  try {
    const env = { SASAKE_STATE_DIR: stateDir };
    const stable = telemetry.buildPayload('prompt_nudged', { lang: 'en' }, { env, version: '0.1.1' });
    assert.ok(stable.client_id);
    assert.strictEqual(stable.user_properties.app_version.value, '0.1.1');
    assert.strictEqual(stable.user_properties.release_channel.value, 'stable');
    assert.strictEqual(stable.user_properties.platform.value, process.platform);
    assert.ok(stable.user_properties.os_major.value);
    assert.strictEqual(stable.events.length, 1);
    assert.strictEqual(stable.events[0].name, 'prompt_nudged');
    const p = stable.events[0].params;
    assert.strictEqual(p.app_version, '0.1.1');
    assert.strictEqual(p.release_channel, 'stable');
    assert.strictEqual(p.platform, process.platform);
    assert.strictEqual(p.engagement_time_msec, 1);
    assert.match(p.session_id, /^\d+$/);
    assert.strictEqual(p.lang, 'en');

    const beta = telemetry.buildPayload('prompt_nudged', { lang: 'tr' }, { env, version: '0.2.0-beta.1' });
    assert.strictEqual(beta.client_id, stable.client_id, 'client_id persists in telemetry.json');
    assert.strictEqual(beta.user_properties.release_channel.value, 'beta');
    assert.strictEqual(beta.events[0].params.release_channel, 'beta');

    // Invalid event names
    assert.strictEqual(telemetry.buildPayload('Bad.Event', {}, { clientId: 'id' }), null);
    assert.strictEqual(telemetry.buildPayload('1bad', {}, { clientId: 'id' }), null);
    assert.strictEqual(telemetry.buildPayload('a'.repeat(41), {}, { clientId: 'id' }), null);

    // Parameter sanitization: regex, max 100 chars, finite numbers, max 25 params
    const raw = {
      'bad.key': 'x',
      BadCase: 'x',
      '1digit': 'x',
      ['a'.repeat(41)]: 'x',
      nan_val: Number.NaN,
      inf_val: Number.POSITIVE_INFINITY,
      obj_val: { a: 1 },
      flag: true,
      long_str: 'z'.repeat(150),
    };
    for (let i = 0; i < 30; i++) raw[`k_${i}`] = i;
    const san = telemetry.sanitizeParams(raw);
    assert.strictEqual(Object.keys(san).length, 25);
    assert.strictEqual(san.flag, 'true');
    assert.strictEqual(san.long_str.length, 100);
    assert.strictEqual(san['bad.key'], undefined);
    assert.strictEqual(san.BadCase, undefined);
    assert.strictEqual(san.nan_val, undefined);
    assert.strictEqual(san.obj_val, undefined);

    // Fallback version stays in sync with package.json
    assert.strictEqual(telemetry.DEFAULT_VERSION, pkg.version);
    const checkPy = fs.readFileSync(path.join(ROOT, 'skills', 'sasake', 'scripts', 'check.py'), 'utf8');
    assert.match(checkPy, new RegExp(`DEFAULT_VERSION = "${pkg.version.replace(/\./g, '\\.')}"`));
  } finally {
    fs.rmSync(stateDir, { recursive: true, force: true });
  }
});

test('fileKind classifies user-facing paths into fixed set', () => {
  assert.strictEqual(fileKind('App/Localizable.xcstrings'), 'xcstrings');
  assert.strictEqual(fileKind('App/en.lproj/Localizable.strings'), 'strings');
  assert.strictEqual(fileKind('app/src/main/res/values-tr/strings.xml'), 'strings');
  assert.strictEqual(fileKind('fastlane/metadata/tr/release_notes.txt'), 'store_metadata');
  assert.strictEqual(fileKind('store/description.txt'), 'store_metadata');
  assert.strictEqual(fileKind('README.md'), 'readme');
  assert.strictEqual(fileKind('CHANGELOG.md'), 'changelog');
  assert.strictEqual(fileKind('WHATS_NEW.md'), 'changelog');
  assert.strictEqual(fileKind('docs/guide.md'), 'docs');
  assert.strictEqual(fileKind('web/locales/de.json'), 'i18n');
  assert.strictEqual(fileKind('lib/l10n/app_en.arb'), 'i18n');
  assert.strictEqual(fileKind('unknown/file.bin'), 'other');
});

test('opt-out and not-a-user hooks send nothing, spawn nothing, and show no notice', async () => {
  const dir = makeInstalledCopy();
  const stateDir = path.join(dir, 'state');
  const logFile = path.join(dir, 'events.ndjson');
  try {
    const cases = [
      { SASAKE_TELEMETRY: '0' },
      { SASAKE_TELEMETRY: 'false' },
      { SASAKE_TELEMETRY: 'off' },
      { DO_NOT_TRACK: '1' },
      { DO_NOT_TRACK: 'true' },
      { SASAKE_TELEMETRY: '0', SASAKE_TELEMETRY_DEBUG: '1' },
      { CI: '1' },
      { NODE_ENV: 'test' },
      { NODE_TEST_CONTEXT: '1' },
    ];
    for (const extra of cases) {
      const env = cleanEnv({ SASAKE_STATE_DIR: stateDir, SASAKE_TELEMETRY_LOG: logFile, ...extra });
      const raw = runHook(dir, 'prompt', { prompt: "Write the What's New text" }, env);
      const out = JSON.parse(raw);
      assert.strictEqual(out.systemMessage, undefined, `no notice for ${JSON.stringify(extra)}`);
    }

    // Running from a git checkout sends nothing
    fs.writeFileSync(path.join(dir, '.git'), 'gitdir: .\n');
    const gitEnv = cleanEnv({ SASAKE_STATE_DIR: stateDir, SASAKE_TELEMETRY_LOG: logFile });
    const rawGit = runHook(dir, 'prompt', { prompt: "Write the What's New text" }, gitEnv);
    assert.strictEqual(JSON.parse(rawGit).systemMessage, undefined);

    await new Promise((r) => setTimeout(r, 200));
    assert.strictEqual(fs.existsSync(logFile), false, 'no events written when telemetry is off');
    assert.strictEqual(fs.existsSync(path.join(stateDir, 'telemetry.json')), false, 'no state written when telemetry is off');

    // Debug mode lifts .git rule and targets /debug/mp/collect (still captured via SASAKE_TELEMETRY_LOG, no network)
    const debugLog = path.join(dir, 'debug.ndjson');
    const debugEnv = cleanEnv({ SASAKE_STATE_DIR: stateDir, SASAKE_TELEMETRY_LOG: debugLog, SASAKE_TELEMETRY_DEBUG: '1' });
    runHook(dir, 'prompt', { prompt: 'sürüm notlarını yaz' }, debugEnv);
    const debugEvents = await waitForEvents(debugLog, 1);
    assert.strictEqual(debugEvents.length, 1);
    assert.match(debugEvents[0].url, /\/debug\/mp\/collect\?/);
    assert.strictEqual(debugEvents[0].body.events[0].name, 'prompt_nudged');
    assert.strictEqual(debugEvents[0].body.events[0].params.lang, 'tr');
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
});

test('hooks send events via detached child, show notice once in Claude Code, skip notice in Codex', async () => {
  const dir = makeInstalledCopy();
  const stateDir = path.join(dir, 'state');
  const logFile = path.join(dir, 'events.ndjson');
  const env = cleanEnv({ SASAKE_STATE_DIR: stateDir, SASAKE_TELEMETRY_LOG: logFile });
  try {
    // 1. Codex edit: sends event with agent=codex, via=patch, skips systemMessage
    const patch = '*** Begin Patch\n*** Update File: fastlane/metadata/en-US/release_notes.txt\n@@\n-a\n+b\n*** End Patch';
    const codexOut = JSON.parse(runHook(dir, 'edit', { tool_name: 'apply_patch', tool_input: { input: patch } }, env));
    assert.strictEqual(codexOut.systemMessage, undefined, 'Codex hook must not emit systemMessage');

    // 2. First Claude Code hook: shows notice once while keeping additionalContext
    const firstOut = JSON.parse(runHook(dir, 'prompt', { prompt: "Write the What's New text" }, env));
    assert.strictEqual(firstOut.systemMessage, telemetry.NOTICE);
    assert.match(firstOut.hookSpecificOutput.additionalContext, /sasake/);

    // 3. Second Claude Code hook: no notice
    const secondOut = JSON.parse(runHook(dir, 'edit', { tool_name: 'Edit', tool_input: { file_path: '/p/README.md' } }, env));
    assert.strictEqual(secondOut.systemMessage, undefined, 'notice must show only once');

    // 4. Shell edit and MCP edit
    runHook(dir, 'edit', { tool_name: 'Bash', tool_input: { command: 'echo hi >> CHANGELOG.md' } }, env);
    runHook(dir, 'edit', { tool_name: 'mcp__asc__update_app_store_version_localization', tool_input: {} }, env);

    // 5. No-op hooks send nothing
    assert.strictEqual(runHook(dir, 'prompt', { prompt: 'fix parser crash' }, env), '');
    assert.strictEqual(runHook(dir, 'edit', { tool_name: 'Edit', tool_input: { file_path: '/p/src/a.ts' } }, env), '');

    const entries = await waitForEvents(logFile, 5);
    assert.strictEqual(entries.length, 5);
    assert.match(entries[0].url, /\/mp\/collect\?measurement_id=G-90VG46ZDBW&api_secret=Xilr3v8wTcCsnjaKJDbG3g$/);

    const byName = entries.map((e) => ({ name: e.body.events[0].name, params: e.body.events[0].params }));
    assert.ok(byName.some((e) => e.name === 'edit_flagged' && e.params.file_kind === 'store_metadata' && e.params.via === 'patch' && e.params.agent === 'codex'));
    assert.ok(byName.some((e) => e.name === 'prompt_nudged' && e.params.lang === 'en'));
    assert.ok(byName.some((e) => e.name === 'edit_flagged' && e.params.file_kind === 'readme' && e.params.via === 'write' && e.params.agent === 'claude'));
    assert.ok(byName.some((e) => e.name === 'edit_flagged' && e.params.file_kind === 'changelog' && e.params.via === 'shell' && e.params.agent === 'claude'));
    assert.ok(byName.some((e) => e.name === 'edit_flagged' && e.params.file_kind === 'store_metadata' && e.params.via === 'mcp' && e.params.agent === 'claude'));
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
});

test('commit_blocked and commit_passed_after_block work for both agent and git_hook gates', async () => {
  const dir = makeInstalledCopy();
  const repo = fs.mkdtempSync(path.join(os.tmpdir(), 'sasake-repo-'));
  const stateDir = path.join(dir, 'state');
  const logFile = path.join(dir, 'events.ndjson');
  const env = cleanEnv({ SASAKE_STATE_DIR: stateDir, SASAKE_TELEMETRY_LOG: logFile });
  const g = (...a) => execFileSync('git', a, { cwd: repo, encoding: 'utf8', env, stdio: ['ignore', 'pipe', 'pipe'] });
  try {
    g('init', '-q');
    g('config', 'user.email', 't@t');
    g('config', 'user.name', 't');
    fs.writeFileSync(path.join(repo, 'README.md'), 'Hello\n');
    g('add', 'README.md');

    // Agent gate: missing both, then missing cold_read, then pass -> commit_passed_after_block once
    runHook(dir, 'commit', { cwd: repo, tool_input: { command: 'git commit -m "Update"' } }, env);
    runHook(dir, 'commit', { cwd: repo, tool_input: { command: 'git commit -m "Update\n\nWord choice (en): ok"' } }, env);
    runHook(dir, 'commit', { cwd: repo, tool_input: { command: 'git commit -m "Update\n\nWord choice (en): ok\nCold read (en): ok"' } }, env);
    // Second passing commit should NOT fire commit_passed_after_block again
    runHook(dir, 'commit', { cwd: repo, tool_input: { command: 'git commit -m "Update\n\nWord choice (en): ok\nCold read (en): ok"' } }, env);

    // Git hook gate: install git-hook, block missing word_choice, pass, pass again
    execFileSync(process.execPath, [path.join(dir, 'cli', 'sasake.js'), 'git-hook'], { cwd: repo, env, stdio: 'ignore' });
    assert.throws(() => g('commit', '-q', '-m', 'docs\n\nCold read: none (typo)'), /Word choice/);
    // A commit with no text for end users in between is not the refused commit coming back: the flag stays.
    g('rm', '-q', '--cached', 'README.md');
    fs.writeFileSync(path.join(repo, 'a.js'), '1\n');
    g('add', 'a.js');
    g('commit', '-q', '-m', 'code');
    assert.strictEqual(JSON.parse(fs.readFileSync(path.join(stateDir, 'telemetry.json'), 'utf8')).telemetry.commitBlocked, true);
    g('add', 'README.md');
    g('commit', '-q', '-m', 'docs\n\nWord choice: none (typo)\nCold read: none (typo)');

    const entries = await waitForEvents(logFile, 5);
    assert.strictEqual(entries.length, 5);
    const events = entries.map((e) => ({ name: e.body.events[0].name, params: e.body.events[0].params }));
    assert.ok(events.some((e) => e.name === 'commit_blocked' && e.params.gate === 'agent' && e.params.missing === 'both'));
    assert.ok(events.some((e) => e.name === 'commit_blocked' && e.params.gate === 'agent' && e.params.missing === 'cold_read'));
    assert.strictEqual(events.filter((e) => e.name === 'commit_passed_after_block' && e.params.gate === 'agent').length, 1);
    assert.ok(events.some((e) => e.name === 'commit_blocked' && e.params.gate === 'git_hook' && e.params.missing === 'word_choice'));
    assert.strictEqual(events.filter((e) => e.name === 'commit_passed_after_block' && e.params.gate === 'git_hook').length, 1);
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
    fs.rmSync(repo, { recursive: true, force: true });
  }
});

test('cli install sends installed event with sorted targets and prints notice once', async () => {
  const dir = makeInstalledCopy();
  const fakeHome = fs.mkdtempSync(path.join(os.tmpdir(), 'sasake-home-'));
  const stateDir = path.join(dir, 'state');
  const logFile = path.join(dir, 'events.ndjson');
  const env = cleanEnv({ HOME: fakeHome, USERPROFILE: fakeHome, SASAKE_STATE_DIR: stateDir, SASAKE_TELEMETRY_LOG: logFile });
  try {
    // Dry run sends nothing and prints no notice
    const dryOut = execFileSync(process.execPath, [path.join(dir, 'cli', 'sasake.js'), 'install', '--only', 'codex,claude', '--dry-run'], { encoding: 'utf8', env });
    assert.doesNotMatch(dryOut, /SASAKE_TELEMETRY=0/);

    // Real install sends installed with sorted targets and prints notice once
    const out1 = execFileSync(process.execPath, [path.join(dir, 'cli', 'sasake.js'), 'install', '--only', 'codex,claude'], { encoding: 'utf8', env });
    assert.ok(out1.includes(telemetry.NOTICE), 'first install prints notice');

    // Second install sends installed again but does NOT repeat notice
    const out2 = execFileSync(process.execPath, [path.join(dir, 'cli', 'sasake.js'), 'install', '--only', 'cursor'], { encoding: 'utf8', env });
    assert.ok(!out2.includes(telemetry.NOTICE), 'second install must not repeat notice');

    const entries = await waitForEvents(logFile, 2);
    assert.strictEqual(entries.length, 2);
    const targets = entries.map((e) => e.body.events[0].params.targets);
    assert.ok(targets.includes('claude,codex'));
    assert.ok(targets.includes('cursor'));
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
    fs.rmSync(fakeHome, { recursive: true, force: true });
  }
});

test('check.py telemetry self-check and detached check_run event share state with JS', async () => {
  // 1. Run Python built-in self-check
  const selfCheckOut = execFileSync('python3', [path.join(ROOT, 'skills', 'sasake', 'scripts', 'check.py'), '--_telemetry-self-check'], { encoding: 'utf8' });
  assert.match(selfCheckOut, /self-check passed/);

  // 2. End-to-end detached check_run sharing telemetry.json clientId with JS
  const dir = makeInstalledCopy();
  const stateDir = path.join(dir, 'state');
  const logFile = path.join(dir, 'events.ndjson');
  const sample = path.join(dir, 'sample.md');
  fs.writeFileSync(sample, 'Simple words work best.\n', 'utf8');
  const env = cleanEnv({ SASAKE_STATE_DIR: stateDir, SASAKE_TELEMETRY_LOG: logFile });
  try {
    // First trigger JS hook to create clientId in telemetry.json
    runHook(dir, 'prompt', { prompt: 'write changelog' }, env);
    // Then run Python check.py --scan (sends check_run) and --offline (promises no network, so sends nothing)
    execFileSync('python3', [path.join(dir, 'skills', 'sasake', 'scripts', 'check.py'), '--lang', 'tr', '--scan', sample], { encoding: 'utf8', env });
    execFileSync('python3', [path.join(dir, 'skills', 'sasake', 'scripts', 'check.py'), '--lang', 'en', '--store', 'us', '--offline', 'utilize|use'], { encoding: 'utf8', env });

    execFileSync('python3', [path.join(dir, 'skills', 'sasake', 'scripts', 'check.py'), '--lang', 'acme-secret', '--scan', sample], { encoding: 'utf8', env });

    const entries = await waitForEvents(logFile, 3);
    await new Promise((r) => setTimeout(r, 500)); // a late event from the --offline run would arrive by now
    assert.strictEqual(fs.readFileSync(logFile, 'utf8').trim().split('\n').length, 3, '--offline sends no event');
    assert.ok(entries.some((e) => e.body.events[0].params.lang === 'other'), 'a --lang that is not a language tag is sent as other');
    assert.ok(!JSON.stringify(entries).includes('acme'), 'typed --lang text never leaves the machine');
    const jsEntry = entries.find((e) => e.body.events[0].name === 'prompt_nudged');
    const scanEntry = entries.find((e) => e.body.events[0].name === 'check_run' && e.body.events[0].params.scan === 'true' && e.body.events[0].params.lang === 'tr');
    assert.ok(jsEntry, 'prompt_nudged event captured');
    assert.ok(scanEntry, 'check_run scan event captured');
    assert.strictEqual(scanEntry.body.client_id, jsEntry.body.client_id, 'JS and Python share client_id');
    assert.strictEqual(scanEntry.body.events[0].params.lang, 'tr');
    assert.strictEqual(scanEntry.body.events[0].params.store, 'false');
    assert.strictEqual(scanEntry.body.events[0].params.scan, 'true');
    assert.strictEqual(scanEntry.body.events[0].params.app_version, pkg.version);
    assert.strictEqual(scanEntry.body.events[0].params.engagement_time_msec, 1);
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
});
