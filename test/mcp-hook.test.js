'use strict';
// PreToolUse `mcp-write`: an MCP tool that writes store text asks the user first and shows the
// evidence; read-only MCP tools and non-MCP tools pass silently.
const test = require('node:test');
const assert = require('node:assert');
const { spawnSync } = require('node:child_process');
const path = require('node:path');
const { run, storeLimits } = require('../hooks/sasake.js');

const HOOK = path.join(__dirname, '..', 'hooks', 'sasake.js');
const j = (o) => JSON.stringify(o);

// The answer must not depend on the agent the tests run in.
for (const k of ['CODEX_PLUGIN_ROOT', 'CODEX_THREAD_ID', 'CODEX_SANDBOX']) delete process.env[k];
process.env.SASAKE_TELEMETRY = '0';

test('mcp-write: a store write MCP tool gets ask with the evidence it needs', () => {
  const res = run('mcp-write', j({
    tool_name: 'mcp__asc__update_app_store_version_localization',
    tool_input: { localizationId: 'abc-123', locale: 'en-US', whatsNew: 'Utilize the new export to leverage your notes.', promotionalText: 'x'.repeat(180) },
  }));
  const out = res.hookSpecificOutput;
  assert.strictEqual(out.hookEventName, 'PreToolUse');
  assert.strictEqual(out.permissionDecision, 'ask');
  const why = out.permissionDecisionReason;
  assert.match(why, /mcp__asc__update_app_store_version_localization/);
  assert.match(why, /Word choice \(<lang>\):/);
  assert.match(why, /--kind store/);
  assert.match(why, /Subtitle 30 characters/, 'limits come from references/store.md');
  assert.match(why, /Keywords 100 bytes/);
  assert.match(why, /Short description 80 characters/);
  assert.match(why, /whatsNew \(App Store What's New\): 46\/4000 characters/);
  assert.match(why, /promotionalText \(App Store Promotional text\): 180\/170 characters, OVER THE LIMIT/);
  assert.doesNotMatch(why, /localizationId|en-US/, 'ids and locale codes are not text');
});

test('mcp-write: Google Play tools use the Play limits', () => {
  const why = run('mcp-write', j({ tool_name: 'mcp__play__update_listing', tool_input: { releaseNotes: 'Faster sync.' } }))
    .hookSpecificOutput.permissionDecisionReason;
  assert.match(why, /releaseNotes \(Google Play Release notes\): 12\/500 characters/);
});

test('mcp-write: the limits are read from references/store.md', () => {
  const rows = storeLimits();
  assert.ok(rows.some((r) => r.store === 'App Store' && r.field === 'Subtitle' && r.limit === 30));
  assert.ok(rows.some((r) => r.store === 'Google Play' && r.field === 'Release notes' && r.limit === 500));
  assert.ok(rows.some((r) => r.unit === 'bytes' && r.limit === 100));
});

test('mcp-write: a read-only MCP tool passes', () => {
  for (const tool_name of ['mcp__asc__list_app_store_version_localizations', 'mcp__asc__get_app_info_localization', 'mcp__mowteng__gsc_search_analytics']) {
    assert.strictEqual(run('mcp-write', j({ tool_name, tool_input: { description: 'anything' } })), null, tool_name);
  }
});

test('mcp-write: a non-MCP tool passes', () => {
  assert.strictEqual(run('mcp-write', j({ tool_name: 'Write', tool_input: { file_path: 'fastlane/metadata/en-US/description.txt', content: 'x' } })), null);
  assert.strictEqual(run('mcp-write', j({ tool_name: 'Bash', tool_input: { command: 'update_metadata' } })), null);
});

test('mcp-write: the PostToolUse reminder still runs after the write', () => {
  assert.ok(run('edit', j({ tool_name: 'mcp__asc__update_app_store_version_localization', tool_input: {} })));
});

test('mcp-write: through stdin, a write prints the ask JSON and a read prints nothing', () => {
  const env = { ...process.env, SASAKE_TELEMETRY: '0' };
  const write = spawnSync(process.execPath, [HOOK, 'mcp-write'], { input: j({ tool_name: 'mcp__asc__update_app_info_localization', tool_input: { subtitle: 'Notes' } }), encoding: 'utf8', env });
  assert.strictEqual(write.status, 0, write.stderr);
  assert.strictEqual(JSON.parse(write.stdout).hookSpecificOutput.permissionDecision, 'ask');
  const read = spawnSync(process.execPath, [HOOK, 'mcp-write'], { input: j({ tool_name: 'mcp__asc__list_apps', tool_input: {} }), encoding: 'utf8', env });
  assert.strictEqual(read.status, 0);
  assert.strictEqual(read.stdout, '');
});

test('hooks.json runs mcp-write before every MCP tool', () => {
  const hooks = require('../hooks/hooks.json').hooks;
  const entry = hooks.PreToolUse.find((h) => h.matcher === 'mcp__.*');
  assert.ok(entry, 'PreToolUse entry for mcp__.*');
  assert.match(entry.hooks[0].command, /sasake\.js" mcp-write$/);
  assert.ok(hooks.PostToolUse.some((h) => /mcp__/.test(h.matcher)), 'PostToolUse reminder kept');
});
