'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const { spawnSync } = require('node:child_process');
const path = require('node:path');

test('sasake lsp answers initialize with a single Content-Length frame', (t) => {
  if (spawnSync('uv', ['--version']).error?.code === 'ENOENT') return t.skip('uv is not on PATH');
  const body = JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'initialize', params: {} });
  const result = spawnSync(process.execPath, ['cli/sasake.js', 'lsp'], {
    cwd: path.resolve(__dirname, '..'), timeout: 20000,
    input: `Content-Length: ${Buffer.byteLength(body)}\r\n\r\n${body}`,
    env: { ...process.env, SASAKE_TELEMETRY: '0', UV_OFFLINE: '1' },
  });
  assert.ifError(result.error);
  assert.equal(result.status, 0, result.stderr.toString());
  const split = result.stdout.indexOf('\r\n\r\n');
  const payload = result.stdout.subarray(split + 4);
  assert.equal(result.stdout.subarray(0, split).toString(), `Content-Length: ${payload.length}`);
  assert.deepEqual(JSON.parse(payload), {
    jsonrpc: '2.0', id: 1, result: {
      capabilities: { textDocumentSync: 1 },
      serverInfo: { name: 'sasake', version: require('../package.json').version },
    },
  });
});
