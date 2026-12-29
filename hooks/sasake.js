#!/usr/bin/env node
// sasake hooks. One file, three agent events: `prompt` (UserPromptSubmit), `edit` (PostToolUse),
// `commit` (PreToolUse on Bash), `mcp-write` (PreToolUse on mcp__*). Reads the hook JSON on stdin,
// writes hook JSON on stdout. Also: `commit-msg FILE` (git hook), `ci [BASE] [HEAD]` (server gate,
// with an optional pull request comment), `scan FILE...` (pre-commit).
'use strict';
const { execFileSync, spawnSync } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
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
// The command a person or agent can run. A hook copied into .git/hooks has no check.py beside it.
const CHECK_CMD = fs.existsSync(CHECK) ? `uv run -q "${CHECK}"` : 'npx sasake check';
const HOW = `Use the sasake skill: check the key words in that language with \`${CHECK_CMD} --lang <code> "a|b"\` (add --store <country> for App Store text), use the most common form, write each sentence again from its meaning instead of swapping words, mark machine-like patterns with \`--scan <file>\`, after a rewrite compare the old and new text with \`--compare OLD NEW\` (fix every error), have a fresh reader that never saw the draft read the final text (cold read), and put a "Word choice (<lang>):" block and a "Cold read (<lang>): <reader>, <N> round(s), PASSED|FAILED, <score>/50" line in the commit body.`;

// Paths end users read. Matched against a lower-cased, forward-slash path.
const SPECIFIC_USER_FACING = [
  /(^|\/)readme[^/]*$/, /(^|\/)(changelog|changes|history|news)(\.[a-z]+)?$/,
  /(^|\/)release[-_ ]?notes?[^/]*$/, /whats[-_ ]?new/, /(^|\/)fastlane\/metadata\//,
  /(^|\/)metadata\/.+\.txt$/, /\.(xcstrings|strings|stringsdict|arb|po|xliff|xlf)$/,
  /(^|\/)res\/values[^/]*\/strings\.xml$/, /(^|\/)docs\/.+\.mdx?$/,
];
const FOLDER_ONLY_USER_FACING = [
  /(^|\/)(locales?|i18n|l10n|translations)\//,
  /(^|\/)(store|app-?store|play-?store|listing)\//,
];
const USER_FACING = [...SPECIFIC_USER_FACING, ...FOLDER_ONLY_USER_FACING];
const SKIP_ALWAYS = [/(^|\/)(node_modules|\.git|\.claude)\//];
const SKIP_IN_PROJECT = [/(^|\/)(node_modules|notes|temp|\.git|\.claude)\//];
const UNROOTED_CODE_TAIL = /(?:^|\/)(?:src|lib|app|test|tests|spec|cmd|pkg|internal|server|client|packages|scripts|tools|build|dist|out)\/|^(?:package\.json|tsconfig[^/]*\.json|pyproject\.toml|cargo\.toml|go\.mod|makefile|dockerfile|index\.[cm]?[jt]sx?|main\.[cm]?[jt]sx?|app\.[cm]?[jt]sx?)$|\.(?:py|go|rs|java|kt|swift|rb|php|c|cpp|h|hpp|cs|sh|bash|zsh|lock)$/i;

// Project config: .sasake.json at the repository root, found by walking up from a directory.
// {"lang": "tr", "store": "tr", "rules": ..., "skip": ["glob", ...]}. A broken file counts as none.
const CONFIG = '.sasake.json';
const configCache = new Map();

function findConfig(dir) {
  const start = path.resolve(dir || process.cwd());
  if (configCache.has(start)) return configCache.get(start);
  let found = null;
  for (let d = start; ; d = path.dirname(d)) {
    const file = path.join(d, CONFIG);
    if (fs.existsSync(file)) {
      try {
        const data = JSON.parse(fs.readFileSync(file, 'utf8'));
        if (data && typeof data === 'object' && !Array.isArray(data)) found = { root: d, data };
      } catch { /* broken file: ignored here, check.py reports it */ }
      break;
    }
    if (fs.existsSync(path.join(d, '.git')) || path.dirname(d) === d) break; // repository root or disk root
  }
  configCache.set(start, found);
  return found;
}

// Glob relative to the repo root: '**' crosses '/', '*' and '?' do not, '**/' may match no folder.
function globRe(glob) {
  let g = String(glob).replace(/\\/g, '/').replace(/^\.\//, '').replace(/^\//, '');
  if (g.endsWith('/')) g += '**';
  let re = '';
  for (let i = 0; i < g.length; i++) {
    const c = g[i];
    if (c === '*' && g[i + 1] === '*') {
      if (g[i + 2] === '/') { re += '(?:.*/)?'; i += 2; } else { re += '.*'; i += 1; }
    } else if (c === '*') re += '[^/]*';
    else if (c === '?') re += '[^/]';
    else re += c.replace(/[.+^${}()|[\]\\]/g, '\\$&');
  }
  return new RegExp(`^${re}$`);
}

function findProjectRoot(dir) {
  const start = path.resolve(dir || process.cwd());
  for (let d = start; ; d = path.dirname(d)) {
    if (fs.existsSync(path.join(d, CONFIG)) || fs.existsSync(path.join(d, '.git'))) return d;
    if (path.dirname(d) === d) return null;
  }
}

const isAnyAbs = (s) => /^([a-zA-Z]:[\\/]|\\\\|\/|~\/)/.test(s);
const isForeignAbs = (s) => (process.platform !== 'win32' && /^([a-zA-Z]:[\\/]|\\\\)/.test(s)) || /^~\//.test(s);

function matchesUnrootedUserFacing(n) {
  if (SPECIFIC_USER_FACING.some((r) => r.test(n))) return true;
  const m = n.match(/.*\/(?:locales?|i18n|l10n|translations|store|app-?store|play-?store|listing)\/(.+)$/);
  return Boolean(m && !UNROOTED_CODE_TAIL.test(m[1]));
}

// 'yes', 'no', or 'skipped' (user-facing by path, but left out by "skip" in .sasake.json).
// `base` is the folder a relative path starts from (default: the current directory).
function userFacingState(p, base) {
  const raw = String(p || '');
  if (!raw) return 'no';
  const normRaw = raw.replace(/\\/g, '/').replace(/^\.\//, '');
  if (!isAnyAbs(raw)) {
    const n = normRaw.toLowerCase();
    if (!n || SKIP_IN_PROJECT.some((r) => r.test(n)) || !USER_FACING.some((r) => r.test(n))) return 'no';
    const abs = path.resolve(base || process.cwd(), raw);
    const cfg = findConfig(path.dirname(abs));
    const skip = cfg && Array.isArray(cfg.data.skip) ? cfg.data.skip.filter((s) => typeof s === 'string') : [];
    if (!skip.length) return 'yes';
    const rel = path.relative(cfg.root, abs).replace(/\\/g, '/');
    return skip.some((s) => globRe(s).test(rel)) ? 'skipped' : 'yes';
  }
  if (!isForeignAbs(raw)) {
    const abs = path.resolve(raw);
    const root = findProjectRoot(path.dirname(abs)) || (base ? path.resolve(base) : null);
    if (root) {
      const rel = path.relative(root, abs).replace(/\\/g, '/');
      if (rel && !rel.startsWith('..') && !path.isAbsolute(rel)) {
        const n = rel.toLowerCase();
        if (SKIP_IN_PROJECT.some((r) => r.test(n)) || !USER_FACING.some((r) => r.test(n))) return 'no';
        const cfg = findConfig(path.dirname(abs));
        const skip = cfg && Array.isArray(cfg.data.skip) ? cfg.data.skip.filter((s) => typeof s === 'string') : [];
        if (!skip.length) return 'yes';
        const cfgRel = path.relative(cfg.root, abs).replace(/\\/g, '/');
        return skip.some((s) => globRe(s).test(cfgRel)) ? 'skipped' : 'yes';
      }
    }
  }
  const n = normRaw.toLowerCase();
  if (SKIP_ALWAYS.some((r) => r.test(n)) || !matchesUnrootedUserFacing(n)) return 'no';
  return 'yes';
}

function isUserFacing(p, base) {
  return userFacingState(p, base) === 'yes';
}

// Splits paths into user-facing hits and the ones .sasake.json "skip" leaves out.
function classify(files, base) {
  const hits = [];
  const skipped = [];
  for (const f of new Set(files.filter(Boolean))) {
    const s = userFacingState(f, base);
    if (s === 'yes') hits.push(f);
    else if (s === 'skipped') skipped.push(f);
  }
  return { hits, skipped };
}

const skipNote = (skipped) => `sasake: ${CONFIG} "skip" leaves out ${skipped.length} user-facing file(s), so the gate does not check them: ${skipped.slice(0, 5).join(', ')}${skipped.length > 5 ? ', ...' : ''}`;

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
const MCP_WRITE = /^mcp__.*(metadata|locali[sz]ation|whats_?new|release_?notes?|description|listing|changelog|promotional|subtitle|keywords?|app_?name)/i;
const MCP_VERB = /(?:^|[^a-z0-9])(create|update|modify|set|put|patch|edit|write|upload|submit)(?:$|[^a-z0-9])/i;
function isMcpWrite(tool) {
  if (!String(tool || '').startsWith('mcp__')) return false;
  const snake = String(tool).replace(/([a-z0-9])([A-Z])/g, '$1_$2');
  return MCP_WRITE.test(snake) && MCP_VERB.test(snake);
}

const PASS_SCORE = 35;
const upper = (s) => String(s || '').normalize('NFC').replace(/İ/g, 'I').replace(/ı/g, 'i').toUpperCase();
const WORD_LINE_RE = /^\s*(?:WORD CHOICE|KELIME SEÇIMI|KELIME SECIMI)(?:\s*\([^):\n]*\))?\s*:/;
const WORDPLAY_NOTE_RE = /^(?:WORDPLAY(?:\s*\([^):\n]*\))?\s*:|SOURCE APPROVED\s*\([^):\n]*\)\s*:\s*OWNER)$/;
const READ_HEADER_RE = /^[ \t]*(?:COLD READ|SOĞUK OKUMA|SOGUK OKUMA)(?:\s*\([^):\n]*\))?\s*:/;
const READ_LINE_RE = new RegExp(`${READ_HEADER_RE.source}\\s*\\S`);
// Read on upper(): "pending", "TBD", "not run yet", "-", "yapılmadı".
const EMPTY_FIELD = /^(?:[-–—.…?\s]*|(?:PENDING|TODO|TBD|SKIPPED|MISSING|NOT (?:YET )?(?:RUN|DONE)(?: YET)?|N\/A|BEKLEMEDE|YAPILMADI|YAPILACAK)[.!]*)$/;
const PROMISE = /^(?:(?:TODO|TBD)\b|(?:PENDING|BEKLEMEDE|YAPILACAK)(?:\s*[:;,(–—-]|\s+(?:REVIEW|CHECK|APPROVAL|READ|RUN|RESULT|WORK)))/; // not "pending stays, users know it"
const TRAILER = /^\s*(?:(?:[A-Za-z]+-)+[Bb]y|Change-Id|Refs|Fixes|Closes|Resolves|(?:Bug|Issue)(?=:\s*#?\d+\s*$)):\s/; // read before the "- " of a list is cut
// "review pending", "the review is still pending": a few words with nothing else, so a note after real evidence passes.
const REVIEW = '(?:REVIEW|CHECK|APPROVAL|READ|RESULT|INCELEME|KONTROL|ONAY|OKUMA)';
const WAITING = new RegExp(`^(?:(?:[^\\s,;:]+\\s+){0,3}${REVIEW}\\s+(?:IS\\s+)?(?:STILL\\s+)?(?:PENDING|TODO|TBD|BEKLIYOR|BEKLEMEDE|YAPILACAK)|(?:AWAITING|WAITING FOR|NEEDS)\\s+(?:[^\\s,;:]+\\s+){0,3}${REVIEW})[.!]*$`);
const isEmpty = (field) => [EMPTY_FIELD, PROMISE, WAITING].some((re) => re.test(upper(field)));
// A word can itself look like a promise: "pending → waiting" or "pending: kept, the bank term".
function isEvidence(text) {
  if (/[^\s-]\s*(?:→|->)\s*\S/.test(text)) return true;
  if (TRAILER.test(text)) return false;
  const field = text.replace(/^\s*[-*]\s+/, '');
  return /^[^:\s]+\s*:\s*(?:KEPT|RETAINED|KORUNDU|BIRAKILDI)(?=$|[\s,.;(])/.test(upper(field)) || !isEmpty(field);
}
// A Word choice header counts only with content: text after its colon, or a line of evidence under it.
function hasWordNote(msg) {
  const lines = String(msg || '').split(/\r?\n/);
  const heads = lines.map((l, i) => (WORD_LINE_RE.test(upper(l)) ? i : -1)).filter((i) => i >= 0);
  const filled = (i) => {
    const inline = lines[i].slice(lines[i].indexOf(':') + 1).trim();
    if (inline) return isEvidence(inline);
    const at = lines.findIndex((l, j) => j > i && l.trim());
    const next = lines[at] || '';
    // After an empty line only a list item or an arrow belongs to the block; a plain paragraph is the message body.
    if (at > i + 1 && !/^\s*[-*]\s|→|->/.test(next)) return false;
    const header = upper(next.trim());
    return isEvidence(next.trim()) && !WORD_LINE_RE.test(header) && !READ_HEADER_RE.test(header) && !WORDPLAY_NOTE_RE.test(header);
  };
  return heads.length > 0 && heads.every(filled);
}
const hasReadNote = (msg) => String(msg || '').split(/\r?\n/).some((l) => READ_LINE_RE.test(upper(l)));
// The notes a commit that changes user-facing text still lacks.
const missing = (msg) => [!hasWordNote(msg) && '"Word choice (<lang>):" block', !hasReadNote(msg) && '"Cold read (<lang>):" line'].filter(Boolean);

// Cold read result lines. New form: "Cold read (<lang>): <reader>, <N> round(s), PASSED|FAILED, <score>/50",
// or "Cold read (<lang>): none (<why>)". Turkish: "Soğuk okuma (tr): ..., GEÇTİ|KALDI, 41/50", "yok (<why>)".
// A line without PASSED/FAILED is the old free form: it still passes unless its score is too low, so 0.4.0 commits stay valid.
// A line that only promises a cold read: "pending", "TODO", "not run yet", "-", "yapılmadı".
const PLACEHOLDER = /^(?:[-–—.…?\s]*|(?:pending|todo|tbd|later|skipped|missing|not (?:yet )?(?:run|done)|n\/a|beklemede|yap[ıi]lmad[ıi]|yap[ıi]lacak|sonra)(?=$|[\s,.;:(]).*)$/i;
const isFailedField = (f) => /^(?:FAILED|KALDI|NOT PASSED|GEÇMEDI|GECMEDI)\b/.test(f);
const isPassedField = (f) => /^(?:PASSED|GEÇTI|GECTI)\b/.test(f);

// Each Cold read line as { line, lang, state: 'passed'|'failed'|'none'|'legacy', score, why }.
function coldReads(msg) {
  const reads = [];
  for (const rawLine of String(msg || '').split(/\r?\n/)) {
    const line = rawLine.trim();
    if (!READ_LINE_RE.test(upper(line))) continue;
    const colon = line.indexOf(':');
    const lang = (line.slice(0, colon).match(/\(([^)]*)\)/) || [])[1] || null;
    const rest = line.slice(colon + 1).replace(/\s+/g, ' ').trim();
    // Quotes and end marks are trimmed: with -m "...", the last field may carry the closing quote.
    const fields = rest.replace(/\s*,\s*$/, '').split(',').map((f) => upper(f.replace(/^[\s"'`.;]+|[\s"'`.;]+$/g, '')));
    const score = (rest.match(/(?<![\w./])(\d{1,3})\s*\/\s*50\b/) || [])[1];
    const read = { line, lang, state: 'legacy', score: score === undefined ? null : Number(score), why: null };
    if (/^(none|yok)\b/i.test(rest)) read.state = 'none';
    else if (PLACEHOLDER.test(rest) || fields.some(isEmpty)) { read.state = 'failed'; read.why = 'it is a placeholder, not a result'; }
    else if (read.score !== null && (read.score < 1 || read.score > 50)) { read.state = 'failed'; read.why = `${read.score}/50 is not a score out of 50`; }
    else if (fields.some(isFailedField)) { read.state = 'failed'; read.why = 'it says FAILED'; }
    else if (fields.some(isPassedField)) {
      read.state = 'passed';
      if (read.score === null) { read.state = 'failed'; read.why = 'it says PASSED but has no score'; }
      else if (read.score < PASS_SCORE) { read.state = 'failed'; read.why = `it says PASSED, but ${read.score}/50 is under ${PASS_SCORE}/50`; }
    } else if (read.score !== null && read.score < PASS_SCORE) { read.state = 'failed'; read.why = `${read.score}/50 is under ${PASS_SCORE}/50`; }
    reads.push(read);
  }
  return reads;
}

// The Cold read lines that hold the commit: FAILED, unfinished, or a score under 35/50.
const failedReads = (msg) => coldReads(msg).filter((r) => r.state === 'failed');

// Why a commit is held, for telemetry: a FAILED cold read counts as a cold_read problem.
function missingKind(msg) {
  const noWord = !hasWordNote(msg);
  const noRead = !hasReadNote(msg) || failedReads(msg).length > 0;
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

function context(event, text) {
  return { hookSpecificOutput: { hookEventName: event, additionalContext: `sasake: ${text}` } };
}

function onPrompt(input) {
  const p = input.prompt || '';
  const lang = PROMPT_TR.test(p) ? 'tr' : PROMPT_EN.test(p) ? 'en' : null;
  if (!lang) return null;
  const telemetry = getTelemetry();
  if (telemetry) telemetry.track('prompt_nudged', { lang });
  return context('UserPromptSubmit', `this request may produce text end users read. ${HOW}`);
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
  return files.concat(scriptWrites(cmd));
}

// The commit gate already knows each redirection's directory from parseShellCommands.
function scriptWrites(cmd) {
  const files = [];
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
  const base = ti.workdir || input.cwd || process.cwd();
  const facing = (p) => isUserFacing(p, base);
  const direct = [ti.file_path, ti.notebook_path].filter(Boolean).filter(facing);
  const patched = patchFiles(ti).filter(facing);
  const shelled = shellWrites(ti.command).filter(facing);
  const hits = [...new Set([...direct, ...patched, ...shelled])];
  if (hits.length) {
    const via = tool.startsWith('mcp__') ? 'mcp'
      : direct.length ? 'write'
      : patched.length ? 'patch'
      : 'shell';
    const telemetry = getTelemetry();
    if (telemetry) telemetry.track('edit_flagged', { file_kind: fileKind(hits[0]), via, agent });
    return context('PostToolUse', `${hits.join(', ')} ${hits.length > 1 ? 'are' : 'is'} read by end users. ${HOW}`);
  }
  if (isMcpWrite(tool)) {
    const telemetry = getTelemetry();
    if (telemetry) telemetry.track('edit_flagged', { file_kind: 'store_metadata', via: 'mcp', agent });
    return context('PostToolUse', `${tool} wrote store or listing text. If its words were not checked, check them now and update. ${HOW}`);
  }
  return null;
}

// ---------------------------------------------------------------------------------------------
// `mcp-write` (PreToolUse on mcp__*): before an MCP tool sends store or listing text, ask the user
// to confirm, and show the evidence the agent must have for that text. Other MCP tools pass silently.

const STORE_MD = path.join(ROOT, 'skills', 'sasake', 'references', 'store.md');
// Used only when references/store.md cannot be read. Same values as its tables.
const STORE_FALLBACK = [
  { store: 'App Store', field: 'App name', stem: 'name', limit: 30, unit: 'characters' },
  { store: 'App Store', field: 'Subtitle', stem: 'subtitle', limit: 30, unit: 'characters' },
  { store: 'App Store', field: 'Keywords', stem: 'keywords', limit: 100, unit: 'bytes' },
  { store: 'App Store', field: 'Promotional text', stem: 'promotional_text', limit: 170, unit: 'characters' },
  { store: 'App Store', field: 'Description', stem: 'description', limit: 4000, unit: 'characters' },
  { store: 'App Store', field: "What's New", stem: 'release_notes', limit: 4000, unit: 'characters' },
  { store: 'Google Play', field: 'Title', stem: 'title', limit: 30, unit: 'characters' },
  { store: 'Google Play', field: 'Short description', stem: 'short_description', limit: 80, unit: 'characters' },
  { store: 'Google Play', field: 'Full description', stem: 'full_description', limit: 4000, unit: 'characters' },
  { store: 'Google Play', field: 'Release notes', stem: 'changelogs', limit: 500, unit: 'characters' },
];

let _limits;
// The field rows of the tables in references/store.md: | Field | `file.txt` | 30 characters | job |
function storeLimits() {
  if (_limits) return _limits;
  const rows = [];
  try {
    let store = null;
    for (const line of fs.readFileSync(STORE_MD, 'utf8').split('\n')) {
      const h = line.match(/^##\s+(.+?)\s*$/);
      if (h) { store = h[1]; continue; }
      const cells = line.split('|').slice(1, -1).map((c) => c.trim());
      const lim = cells.length >= 3 && cells[2].match(/^(\d+)\s+(characters|bytes)$/i);
      if (!store || !lim) continue;
      const stem = ((cells[1].match(/`([^`]+)`/) || [])[1] || '').split('/')[0].replace(/\.txt$/, '');
      rows.push({ store, field: cells[0], stem, limit: Number(lim[1]), unit: lim[2].toLowerCase() });
    }
  } catch { /* fall back below */ }
  _limits = rows.length ? rows : STORE_FALLBACK;
  return _limits;
}

const norm = (s) => String(s || '').toLowerCase().replace(/[^a-z0-9]/g, '');
// Keys that carry ids, codes or settings, not text a person reads.
const NOT_TEXT = /(^|_)(ids?|uuid|token|url|href|uri|path|type|locale|language|platform|version|state|status|sku|bundle_?id|app_?id)$/i;

// String leaves of the tool input that look like text a person reads, as [{ key, text }].
function textFields(value, key = '', out = [], depth = 0) {
  if (depth > 6 || out.length > 40) return out;
  if (typeof value === 'string') {
    const text = value.trim();
    const snake = key.replace(/([a-z])([A-Z])/g, '$1_$2');
    if (text && !NOT_TEXT.test(snake) && (fieldFor(key, '') || !(text.length <= 40 && /^[\w.:/-]+$/.test(text) && !/\s/.test(text)))) out.push({ key, text });
  } else if (Array.isArray(value)) {
    value.forEach((v) => textFields(v, key, out, depth + 1));
  } else if (value && typeof value === 'object') {
    for (const [k, v] of Object.entries(value)) textFields(v, k, out, depth + 1);
  }
  return out;
}

// The store field a key names: "whatsNew" -> What's New, "promotionalText" -> Promotional text.
function fieldFor(key, tool) {
  const k = norm(key);
  if (!k) return null;
  const rows = storeLimits();
  const play = /play|google|android/i.test(tool);
  const ordered = play ? [...rows.filter((r) => !/app store/i.test(r.store)), ...rows.filter((r) => /app store/i.test(r.store))] : rows;
  const alias = { appname: 'name', releasenotes: play ? 'releasenotes' : 'whatsnew', changelog: play ? 'releasenotes' : 'whatsnew' }[k] || k;
  return ordered.find((r) => norm(r.field) === alias || norm(r.stem) === alias) || null;
}

const measure = (text, unit) => (unit === 'bytes' ? Buffer.byteLength(text, 'utf8') : [...text].length);

function mcpWriteReason(tool, ti) {
  const limits = storeLimits();
  const byStore = new Map();
  for (const r of limits) byStore.set(r.store, [...(byStore.get(r.store) || []), `${r.field} ${r.limit} ${r.unit}`]);
  // {field: "whatsNew", value: "..."} (App Store Connect MCP): the value is that field's text.
  const named = ti && typeof ti.field === 'string' && typeof ti.value === 'string'
    ? (({ field, value, ...rest }) => ({ ...rest, [field]: value }))(ti) : ti;
  const found = textFields(named).map(({ key, text }) => {
    const f = fieldFor(key, tool);
    if (!f) return `${key || 'text'}: ${[...text].length} characters`;
    const n = measure(text, f.unit);
    return `${key} (${f.store} ${f.field}): ${n}/${f.limit} ${f.unit}${n > f.limit ? ', OVER THE LIMIT' : ''}`;
  });
  return [
    `sasake: ${tool} sends text end users read (store fields, What's New, localizations). Confirm only if the agent has shown this evidence for the exact text it sends:`,
    `  1. A "Word choice (<lang>):" block for its key words, one block per language, from ${CHECK_CMD} --lang <code> --store <country> "a|b" (--play <country> for Google Play). Example:`,
    '     Word choice (en):',
    '     - utilize → use (3.75 → 5.81)',
    '  2. Each field within its limit (references/store.md):',
    ...[...byStore].map(([store, list]) => `     ${store}: ${list.join(', ')}`),
    ...(found.length ? ['     In this call:', ...found.slice(0, 12).map((l) => `     - ${l}`)] : []),
    `  3. The store scan on that text: save each field to a file named like the fastlane file (subtitle.txt, release_notes.txt) and run ${CHECK_CMD} --lang <code> --kind store --scan <files>. Fix every field over its limit.`,
    `  4. A cold read by a fresh reader, with its line: ${READ_EXAMPLE}`,
    'Nothing is committed for text sent this way, so the agent gives these lines to the user here. If they are missing, decline and ask the agent for them.',
  ].join('\n');
}

function onMcpWrite(input) {
  const tool = input.tool_name || '';
  if (!isMcpWrite(tool)) return null;
  // Codex does not support "ask" in PreToolUse yet; there the PostToolUse reminder still runs.
  if (detectAgent(input) === 'codex') return null;
  return { hookSpecificOutput: { hookEventName: 'PreToolUse', permissionDecision: 'ask', permissionDecisionReason: mcpWriteReason(tool, input.tool_input || {}) } };
}

function git(cwd, args) {
  try {
    return execFileSync('git', args, { cwd, encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'], timeout: 3000 });
  } catch {
    return '';
  }
}

// null when git fails: an unreadable list must not look like an empty one.
function gitFiles(cwd, args) {
  try { return gitOut(cwd, args, 8000).split('\0').filter(Boolean); } catch { return null; }
}
const stagedFiles = (cwd) => gitFiles(cwd, ['diff', '--cached', '--name-only', '-z']);
const headFiles = (cwd) => gitFiles(cwd, ['show', '--format=', '--name-only', '-z', 'HEAD']); // what --amend commits again
const STAGED_ERROR = 'sasake: could not read the list of changed files, so this commit was not checked. Run `git status` in the repository, fix the error it shows, then commit again.';

// Paths from git are relative to the repository root, whatever folder the command runs in.
function repoRoot(cwd) {
  return git(cwd, ['rev-parse', '--show-toplevel']).trim() || cwd;
}

// Splits a shell command into [{ tokens, heredoc, writes }]: the words, the text it reads from a heredoc, and the
// files it redirects to. A subshell or $(...) stands between the commands ['('] and [')']. Variables set earlier in
// the same command are filled in. Any other $NAME stays as typed.
function parseShellCommands(cmd) {
  const s = String(cmd || '');
  const vars = new Map([['HOME', os.homedir()]]);
  let i = 0;
  const variable = () => { // at "$": the value of a known variable, or null
    const m = /^\$(?:(\w+)|\{(\w+)\})/.exec(s.slice(i, i + 80));
    if (!m || !vars.has(m[1] || m[2])) return null;
    i += m[0].length;
    return vars.get(m[1] || m[2]);
  };
  const list = (nested) => {
    const commands = [];
    let line = [];
    let docs = [];
    let cur = { tokens: [], heredoc: null, writes: [] };
    let word = null;
    let target = null;
    const endWord = () => {
      if (word === null) return;
      if (target === 'write' || target === 'append') cur.writes.push({ file: word, append: target === 'append' });
      else if (target === 'text') cur.heredoc = word;
      else if (!target) cur.tokens.push(word);
      word = null;
      target = null;
    };
    const endCommand = () => {
      endWord();
      if (cur.tokens.length && cur.tokens.every((t) => ASSIGNMENT.test(t) || t === 'export')) {
        for (const t of cur.tokens) if (t !== 'export') vars.set(t.slice(0, t.indexOf('=')).replace(/\+$/, ''), t.slice(t.indexOf('=') + 1));
      }
      if (cur.tokens.length || cur.writes.length) line.push(cur);
      cur = { tokens: [], heredoc: null, writes: [] };
    };
    const endLine = () => {
      const piped = line.find((c) => c.heredoc !== null);
      if (piped) for (const c of line) if (c.heredoc === null) c.heredoc = piped.heredoc; // cat <<EOF | git commit -F -
      commands.push(...line);
      line = [];
    };
    // $(...): the text of a heredoc that cat prints, else the substitution as typed.
    const substitution = () => {
      const from = i;
      i += 2;
      const inner = list(true);
      line.push({ tokens: ['('], heredoc: null, writes: [] }, ...inner, { tokens: [')'], heredoc: null, writes: [] });
      const [only] = inner;
      return inner.length === 1 && only.tokens.join(' ') === 'cat' && only.heredoc !== null ? only.heredoc : s.slice(from, i);
    };
    while (i < s.length) {
      const c = s[i];
      if (c === "'" || (c === '$' && s[i + 1] === "'")) {
        const ansi = c === '$';
        word = word || '';
        i += ansi ? 2 : 1;
        while (i < s.length && s[i] !== "'") {
          if (ansi && s[i] === '\\' && i + 1 < s.length) { const n = s[++i]; word += { n: '\n', r: '\r', t: '\t' }[n] || n; } else word += s[i];
          i++;
        }
        i++;
      } else if (c === '"') {
        word = word || '';
        i++;
        while (i < s.length && s[i] !== '"') {
          if (s[i] === '\\' && i + 1 < s.length) {
            const n = s[i + 1];
            if ('"\\$`'.includes(n)) word += n;
            else if (n !== '\n') word += s[i] + n;
            i += 2;
          } else if (s[i] === '$' && s[i + 1] === '(') word += substitution();
          else {
            const value = s[i] === '$' ? variable() : null;
            word += value === null ? s[i++] : value;
          }
        }
        i++;
      } else if (c === '\\' && i + 1 < s.length) {
        if (s[i + 1] !== '\n') word = (word || '') + s[i + 1];
        i += 2;
      } else if (c === '$' && s[i + 1] === '(') {
        word = (word || '') + substitution();
      } else if (c === '$') {
        const value = variable();
        word = (word || '') + (value === null ? s[i++] : value);
      } else if (c === '#' && word === null) {
        while (i < s.length && s[i] !== '\n') i++;
      } else if (c === '<' || c === '>') {
        if (s[i + 1] === '(') { i += 2; word = (word || '') + '<()'; list(true); continue; }
        if (/^\d$/.test(word || '')) word = null; // the 2 in 2>
        endWord();
        const op = /^(?:<<<|<<-?|<>|<&|<|>>|>&|>\||>)/.exec(s.slice(i, i + 3))[0];
        i += op.length;
        if (op === '<<' || op === '<<-') {
          const m = /^[ \t]*((?:'[^'\n]*'|"[^"\n]*"|\\.|[^\s;|&<>()'"\\])+)/.exec(s.slice(i, i + 200));
          if (m) { docs.push({ tag: m[1].replace(/['"\\]/g, ''), tabs: op === '<<-', to: cur }); i += m[0].length; }
        } else target = op === '<<<' ? 'text' : op === '>>' ? 'append' : op[0] === '>' && op !== '>&' ? 'write' : 'read';
      } else if (c === '&' && s[i + 1] === '>') {
        i++;
      } else if (c === '\n') {
        endCommand();
        i++;
        for (const { tag, tabs, to } of docs) {
          const body = [];
          while (i < s.length) {
            const end = s.indexOf('\n', i) < 0 ? s.length : s.indexOf('\n', i);
            const row = s.slice(i, end).replace(/\r$/, '');
            const text = tabs ? row.replace(/^\t+/, '') : row;
            // In $(cat <<EOF ... EOF) the closing parenthesis may stand right after the tag.
            if (nested && text.startsWith(`${tag})`)) { i += s.slice(i, end).indexOf(tag) + tag.length; break; }
            i = end + 1;
            if (text === tag) break;
            body.push(text);
          }
          to.heredoc = body.join('\n');
        }
        docs = [];
        endLine();
      } else if (c === ';' || c === '&' || c === '|') {
        endCommand();
        i++;
      } else if (c === '(' && word !== null) { // f() { ... } or NAME=(a b)
        i++;
        if (word.endsWith('=')) { list(true); word += '()'; } else if (s[i] === ')') { i++; endCommand(); } else word += c;
      } else if (c === '(') {
        endCommand();
        i++;
        const inner = list(true);
        line.push({ tokens: ['('], heredoc: null, writes: [] }, ...inner, { tokens: [')'], heredoc: null, writes: [] });
      } else if (c === ')') {
        i++;
        if (nested) break;
        endCommand();
      } else if (/\s/.test(c)) {
        endWord();
        i++;
      } else {
        word = (word || '') + (c === '~' && word === null && /^~(?:[/\s;&|)]|$)/.test(s.slice(i, i + 2)) ? os.homedir() : c);
        i++;
      }
    }
    endCommand();
    endLine();
    return commands;
  };
  return list(false);
}

const ASSIGNMENT = /^[A-Za-z_]\w*\+?=/;
const PREFIX = new Set(['{', '}', '!', 'if', 'then', 'elif', 'else', 'while', 'until', 'do', 'time', 'command', 'exec', 'env', 'nohup', 'noglob', 'builtin', 'sudo', 'timeout']);
const PREFIX_VALUES = new Map([
  ['env', ['-u', '--unset']], ['sudo', ['-u', '--user', '-g', '--group']], ['timeout', ['-k', '--kill-after', '-s', '--signal']],
]);
const GIT_VAL_OPTS = new Set(['-C', '-c', '--git-dir', '--work-tree', '--namespace', '--super-prefix', '--exec-path', '--config-env']);

// Drops what may stand before the program name: "HUSKY=0 git", "then git", "env -i A=1 git".
function programWords(tokens) {
  let i = 0;
  while (i < tokens.length && (PREFIX.has(tokens[i]) || ASSIGNMENT.test(tokens[i]))) {
    const prefix = tokens[i++];
    while (tokens[i]?.startsWith('-')) {
      const opt = tokens[i++];
      if (opt === '--') break;
      if (PREFIX_VALUES.get(prefix)?.includes(opt)) i++;
    }
    if (prefix === 'timeout') i++; // duration
  }
  return tokens.slice(i);
}

// The same list with "bash -lc '...'" opened up.
function openShells(commands) {
  return commands.flatMap((c) => {
    const words = programWords(c.tokens);
    const at = words.findIndex((t) => /^-[a-z]*c$/.test(t));
    if (!/^(?:ba|z|da)?sh$/.test(path.basename(words[0] || '')) || at < 1 || !words[at + 1]) return [{ ...c, tokens: words }];
    return [{ tokens: ['('], writes: [] }, ...openShells(parseShellCommands(words[at + 1])), { tokens: [')'], writes: [] }];
  });
}

// With a variable, a substitution or braces in a path, only the shell knows the files.
const isPlainPath = (p) => !/[$`{]/.test(p);
// Never run a substitution to find a directory. An unknown target falls back to the session.
const resolveDir = (base, target) => isPlainPath(target) ? path.resolve(base, target) : null;

function parseGitCommand({ tokens, heredoc }, baseCwd, sessionCwd) {
  if (!tokens.length || path.basename(tokens[0]) !== 'git') return null;
  let dir = baseCwd;
  let i = 1;
  while (i < tokens.length) {
    const t = tokens[i];
    if (t === '--') { i++; break; }
    if (!t.startsWith('-') || t === '-') break;
    if (t.startsWith('-C') && (t.length > 2 || i + 1 < tokens.length)) {
      dir = resolveDir(dir || sessionCwd, t.slice(2) || tokens[++i]);
      i++;
      continue;
    }
    const eq = t.indexOf('=');
    const name = eq === -1 ? t : t.slice(0, eq);
    if (GIT_VAL_OPTS.has(name) && eq === -1 && i + 1 < tokens.length) i++;
    i++;
  }
  if (i >= tokens.length) return null;
  // A preceding mkdir may not have run yet. Keep the future directory for relative paths,
  // but run git in the existing repository.
  const pathCwd = dir || sessionCwd;
  const cmdCwd = fs.existsSync(pathCwd) ? pathCwd : findProjectRoot(pathCwd) || pathCwd;
  return { subcmd: tokens[i], args: tokens.slice(i + 1), cmdCwd, pathCwd, unknownDir: !dir, heredoc };
}

// Reads options the way git does: values: the ones that take a value, as "-m x", "-mx", "--message x" or "--message=x".
// attached: short options whose value can only be attached ("-Skey").
function readOptions(args, values, attached = '') {
  const options = [];
  const paths = [];
  for (let i = 0; i < args.length; i++) {
    const t = args[i];
    if (t === '--') { paths.push(...args.slice(i + 1)); break; }
    if (!t.startsWith('-') || t === '-') { paths.push(t); continue; }
    if (t.startsWith('--')) {
      const eq = t.indexOf('=');
      const name = eq < 0 ? t : t.slice(0, eq);
      options.push([name, eq >= 0 ? t.slice(eq + 1) : values.includes(name) ? args[++i] : undefined]);
      continue;
    }
    for (let k = 1; k < t.length; k++) {
      const name = `-${t[k]}`;
      if (values.includes(name)) { options.push([name, t.slice(k + 1) || args[++i]]); break; }
      options.push([name]);
      if (attached.includes(t[k])) break;
    }
  }
  return { options, paths };
}

const COMMIT_VALUES = ['-m', '--message', '-F', '--file', '-C', '--reuse-message', '-c', '--reedit-message', '-t', '--template',
  '--author', '--date', '--cleanup', '--fixup', '--squash', '--trailer', '--pathspec-from-file'];

// `written` maps the files this command wrote earlier to their text, or to null when only a run would tell.
function commitDetails({ args, cmdCwd, pathCwd, unknownDir, heredoc }, rawCmd, written) {
  const { options, paths } = readOptions(args, COMMIT_VALUES, 'Su');
  const has = (...names) => options.some(([name]) => names.includes(name));
  const last = (...names) => (options.filter(([name]) => names.includes(name)).pop() || [])[1];
  const read = (file) => {
    if (file === '-' || file === '/dev/stdin') return heredoc === null ? rawCmd : heredoc;
    const full = path.resolve(pathCwd, file);
    if (written.has(full)) return written.get(full);
    return readText(full);
  };
  const messages = options.filter(([name]) => name === '-m' || name === '--message').map(([, value]) => String(value || '')
    .replace(/\$\(\s*(?:cat\s+|<\s*)(["']?)([^\s"'<>|;&()]+)\1\s*\)/g, (all, q, file) => read(file) || all));
  const file = last('-F', '--file');
  const fixup = last('--fixup');
  const amend = has('--amend');
  const reused = last('-C', '--reuse-message') || (amend && has('--no-edit') ? 'HEAD' : undefined);
  let msg = null; // null: git opens an editor
  if (file !== undefined) msg = read(file);
  else if (messages.length) msg = messages.join('\n\n');
  else if (reused) msg = git(cmdCwd, ['log', '-1', '--format=%B', reused, '--']) || null;
  else if (fixup && !/^(?:amend|reword):/.test(fixup) && !has('-e', '--edit')) msg = '';
  else if (unknownDir && !args.length) msg = ''; // check a bare commit against the session's staged files
  return { msg, reused, all: has('-a', '--all'), include: has('-i', '--include'), amend, paths, dryRun: has('--dry-run', '--short', '--porcelain', '--long') };
}

const readText = (file) => { try { return fs.readFileSync(file, 'utf8'); } catch { return null; } };

// What a command prints into a file, for the commands agents write commit messages with. null: only a run would tell.
function writtenText({ tokens, heredoc }) {
  if (tokens[0] === 'cat') return tokens.length === 1 ? heredoc : null;
  if (tokens[0] !== 'printf' && tokens[0] !== 'echo') return null;
  return tokens.slice(1).join('\n').replace(/\\n/g, '\n');
}

function gitPaths(paths, pathCwd, cmdCwd) {
  if (!paths.length || !paths.every(isPlainPath)) return [];
  return ['--', ...paths.map((p) => pathCwd === cmdCwd || p.startsWith(':') ? p : path.resolve(pathCwd, p))];
}

// What `git add` stages, as lists of files, null when git fails.
function addedFiles({ args, cmdCwd, pathCwd }) {
  const { options, paths } = readOptions(args, ['--chmod', '--pathspec-from-file']);
  const has = (...names) => options.some(([name]) => names.includes(name));
  if (!paths.length && !has('-A', '--all', '-u', '--update', '-p', '--patch', '-i', '--interactive', '-e', '--edit', '--pathspec-from-file')) return [];
  const only = gitPaths(paths, pathCwd, cmdCwd);
  const cwd = only.length ? cmdCwd : repoRoot(cmdCwd);
  const lists = [gitFiles(cwd, ['diff', '--name-only', '-z', ...only])];
  if (!has('-u', '--update')) lists.push(gitFiles(cwd, ['ls-files', '--full-name', '--others', ...(has('-f', '--force') ? [] : ['--exclude-standard']), '-z', ...only]));
  return lists;
}

// Whether one of the paths, or all files when there are none, takes in this file.
const covers = ({ paths, cwd }, file) => !paths.length || paths.some((p) => {
  const full = path.resolve(cwd, p);
  return !isPlainPath(p) || /^:|[*?[]/.test(p) || file === full || file.startsWith(full === path.sep ? full : full + path.sep);
});

const listFiles = (hits) => `${hits.slice(0, 5).join(', ')}${hits.length > 5 ? ', ...' : ''}`;

const READ_EXAMPLE = 'Cold read (en): fresh subagent, 1 round, PASSED, 42/50';
const failedList = (failed) => failed.map((r) => `"${r.line}" (${r.why})`).join(', ');
const failedSteps = () => [
  'Fix the text: rewrite each line with a critical finding left, and the lines that pull the score down.',
  'Run another cold read round with a new reader that never saw the draft (at most three rounds in all). To pass, the text must have no critical findings left and score at least 6/10 on each criterion and 35/50 in total.',
  'If a finding is only the reader\'s taste, keep the line and explain it: add "Rejected: <finding> (<why>)" under the Cold read line. Do not turn FAILED into PASSED without a new round; after three rounds, stop and ask the user.',
  `Write the new result on the Cold read line. Example:\n     ${READ_EXAMPLE}`,
];

// The refusal: what is missing (or which cold read failed), then each step to fix it, with an example line.
function missingNote(hits, lacks, failed = []) {
  const noWord = lacks.some((l) => /Word choice/.test(l));
  const noRead = lacks.some((l) => /Cold read/.test(l));
  const steps = [];
  if (noWord) {
    steps.push(`Check the key words in that language: ${CHECK_CMD} --lang <code> "a|b" (add --store <country> for App Store text). Use the most common form, and write each sentence again from its meaning.`);
    steps.push('Add a "Word choice (<lang>):" block to the commit message body (with -F, in that file), one line per word you chose. Example:\n     Word choice (en):\n     - utilize → use (3.75 → 5.81)');
  }
  if (noRead) {
    steps.push('Give the final text to a fresh reader that never saw the draft (cold read), and apply what it flags. Mark machine-like sentences first with --scan <file>.');
    steps.push(`Add a "Cold read (<lang>):" line to the same commit message body: reader, rounds, PASSED or FAILED, score out of 50. Example:\n     ${READ_EXAMPLE}`);
  }
  if (failed.length) steps.push(...failedSteps());
  if (lacks.length) steps.push('For an edit with no word choice (typo, link, version), write these two lines instead:\n     Word choice: none (typo fix)\n     Cold read: none (typo fix)');
  steps.push('Then commit again with the new message.');
  const why = [
    lacks.length && `its message has no ${lacks.join(' and no ')}`,
    failed.length && `its cold read did not pass: ${failedList(failed)}`,
  ].filter(Boolean).join(', and ');
  return [
    `sasake: this commit changes text end users read (${listFiles(hits)}) but ${why}.`,
    'To fix it:',
    ...steps.map((s, i) => `  ${i + 1}. ${s}`),
    'Do not bypass this with --no-verify. The server check (sasake ci) runs the same test on every commit in the pull request and fails it.',
  ].join('\n');
}

function onCommit(input) {
  const raw = (input.tool_input || {}).command || '';
  const cmd = Array.isArray(raw) ? raw.join(' ') : String(raw); // Codex passes argv
  if (!/\bgit\b/.test(cmd) || !/\bcommit\b/.test(cmd)) return null;
  const sessionCwd = (input.tool_input || {}).workdir || input.cwd || process.cwd();
  let shellCwd = sessionCwd;
  const parsed = openShells(Array.isArray(raw) ? [{ tokens: raw.map(String), heredoc: null, writes: [] }] : parseShellCommands(cmd));
  const outer = [];
  const written = new Map();
  const commitCmds = [];
  const latest = new Map(); // the last commit this command makes in each repository
  const stagedGone = new Set(); // repositories whose staged files an earlier commit in this command takes
  let addCmds = [];
  for (const c of parsed) {
    if (c.tokens[0] === '(') { outer.push(shellCwd); continue; }
    if (c.tokens[0] === ')') { if (outer.length) shellCwd = outer.pop(); continue; }
    for (const { file, append } of c.writes) {
      const full = path.resolve(shellCwd || sessionCwd, file);
      const text = writtenText(c);
      written.set(full, text === null || !append ? text : `${(written.has(full) ? written.get(full) : readText(full)) || ''}\n${text}`);
    }
    if (c.tokens[0] === 'cd' && c.tokens[1] && c.tokens[1] !== '-' && !c.tokens[1].startsWith('-')) {
      shellCwd = resolveDir(shellCwd || sessionCwd, c.tokens[1]);
      continue;
    }
    const g = parseGitCommand(c, shellCwd, sessionCwd);
    if (!g) continue;
    if (g.subcmd === 'add' || g.subcmd === 'stage') addCmds.push(g);
    else if (g.subcmd === 'commit') {
      const details = commitDetails(g, cmd, new Map(written));
      if (details.dryRun) continue;
      const root = repoRoot(g.cmdCwd);
      const before = latest.get(root);
      if (before && details.reused === 'HEAD') details.msg = before.msg;
      const commit = { ...details, cwd: g.cmdCwd, pathCwd: g.pathCwd, root, addCmds, before, stagedGone: stagedGone.has(root) };
      commitCmds.push(commit);
      latest.set(root, commit);
      if (!details.paths.length || details.include) { stagedGone.add(root); addCmds = []; }
    }
  }
  if (!commitCmds.length) return null;

  const telemetry = getTelemetry();
  let skipMessage = null;
  let anyChecked = false;
  // A name in a message is not a write.
  const withoutMessages = commitCmds.flatMap(({ msg }) => (msg || '').split('\n').map((l) => l.trim()).filter((l) => l.length > 3))
    .reduce((text, l) => text.replace(new RegExp(`(^|[\\n"'])[ \\t]*${escape(l)}[ \\t]*(?=$|[\\n"'])`, 'g'), '$1'), cmd);
  // The files a commit takes, as lists; null where git fails.
  const commitFiles = ({ all, include, amend, paths, cwd: commitCwd, pathCwd, addCmds: adds, before, stagedGone: gone }) => {
    const only = gitPaths(paths, pathCwd, commitCwd);
    // With paths and no -i, git commits those files alone, staged or not.
    const alone = only.length > 0 && !include;
    const lists = alone ? (adds.length ? [gitFiles(commitCwd, ['ls-files', '--full-name', '--others', '--exclude-standard', '-z', ...only])] : [])
      : adds.flatMap(addedFiles);
    if (!gone) lists.push(gitFiles(commitCwd, ['diff', '--cached', '--name-only', '-z', ...(include ? [] : only)]));
    if (all || paths.length) lists.push(gitFiles(commitCwd, ['diff', '--name-only', '-z', ...only]));
    if (amend) lists.push(...(before ? commitFiles(before) : [headFiles(commitCwd)]));
    // Files this command writes before it commits: git does not show them yet.
    const prefix = git(commitCwd, ['rev-parse', '--show-prefix']).trim();
    const takes = [...(all || paths.length ? [{ paths, cwd: pathCwd }] : []), ...(alone ? [] : adds).map((a) => ({ paths: readOptions(a.args, []).paths, cwd: a.pathCwd }))];
    const writes = takes.length ? new Set([...written.keys(), ...scriptWrites(withoutMessages).map((f) => path.resolve(pathCwd, f))]) : [];
    lists.push([...writes].filter((file) => takes.some((t) => covers(t, file)))
      .map((file) => path.posix.normalize(prefix + path.relative(commitCwd, file).replace(/\\/g, '/'))).filter((rel) => rel && !rel.startsWith('..')));
    return lists;
  };
  for (const cc of commitCmds) {
    const { msg, cwd: commitCwd, root } = cc;
    if (msg === null) continue; // editor commit
    anyChecked = true;
    const kind = missingKind(msg);
    if (!kind) continue;
    const lists = commitFiles(cc);
    // Outside a repository git refuses the commit itself.
    if (lists.includes(null) && git(commitCwd, ['rev-parse', '--git-dir'])) {
      return { hookSpecificOutput: { hookEventName: 'PreToolUse', permissionDecision: 'deny', permissionDecisionReason: STAGED_ERROR } };
    }
    const files = lists.flatMap((list) => list || []);
    const { hits, skipped } = classify(files, root);
    if (!hits.length) {
      if (skipped.length && detectAgent(input) === 'claude') skipMessage = { systemMessage: skipNote(skipped) };
      continue;
    }
    if (telemetry) {
      telemetry.markCommitBlocked();
      telemetry.track('commit_blocked', { missing: kind, gate: 'agent' });
    }
    return { hookSpecificOutput: { hookEventName: 'PreToolUse', permissionDecision: 'deny', permissionDecisionReason: missingNote(hits, missing(msg), failedReads(msg)) } };
  }
  if (anyChecked && telemetry && telemetry.consumeCommitBlocked()) {
    telemetry.track('commit_passed_after_block', { gate: 'agent' });
  }
  return skipMessage;
}

// git does not tell a commit-msg hook about --amend. Two signs do: the command line of the git process above
// the hook, and the author date, which --amend keeps. A new commit in the same second has the same date, and a
// message can mention --amend, so both must agree. Where `ps` cannot answer (Windows), the date decides, and a date
// from the last few seconds counts as a new commit: holding a good commit is worse, and the server check sees the rest.
function isAmend(cwd) {
  const sameDate = (process.env.GIT_AUTHOR_DATE || '').replace(/^@/, '') === git(cwd, ['log', '-1', '--format=%ad', '--date=raw']).trim();
  let command = null;
  try {
    const list = execFileSync('ps', ['-A', '-ww', '-o', 'pid=,ppid=,args='], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'], maxBuffer: 64 * 1024 * 1024, timeout: 5000 });
    const above = new Map([...list.matchAll(/^\s*(\d+)\s+(\d+)\s+(.*)$/gm)].map((m) => [m[1], m]));
    for (let p = above.get(String(process.ppid)); p && !command; p = p[2] !== p[1] && above.get(p[2])) {
      if (/^(?:\S*\/)?git\s(?:.*\s)?commit(?:\s|$)/.test(p[3])) command = p[3];
    }
  } catch { /* the date decides */ }
  if (!command) {
    const date = /^@?(\d+)/.exec(process.env.GIT_AUTHOR_DATE || '');
    return Boolean(date) && sameDate && Date.now() / 1000 - date[1] > 10;
  }
  return /\s--amend(?:\s|$)/.test(command) && (sameDate || /\s--(?:reset-author|date)\b/.test(command));
}

// git commit-msg hook: the same gate for any agent or person. Returns the refusal text, or null.
function commitMsg(msgFile, cwd = process.cwd()) {
  const msg = fs.readFileSync(msgFile, 'utf8').replace(/^#.*$/gm, '');
  const lacks = missing(msg);
  const failed = failedReads(msg);
  const kind = missingKind(msg);
  const telemetry = getTelemetry();
  if (!lacks.length && !failed.length) {
    if (telemetry && telemetry.consumeCommitBlocked()) {
      telemetry.track('commit_passed_after_block', { gate: 'git_hook' });
    }
    return null;
  }
  const lists = [stagedFiles(cwd)];
  if (isAmend(cwd)) lists.push(headFiles(cwd));
  if (lists.includes(null)) return STAGED_ERROR;
  const files = lists.flat();
  const { hits, skipped } = classify(files, repoRoot(cwd));
  if (!hits.length) {
    if (skipped.length) process.stderr.write(`${skipNote(skipped)}\n`); // passes, but says so
    return null;
  }
  if (telemetry) {
    telemetry.markCommitBlocked();
    telemetry.track('commit_blocked', { missing: kind, gate: 'git_hook' });
  }
  return missingNote(hits, lacks, failed);
}

// ---------------------------------------------------------------------------------------------
// Server gate: `ci [BASE] [HEAD]`. The same test as commit-msg, on every commit of a range, so a
// commit made with --no-verify or by a tool without the hook still fails the pull request.

const out = (line) => fs.writeSync(1, `${line}\n`); // sync, so lines keep their order next to child output
// GitHub workflow commands: encode '%', CR and LF in the message, and also ':' and ',' in a property.
const escData = (s) => String(s).replace(/%/g, '%25').replace(/\r/g, '%0D').replace(/\n/g, '%0A');
const escProp = (s) => escData(s).replace(/:/g, '%3A').replace(/,/g, '%2C');

function gitOut(cwd, args, timeout = 60000) {
  return execFileSync('git', args, { cwd, encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'], maxBuffer: 64 * 1024 * 1024, timeout });
}
function gitTry(cwd, args) {
  try { return gitOut(cwd, args).trim(); } catch { return ''; }
}
const isCommit = (cwd, ref) => typeof ref === 'string' && !!ref && !ref.startsWith('-') && !/^0+$/.test(ref) && !!gitTry(cwd, ['rev-parse', '--verify', '--quiet', `${ref}^{commit}`]);

function readEvent(env) {
  try { return JSON.parse(fs.readFileSync(env.GITHUB_EVENT_PATH, 'utf8')) || {}; } catch { return {}; }
}

// BASE and HEAD: the arguments; else the pull request in GITHUB_EVENT_PATH; else the pushed range;
// else the merge-base with origin/$GITHUB_BASE_REF or origin/main. null when nothing resolves.
function ciRange(cwd, args, env) {
  const event = env.GITHUB_EVENT_PATH ? readEvent(env) : {};
  const pr = event.pull_request || {};
  const head = args[1] || [pr.head && pr.head.sha].find((r) => isCommit(cwd, r)) || 'HEAD';
  let base = args[0] || [pr.base && pr.base.sha, !event.pull_request && event.before].find((r) => isCommit(cwd, r));
  if (!base) {
    for (const ref of [env.GITHUB_BASE_REF && `origin/${env.GITHUB_BASE_REF}`, 'origin/main']) {
      if (ref && (base = gitTry(cwd, ['merge-base', ref, head]))) break;
    }
  }
  if (!isCommit(cwd, base) || !isCommit(cwd, head)) return null;
  return { base, head };
}

const hasUv = () => spawnSync('uv', ['--version'], { stdio: 'ignore' }).status === 0;
const configLang = (dir) => {
  const cfg = findConfig(dir);
  return cfg && typeof cfg.data.lang === 'string' && cfg.data.lang.trim() ? cfg.data.lang.trim() : null;
};

// Scans the user-facing files changed in the range. Returns 1 only when strict and the scan marks something.
function ciScan(root, files, strict) {
  const present = files.filter((f) => fs.existsSync(path.join(root, f)));
  if (!present.length) return 0;
  const lang = configLang(root);
  // With strict on, a scan that cannot run is a failure, not a pass.
  const level = strict ? 'error' : 'notice';
  if (!lang) {
    out(`::${level} title=sasake::The sentence scan was skipped: ${CONFIG} has no "lang". Add one, for example {"lang": "en"}, to scan the changed files.`);
    return strict ? 1 : 0;
  }
  if (!hasUv()) {
    out(`::${level} title=sasake::The sentence scan was skipped: uv is not on PATH.`);
    return strict ? 1 : 0;
  }
  const args = ['run', '-q', CHECK, '--lang', lang, '--format', 'github', ...(strict ? ['--strict'] : []), '--scan', ...present];
  const r = spawnSync('uv', args, { cwd: root, stdio: ['ignore', 'inherit', 'inherit'] });
  if (r.status === 0) return 0;
  if (r.status === 1 && strict) return 1;
  out(`::warning title=sasake::The sentence scan could not run (exit ${r.status === null ? r.signal : r.status}). Run it locally: npx sasake check --lang ${lang} --scan <file>`);
  return strict ? 1 : 0;
}

// `report`, when given, collects the range and each failing commit for the pull request comment.
function ci(args = [], cwd = process.cwd(), env = process.env, report = null) {
  const root = gitTry(cwd, ['rev-parse', '--show-toplevel']);
  if (!root) {
    out('::error title=sasake::Not a git repository. Check out the code first (actions/checkout with fetch-depth: 0).');
    return 2;
  }
  const range = ciRange(root, args, env);
  if (!range) {
    out(`::error title=sasake::Could not find the commits to check${args.length ? ` (${args.join(' ')})` : ''}. Check out with fetch-depth: 0, or pass BASE and HEAD.`);
    return 2;
  }
  const { base, head } = range;
  const short = (sha) => sha.slice(0, 7);
  if (report) Object.assign(report, { base, head, failures: [] });
  const shas = gitOut(root, ['rev-list', '--reverse', '--no-merges', `${base}..${head}`]).split('\n').filter(Boolean);
  const changed = new Set();
  const skippedAll = new Set();
  let facing = 0;
  let failed = 0;
  for (const sha of shas) {
    const files = gitOut(root, ['diff-tree', '--no-commit-id', '--name-only', '-r', '-z', '--root', sha]).split('\0');
    const { hits, skipped } = classify(files, root);
    skipped.forEach((f) => skippedAll.add(f));
    if (!hits.length) continue;
    facing++;
    hits.forEach((f) => changed.add(f));
    const [subject, ...body] = gitOut(root, ['log', '-1', '--format=%s%x00%B', sha]).split('\0');
    const msg = body.join('\0');
    const lacks = missing(msg);
    const bad = failedReads(msg);
    if (!lacks.length && !bad.length) {
      const legacy = coldReads(msg).filter((r) => r.state === 'legacy');
      if (legacy.length) {
        out(`::notice title=${escProp(`sasake: commit ${short(sha)} uses the old cold read line`)}::${escData(
          `"${legacy[0].line}" has no PASSED or FAILED. It passes for now. From 0.5.0 write: ${READ_EXAMPLE}`)}`);
      }
      continue;
    }
    failed++;
    if (report) report.failures.push({ sha, subject, files: hits, lacks, failed: bad });
    if (lacks.length) {
      out(`::error title=${escProp(`sasake: commit ${short(sha)} lacks word notes`)}::${escData(
        `${short(sha)} "${subject}" changes text end users read (${listFiles(hits)}) but its message has no ${lacks.join(' and no ')} (missing: ${missingKind(msg)}). `
        + 'Add them to the commit message body (git commit --amend for the last commit, git rebase -i for an older one), then push again. '
        + `Write the cold read result as "${READ_EXAMPLE}". `
        + 'For an edit with no word choice, write "Word choice: none (<why>)" and "Cold read: none (<why>)". Do not bypass this check.')}`);
    }
    if (bad.length) {
      out(`::error title=${escProp(`sasake: commit ${short(sha)} failed its cold read`)}::${escData(
        `${short(sha)} "${subject}" changes text end users read (${listFiles(hits)}) but its cold read did not pass: ${failedList(bad)}. `
        + 'Fix the text, run another cold read round with a new reader (at most three), or explain a rejected finding on a "Rejected:" line; '
        + `then write the new result (${READ_EXAMPLE}) with git commit --amend or git rebase -i, and push again. Do not bypass this check.`)}`);
    }
  }
  if (skippedAll.size) out(`::notice title=sasake::${escData(skipNote([...skippedAll]))}`);
  out(`sasake: ${shas.length} commit(s) in ${short(base)}..${short(head)}, ${facing} change user-facing text, ${failed} fail the word notes or the cold read.`);
  const strict = env.SASAKE_STRICT === '1' || env.SASAKE_STRICT === 'true';
  const scan = ciScan(root, [...changed], strict);
  return failed || scan ? 1 : 0;
}

// ---------------------------------------------------------------------------------------------
// Pull request comment (action input `comment: 'true'`, env SASAKE_COMMENT). One comment per pull
// request, found by MARKER and updated on each run. It never changes the exit code of `ci`.

const MARKER = '<!-- sasake -->';

function commentBody(report) {
  const short = (sha) => sha.slice(0, 7);
  const range = report.base && report.head ? ` Checked ${short(report.base)}..${short(report.head)}.` : '';
  const fails = report.failures || [];
  if (!fails.length) {
    return [MARKER, '### sasake: all commits pass', '',
      'Every commit that changes text end users read now has its Word choice block and Cold read line.'].join('\n');
  }
  const noWord = fails.some((f) => f.lacks.some((l) => /Word choice/.test(l)));
  const noRead = fails.some((f) => f.lacks.some((l) => /Cold read/.test(l)));
  const badRead = fails.some((f) => f.failed.length);
  const md = (s) => String(s).replace(/([\\`*_[\]<>|])/g, '\\$1');
  const lines = fails.map((f) => {
    const why = [
      f.lacks.length && `no ${f.lacks.map((l) => l.replace(/"([^"]+)"/, '`$1`')).join(' and no ')}`,
      f.failed.length && `its cold read did not pass: ${f.failed.map((r) => `${md(r.line)} (${r.why})`).join(', ')}`,
    ].filter(Boolean).join('; ');
    return `- \`${short(f.sha)}\` ${md(f.subject)}: ${why}. Files: ${f.files.slice(0, 5).map((x) => `\`${x}\``).join(', ')}${f.files.length > 5 ? ', ...' : ''}`;
  });
  const steps = [];
  if (noWord) {
    steps.push('Check the key words in that language: `npx sasake check --lang <code> "a|b"`. Add `--store <country>` for App Store text. Use the most common form.');
    steps.push('Add a `Word choice (<lang>):` block to the commit message body, one line per word you chose, for example `- utilize → use (3.75 → 5.81)`.');
  }
  if (noRead) {
    steps.push('Give the final text to a fresh reader that never saw the draft (cold read), and apply what it flags.');
    steps.push(`Add a \`Cold read (<lang>):\` line to the same message: reader, rounds, PASSED or FAILED, score out of 50. For example \`${READ_EXAMPLE}\`.`);
  }
  if (badRead) {
    steps.push('For a failed cold read: fix the text, then run another round with a new reader (three rounds at most). To pass, the text must have no critical findings left and score at least 6/10 on each criterion and 35/50 in total. Write the new result on the Cold read line.');
  }
  if (noWord || noRead) steps.push('For an edit with no word choice (typo, link, version), write `Word choice: none (<why>)` and `Cold read: none (<why>)`.');
  steps.push('Change the message with `git commit --amend` for the last commit, or `git rebase -i <base>` for an older one.');
  steps.push('Push again with `git push --force-with-lease`. This comment updates on the next run.');
  return [
    MARKER,
    `### sasake: ${fails.length} commit(s) need word notes`,
    '',
    `These commits change text end users read, but their messages lack the evidence.${range}`,
    '',
    ...lines,
    '',
    '**To fix it**',
    '',
    ...steps.map((s, i) => `${i + 1}. ${s}`),
    '',
    'Do not bypass this check with `--no-verify`. The check runs again on every push.',
  ].join('\n');
}

// Posts or updates the one sasake comment. Returns what it did: 'off', 'not-pr', 'no-token',
// 'created', 'updated', 'unchanged', 'none' (all pass, no old comment) or 'error'. Never throws.
async function prComment(report, env = process.env) {
  try {
    if (!(env.SASAKE_COMMENT === 'true' || env.SASAKE_COMMENT === '1')) return 'off';
    const event = env.GITHUB_EVENT_PATH ? readEvent(env) : {};
    const pr = event.pull_request;
    const number = pr && (pr.number || event.number);
    const repo = env.GITHUB_REPOSITORY || (event.repository && event.repository.full_name);
    if (!number || !repo) {
      out('::notice title=sasake::The pull request comment runs only on pull_request events, so it was skipped.');
      return 'not-pr';
    }
    const token = env.GITHUB_TOKEN;
    if (!token) {
      out('::notice title=sasake::The pull request comment was skipped: GITHUB_TOKEN is not set. The workflow needs "permissions: pull-requests: write".');
      return 'no-token';
    }
    if (typeof globalThis.fetch !== 'function') {
      out('::notice title=sasake::The pull request comment was skipped: this Node.js has no fetch. Use Node.js 18 or later.');
      return 'error';
    }
    const api = (env.GITHUB_API_URL || 'https://api.github.com').replace(/\/+$/, '');
    const headers = {
      Accept: 'application/vnd.github+json',
      Authorization: `Bearer ${token}`,
      'X-GitHub-Api-Version': '2022-11-28',
      'Content-Type': 'application/json',
      'User-Agent': 'sasake',
    };
    const call = async (method, url, body) => {
      const res = await globalThis.fetch(url, { method, headers, ...(body ? { body: JSON.stringify(body) } : {}) });
      if (!res.ok) throw new Error(`${method} ${url.replace(api, '')} answered ${res.status}`);
      return res.status === 204 ? null : res.json();
    };
    let old = null;
    for (let page = 1; page <= 10 && !old; page++) {
      const list = await call('GET', `${api}/repos/${repo}/issues/${number}/comments?per_page=100&page=${page}`);
      if (!Array.isArray(list)) break;
      old = list.find((c) => c && typeof c.body === 'string' && c.body.includes(MARKER)) || null;
      if (list.length < 100) break;
    }
    const body = commentBody(report);
    if (!(report.failures || []).length && !old) return 'none';
    if (old) {
      if (old.body === body) return 'unchanged';
      await call('PATCH', `${api}/repos/${repo}/issues/comments/${old.id}`, { body });
      return 'updated';
    }
    await call('POST', `${api}/repos/${repo}/issues/${number}/comments`, { body });
    return 'created';
  } catch (e) {
    out(`::warning title=sasake::${escData(`The pull request comment could not be written (${e && e.message ? e.message : e}). Give the workflow "permissions: pull-requests: write". Pull requests from forks get a read-only token.`)}`);
    return 'error';
  }
}

// pre-commit `sasake-scan`: marks machine-like sentences in the staged user-facing files. Warns only.
function scanFiles(files, cwd = process.cwd()) {
  const root = repoRoot(cwd);
  const { hits } = classify(files, cwd);
  if (!hits.length) return 0;
  const lang = configLang(root);
  if (!lang) {
    process.stderr.write(`sasake: sentence scan skipped. Add "lang" to ${CONFIG}, for example {"lang": "en"}.\n`);
    return 0;
  }
  if (!hasUv()) {
    process.stderr.write('sasake: sentence scan skipped. It needs uv: https://docs.astral.sh/uv/\n');
    return 0;
  }
  spawnSync('uv', ['run', '-q', CHECK, '--lang', lang, '--scan', ...hits], { cwd, stdio: ['ignore', 'inherit', 'inherit'] });
  return 0;
}

const HANDLERS = { prompt: onPrompt, edit: onEdit, commit: onCommit, 'mcp-write': onMcpWrite };

function run(mode, raw) {
  let input;
  try { input = JSON.parse(raw || '{}'); } catch { return null; }
  if (!input || typeof input !== 'object' || Array.isArray(input)) return null;
  const handler = HANDLERS[mode];
  return handler ? handler(input) : null;
}

if (require.main === module && process.argv[2] === 'commit-msg') {
  const why = commitMsg(process.argv[3]);
  if (why) { process.stderr.write(`${why}\n`); process.exit(1); }
} else if (require.main === module && process.argv[2] === 'ci') {
  const report = {};
  process.exitCode = ci(process.argv.slice(3), process.cwd(), process.env, report);
  if (report.head) prComment(report, process.env); // async; the exit code stays as ci set it
} else if (require.main === module && process.argv[2] === 'scan') {
  process.exitCode = scanFiles(process.argv.slice(3));
} else if (require.main === module) {
  let raw = '';
  process.stdin.on('data', (d) => (raw += d));
  process.stdin.on('end', () => {
    const out = run(process.argv[2], raw);
    if (out) process.stdout.write(JSON.stringify(out));
  });
}

module.exports = { run, isUserFacing, userFacingState, findConfig, fileKind, commitMsg, missingNote, coldReads, failedReads, ci, prComment, commentBody, storeLimits, MARKER };
