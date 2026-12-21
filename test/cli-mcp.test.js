'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const { spawnSync } = require('node:child_process');
const path = require('node:path');

const root = path.resolve(__dirname, '..');
const env = { ...process.env, SASAKE_TELEMETRY: '0', UV_OFFLINE: '1' };
const input = JSON.stringify({
  jsonrpc: '2.0', id: 1, method: 'initialize', params: { protocolVersion: '2024-11-05' },
}) + '\n';

function initialize(environment) {
  return spawnSync(process.execPath, ['cli/sasake.js', 'mcp'], {
    cwd: root, env: environment, input, encoding: 'utf8', timeout: 20000,
  });
}

test('sasake mcp answers initialize over stdio', (t) => {
  if (spawnSync('uv', ['--version']).error?.code === 'ENOENT') return t.skip('uv is not on PATH');
  const result = initialize(env);
  assert.ifError(result.error);
  assert.equal(result.status, 0, result.stderr);
  const reply = JSON.parse(result.stdout);
  assert.equal(reply.id, 1);
  assert.equal(reply.jsonrpc, '2.0');
  assert.equal(reply.result.protocolVersion, '2024-11-05');
  assert.deepEqual(reply.result.serverInfo, { name: 'sasake', version: require('../package.json').version });
});

test('sasake mcp reports a missing uv on stderr', () => {
  const result = initialize({ ...env, PATH: '' });
  assert.equal(result.status, 1);
  assert.equal(result.stdout, '');
  assert.match(result.stderr, /requires uv/);
});
