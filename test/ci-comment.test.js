'use strict';
// The pull request comment of `sasake.js ci` (action input comment: 'true'). global fetch is
// mocked, so nothing goes to the network.
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { prComment, commentBody, MARKER } = require('../hooks/sasake.js');

const SHA = 'a1b2c3d4e5f60718293a4b5c6d7e8f9012345678';
const FAILING = {
  base: '0123456789abcdef0123456789abcdef01234567',
  head: SHA,
  failures: [{ sha: SHA, subject: 'Update readme', files: ['README.md'], lacks: ['"Word choice (<lang>):" block', '"Cold read (<lang>):" line'], failed: [] }],
};
const PASSING = { base: FAILING.base, head: SHA, failures: [] };

let dir;
function prEnv(extra = {}) {
  dir = dir || fs.mkdtempSync(path.join(os.tmpdir(), 'sasake-comment-'));
  const file = path.join(dir, 'event.json');
  fs.writeFileSync(file, JSON.stringify({ number: 7, pull_request: { number: 7 }, repository: { full_name: 'o/r' } }));
  return { SASAKE_COMMENT: 'true', GITHUB_TOKEN: 't0ken', GITHUB_EVENT_PATH: file, GITHUB_REPOSITORY: 'o/r', GITHUB_API_URL: 'https://api.test', ...extra };
}

// A fake GitHub: `comments` is what the pull request already has. Records each call.
function mockFetch(comments = []) {
  const calls = [];
  const real = globalThis.fetch;
  globalThis.fetch = async (url, opts = {}) => {
    calls.push({ url, method: opts.method || 'GET', body: opts.body ? JSON.parse(opts.body) : null, headers: opts.headers });
    const json = (data, status = 200) => ({ ok: status < 300, status, json: async () => data });
    if ((opts.method || 'GET') === 'GET') return json(comments);
    if (opts.method === 'POST') return json({ id: 99 }, 201);
    if (opts.method === 'PATCH') return json({ id: Number(url.split('/').pop()) });
    return json({}, 404);
  };
  return { calls, restore: () => { globalThis.fetch = real; } };
}

// Keep the ::notice and ::warning lines out of the test output.
function quiet(fn) {
  return async () => {
    const write = fs.writeSync;
    const lines = [];
    fs.writeSync = (fd, s, ...rest) => (fd === 1 ? (lines.push(String(s)), String(s).length) : write.call(fs, fd, s, ...rest));
    try { return await fn(lines); } finally { fs.writeSync = write; }
  };
}

test.after(() => dir && fs.rmSync(dir, { recursive: true, force: true }));

test('comment: creates one comment when none exists', quiet(async () => {
  const m = mockFetch([{ id: 1, body: 'LGTM' }]);
  try {
    assert.strictEqual(await prComment(FAILING, prEnv()), 'created');
    const post = m.calls.filter((c) => c.method === 'POST');
    assert.strictEqual(post.length, 1);
    assert.strictEqual(post[0].url, 'https://api.test/repos/o/r/issues/7/comments');
    assert.match(post[0].headers.Authorization, /^Bearer t0ken$/);
    const body = post[0].body.body;
    assert.ok(body.startsWith(MARKER));
    assert.match(body, /`a1b2c3d` Update readme/);
    assert.match(body, /`README\.md`/);
    assert.match(body, /Word choice \(<lang>\):/);
    assert.match(body, /Cold read \(en\): fresh subagent, 1 round, PASSED, 42\/50/);
    assert.match(body, /git commit --amend/);
    assert.match(body, /^1\. /m, 'the fix is a numbered list of steps');
  } finally { m.restore(); }
}));

test('comment: updates the comment with the marker instead of adding one', quiet(async () => {
  const m = mockFetch([{ id: 1, body: 'LGTM' }, { id: 42, body: `${MARKER}\n### sasake: old` }]);
  try {
    assert.strictEqual(await prComment(FAILING, prEnv()), 'updated');
    assert.strictEqual(m.calls.filter((c) => c.method === 'POST').length, 0, 'no new comment');
    const patch = m.calls.filter((c) => c.method === 'PATCH');
    assert.strictEqual(patch.length, 1);
    assert.strictEqual(patch[0].url, 'https://api.test/repos/o/r/issues/comments/42');
    assert.match(patch[0].body.body, /1 commit\(s\) need word notes/);
  } finally { m.restore(); }
}));

test('comment: the same text is not written again', quiet(async () => {
  const m = mockFetch([{ id: 42, body: commentBody(FAILING) }]);
  try {
    assert.strictEqual(await prComment(FAILING, prEnv()), 'unchanged');
    assert.deepStrictEqual(m.calls.map((c) => c.method), ['GET']);
  } finally { m.restore(); }
}));

test('comment: without a token it gives a notice and calls nothing', quiet(async (lines) => {
  const m = mockFetch();
  try {
    assert.strictEqual(await prComment(FAILING, prEnv({ GITHUB_TOKEN: '' })), 'no-token');
    assert.strictEqual(m.calls.length, 0);
    assert.ok(lines.some((l) => /::notice.*GITHUB_TOKEN.*pull-requests: write/.test(l)), lines.join(''));
  } finally { m.restore(); }
}));

test('comment: when every commit passes and no comment exists, nothing is posted', quiet(async () => {
  const m = mockFetch([{ id: 1, body: 'LGTM' }]);
  try {
    assert.strictEqual(await prComment(PASSING, prEnv()), 'none');
    assert.ok(m.calls.every((c) => c.method === 'GET'), 'only the lookup');
  } finally { m.restore(); }
}));

test('comment: when every commit passes, an old comment is updated to say so', quiet(async () => {
  const m = mockFetch([{ id: 42, body: commentBody(FAILING) }]);
  try {
    assert.strictEqual(await prComment(PASSING, prEnv()), 'updated');
    const patch = m.calls.filter((c) => c.method === 'PATCH');
    assert.strictEqual(patch.length, 1);
    assert.match(patch[0].body.body, /all commits pass/);
    assert.strictEqual(m.calls.filter((c) => c.method === 'POST').length, 0);
  } finally { m.restore(); }
}));

test('comment: off by default, and skipped outside a pull request', quiet(async () => {
  const m = mockFetch();
  try {
    assert.strictEqual(await prComment(FAILING, prEnv({ SASAKE_COMMENT: 'false' })), 'off');
    assert.strictEqual(await prComment(FAILING, { SASAKE_COMMENT: 'true', GITHUB_TOKEN: 't' }), 'not-pr');
    assert.strictEqual(m.calls.length, 0);
  } finally { m.restore(); }
}));

test('comment: an API error is a warning, never a crash', quiet(async (lines) => {
  const real = globalThis.fetch;
  globalThis.fetch = async () => ({ ok: false, status: 403, json: async () => ({}) });
  try {
    assert.strictEqual(await prComment(FAILING, prEnv()), 'error');
    assert.ok(lines.some((l) => /::warning.*403/.test(l)), lines.join(''));
  } finally { globalThis.fetch = real; }
}));

test('comment: a failed cold read is listed with its line', () => {
  const body = commentBody({ ...PASSING, failures: [{ sha: SHA, subject: 'Store text', files: ['fastlane/metadata/en-US/description.txt'], lacks: [], failed: [{ line: 'Cold read (en): codex, 3 rounds, FAILED, 30/50', why: 'it says FAILED' }] }] });
  assert.match(body, /cold read did not pass: Cold read \(en\): codex, 3 rounds, FAILED, 30\/50 \(it says FAILED\)/);
  assert.match(body, /another round with a new reader/);
  assert.doesNotMatch(body, /Word choice: none/, 'no "none" step when only the cold read failed');
});
