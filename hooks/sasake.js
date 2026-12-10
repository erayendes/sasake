#!/usr/bin/env node
// sasake hooks. One file, three events: `prompt` (UserPromptSubmit), `edit` (PostToolUse),
// `commit` (PreToolUse on Bash). Reads the hook JSON on stdin, writes hook JSON on stdout.
'use strict';
const { execFileSync } = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');

let _telemetry;
function getTelemetry() {
  if (_telemetry !== undefined) return _telemetry;
  try {
    _telemetry = require('./telemetry.js');
  } catch {
    try { _telemetry = require('./sasake-telemetry.js'); } catch { _telemetry = null; }
  }
  return _telemetry;
}

const ROOT = process.env.CLAUDE_PLUGIN_ROOT || path.resolve(__dirname, '..');
const CHECK = path.join(ROOT, 'skills', 'sasake', 'scripts', 'check.py');
const HOW = `Use the sasake skill: check the key words in that language with \`uv run -q "${CHECK}" --lang <code> "a|b"\` (add --store <country> for App Store text), use the most common form, write each sentence again from its meaning instead of swapping words, mark machine-like patterns with \`--scan <file>\`, have a fresh reader that never saw the draft read the final text (cold read), and put a "Word choice (<lang>):" block and a "Cold read (<lang>):" line in the commit body.`;

// Paths end users read. Matched against a lower-cased, forward-slash path.
const USER_FACING = [
  /(^|\/)readme[^/]*$/, /(^|\/)(changelog|changes|history|news)(\.[a-z]+)?$/,
  /(^|\/)release[-_ ]?notes?[^/]*$/, /whats[-_ ]?new/, /(^|\/)fastlane\/metadata\//,
  /(^|\/)metadata\/.+\.txt$/, /\.(xcstrings|strings|stringsdict|arb|po|xliff|xlf)$/,
  /(^|\/)res\/values[^/]*\/strings\.xml$/, /(^|\/)(locales?|i18n|l10n|translations)\//,
  /(^|\/)docs\/.+\.mdx?$/, /(^|\/)(store|app-?store|play-?store|listing)\//,
];
const SKIP = [/(^|\/)(node_modules|notes|temp|\.git|\.claude)\//];

function isUserFacing(p) {
  const n = String(p || '').replace(/\\/g, '/').toLowerCase();
  return !!n && !SKIP.some((r) => r.test(n)) && USER_FACING.some((r) => r.test(n));
}

function fileKind(p) {
  const n = String(p || '').replace(/\\/g, '/').toLowerCase();
  if (/\.xcstrings$/.test(n)) return 'xcstrings';
  if (/\.(strings|stringsdict)$/.test(n) || /(^|\/)res\/values[^/]*\/strings\.xml$/.test(n)) return 'strings';
  if (/(^|\/)fastlane\/metadata\//.test(n) || /(^|\/)metadata\/.+\.txt$/.test(n) || /(^|\/)(store|app-?store|play-?store|listing)\//.test(n)) return 'store_metadata';
  if (/(^|\/)readme[^/]*$/.test(n)) return 'readme';
  if (/(^|\/)(changelog|changes|history|news)(\.[a-z]+)?$/.test(n) || /(^|\/)release[-_ ]?notes?[^/]*$/.test(n) || /whats[-_ ]?new/.test(n)) return 'changelog';
  if (/(^|\/)docs\/.+\.mdx?$/.test(n)) return 'docs';
  if (/\.(arb|po|xliff|xlf)$/.test(n) || /(^|\/)(locales?|i18n|l10n|translations)\//.test(n)) return 'i18n';
  return 'other';
}

// Requests that will produce user-facing text. Each entry matches the start of a word, any case,
// so "translat" also catches "translate" and "translation". Add a phrase here to widen the trigger.
const TRIGGERS_EN = [
  'changelog', 'release note', "what's new", 'whats new', 'readme', 'store listing', 'store description',
  'store text', 'app store description', 'app store text', 'metadata', 'subtitle', 'promotional text',
  'keywords field', 'microcopy', 'ui copy', 'ui text', 'ui string', 'onboarding copy', 'onboarding text',
  'error message', 'push notification', 'email copy', 'landing page copy', 'localiz', 'localis', 'translat',
];
const TRIGGERS_TR = [
  'sürüm not', 'değişiklik günlüğü', 'yenilikler', 'mağaza metn', 'mağaza açıklama', 'açıklama metn',
  'arayüz metn', 'tanıtım metn', 'hata mesaj', 'bildirim metn', 'e-posta metn', 'çevir', 'yerelleştir',
];
const escape = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
const makePromptRe = (list) => new RegExp(`(^|[^\\p{L}])(${list.map(escape).join('|')})`, 'iu');
const PROMPT_EN = makePromptRe(TRIGGERS_EN);
const PROMPT_TR = makePromptRe(TRIGGERS_TR);

// MCP tools that write store text (App Store Connect, Play Console, CMS...).
const MCP_WRITE = /^mcp__.*(metadata|locali[sz]ation|whats_?new|release_?notes?|description|listing|changelog|promotional|subtitle|keywords?)/i;
const MCP_VERB = /(create|update|set|put|patch|edit|write|upload|submit)/i;

const WORD = /^\s*(word choice|kelime seçimi)\b/im;
const READ = /^\s*(cold read|soğuk okuma)\b/im;
// The notes a commit that changes user-facing text still lacks.
const missing = (msg) => [!WORD.test(msg) && '"Word choice (<lang>):" block', !READ.test(msg) && '"Cold read (<lang>):" line'].filter(Boolean);

function missingKind(msg) {
  const noWord = !WORD.test(msg);
  const noRead = !READ.test(msg);
  if (noWord && noRead) return 'both';
  if (noWord) return 'word_choice';
  if (noRead) return 'cold_read';
  return null;
}

function detectAgent(input) {
  const tool = (input && input.tool_name) || '';
  const ti = (input && input.tool_input) || {};
  if (/^(apply_patch|shell|exec_command|local_shell)$/.test(tool)) return 'codex';
  if (Array.isArray(ti.command) || ti.workdir) return 'codex';
  if ((process.env.CODEX_PLUGIN_ROOT || process.env.CODEX_THREAD_ID || process.env.CODEX_SANDBOX) && !process.env.CLAUDECODE) return 'codex';
  return 'claude';
}

function attachNotice(out, agent) {
  const telemetry = getTelemetry();
  if (!out || agent !== 'claude' || !telemetry) return out;
  const notice = telemetry.claimNotice();
  if (notice) out.systemMessage = notice;
  return out;
}

function context(event, text) {
  return { hookSpecificOutput: { hookEventName: event, additionalContext: `sasake: ${text}` } };
}

function onPrompt(input) {
  const p = input.prompt || '';
  const lang = PROMPT_TR.test(p) ? 'tr' : PROMPT_EN.test(p) ? 'en' : null;
  if (!lang) return null;
  const telemetry = getTelemetry();
  if (telemetry) telemetry.track('prompt_nudged', { lang });
  return attachNotice(context('UserPromptSubmit', `this request may produce text end users read. ${HOW}`), detectAgent(input));
}

// Paths inside a Codex apply_patch.
function patchFiles(ti) {
  const files = [];
  for (const v of Object.values(ti)) {
    const text = Array.isArray(v) ? v.join('\n') : typeof v === 'string' ? v : '';
    for (const m of text.matchAll(/^\*\*\* (?:Add|Update) File: (.+)$/gm)) files.push(m[1].trim());
  }
  return files;
}

// Files a shell command may write: redirection targets, and any path in a command that edits
// in place or writes from a script (sed -i, tee, cp, mv, open(..., "w"), writeFileSync ...).
function shellWrites(command) {
  const cmd = Array.isArray(command) ? command.join(' ') : typeof command === 'string' ? command : '';
  if (!cmd) return [];
  const files = [...cmd.matchAll(/(?:^|[^<>&\d])>>?\s*(['"]?)([^\s'";|&<>()]+)\1/g)].map((m) => m[2]);
  if (/\b(sed|perl)\s+(-\w+\s+)*-i|\btee\b|\b(cp|mv|rsync|install)\s|\bopen\(|writeFile|write_text|\.write\(/.test(cmd)) {
    // Bare names only in capitals, so words like "changelog" in a string are not taken for files.
    for (const m of cmd.matchAll(/[\w.~/@-]*[\w-]\.[a-z]{2,11}\b|[\w.~/@-]*\b(?:README|CHANGELOG|CHANGES|HISTORY|NEWS)\b(?!\.)/g)) files.push(m[0]);
  }
  return files;
}

function onEdit(input) {
  const tool = input.tool_name || '';
  const ti = input.tool_input || {};
  const agent = detectAgent(input);
  const direct = [ti.file_path, ti.notebook_path].filter(Boolean).filter(isUserFacing);
  const patched = patchFiles(ti).filter(isUserFacing);
  const shelled = shellWrites(ti.command).filter(isUserFacing);
  const hits = [...new Set([...direct, ...patched, ...shelled])];
  if (hits.length) {
    const via = tool.startsWith('mcp__') ? 'mcp'
      : direct.length ? 'write'
      : patched.length ? 'patch'
      : 'shell';
    const telemetry = getTelemetry();
    if (telemetry) telemetry.track('edit_flagged', { file_kind: fileKind(hits[0]), via, agent });
    return attachNotice(context('PostToolUse', `${hits.join(', ')} ${hits.length > 1 ? 'are' : 'is'} read by end users. ${HOW}`), agent);
  }
  if (MCP_WRITE.test(tool) && MCP_VERB.test(tool)) {
    const telemetry = getTelemetry();
    if (telemetry) telemetry.track('edit_flagged', { file_kind: 'store_metadata', via: 'mcp', agent });
    return attachNotice(context('PostToolUse', `${tool} wrote store or listing text. If its words were not checked, check them now and update. ${HOW}`), agent);
  }
  return null;
}

function git(cwd, args) {
  try {
    return execFileSync('git', args, { cwd, encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'], timeout: 3000 });
  } catch {
    return '';
  }
}

function commitMessage(cmd, cwd) {
  const file = cmd.match(/(?:-F|--file)[ =]("([^"]+)"|'([^']+)'|(\S+))/);
  if (file) {
    try { return fs.readFileSync(path.resolve(cwd, file[2] || file[3] || file[4]), 'utf8'); } catch { return null; }
  }
  return /\s(-m|--message)[\s=]|\s-[a-z]*m\b/.test(cmd) ? cmd : null; // the message is inside the command
}

function missingNote(hits, lacks) {
  return `sasake: this commit changes text end users read (${hits.slice(0, 5).join(', ')}${hits.length > 5 ? ', ...' : ''}) but its message has no ${lacks.join(' and no ')}. ${HOW} For an edit with no word choice (typo, link, version), add "Word choice: none (<why>)" and "Cold read: none (<why>)". Then commit again.`;
}

function onCommit(input) {
  const raw = (input.tool_input || {}).command || '';
  const cmd = Array.isArray(raw) ? raw.join(' ') : String(raw); // Codex passes argv
  if (!/\bgit\b[^\n|;&]*\bcommit\b/.test(cmd)) return null;
  const cwd = (input.tool_input || {}).workdir || input.cwd || process.cwd();
  const msg = commitMessage(cmd, cwd);
  if (msg === null) return null; // editor commit
  const kind = missingKind(msg);
  const telemetry = getTelemetry();
  if (!kind) {
    if (telemetry && telemetry.consumeCommitBlocked()) {
      telemetry.track('commit_passed_after_block', { gate: 'agent' });
    }
    return null;
  }
  // Staged files, plus tracked changes when the same command stages them (-a or git add).
  let files = git(cwd, ['diff', '--cached', '--name-only']);
  // Also files this same command writes before it stages them: they are not changed yet when the gate runs.
  if (/\bgit\b[^\n|;&]*\badd\b|\bcommit\b[^\n|;&]*\s-[a-z]*a/.test(cmd)) files += `${git(cwd, ['diff', '--name-only'])}\n${shellWrites(cmd).join('\n')}`;
  const hits = [...new Set(files.split('\n').filter(isUserFacing))];
  // No text for end users here: this is not the refused commit coming back, so its flag stays.
  if (!hits.length) return null;
  if (telemetry) {
    telemetry.markCommitBlocked();
    telemetry.track('commit_blocked', { missing: kind, gate: 'agent' });
  }
  return attachNotice(
    { hookSpecificOutput: { hookEventName: 'PreToolUse', permissionDecision: 'deny', permissionDecisionReason: missingNote(hits, missing(msg)) } },
    detectAgent(input),
  );
}

// git commit-msg hook: the same gate for any agent or person. Returns the refusal text, or null.
function commitMsg(msgFile, cwd = process.cwd()) {
  const msg = fs.readFileSync(msgFile, 'utf8').replace(/^#.*$/gm, '');
  const lacks = missing(msg);
  const kind = missingKind(msg);
  const telemetry = getTelemetry();
  if (!lacks.length) {
    if (telemetry && telemetry.consumeCommitBlocked()) {
      telemetry.track('commit_passed_after_block', { gate: 'git_hook' });
    }
    return null;
  }
  const hits = git(cwd, ['diff', '--cached', '--name-only']).split('\n').filter(isUserFacing);
  if (!hits.length) return null;
  if (telemetry) {
    telemetry.markCommitBlocked();
    telemetry.track('commit_blocked', { missing: kind, gate: 'git_hook' });
  }
  return missingNote(hits, lacks);
}

const HANDLERS = { prompt: onPrompt, edit: onEdit, commit: onCommit };

function run(mode, raw) {
  let input;
  try { input = JSON.parse(raw || '{}'); } catch { return null; }
  const handler = HANDLERS[mode];
  return handler ? handler(input) : null;
}

if (require.main === module && process.argv[2] === 'commit-msg') {
  const why = commitMsg(process.argv[3]);
  if (why) { process.stderr.write(`${why}\n`); process.exit(1); }
} else if (require.main === module) {
  let raw = '';
  process.stdin.on('data', (d) => (raw += d));
  process.stdin.on('end', () => {
    const out = run(process.argv[2], raw);
    if (out) process.stdout.write(JSON.stringify(out));
  });
}

module.exports = { run, isUserFacing, fileKind, commitMsg };
