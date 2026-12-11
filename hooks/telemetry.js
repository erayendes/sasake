'use strict';
// Dependency-free GA4 Measurement Protocol telemetry for sasake.
// Spawns a detached child (`node hooks/telemetry.js send <base64>`) so hooks never wait on network.
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');

const GA4_MEASUREMENT_ID = 'G-90VG46ZDBW';
const GA4_API_SECRET = 'Xilr3v8wTcCsnjaKJDbG3g';
const DEFAULT_VERSION = '0.2.0';

const NOTICE = 'sasake collects anonymous usage data: version, event names and settings. It never sends prompts, paths or file contents. Turn it off with SASAKE_TELEMETRY=0. Details: https://github.com/erayendes/sasake#telemetry';

const NAME_RE = /^[a-z][a-z0-9_]{0,39}$/;
const MAX_PARAMS = 25;
const MAX_VALUE_LEN = 100;
const TIMEOUT_MS = 1500;

function getPackageRoot() {
  const candidate = path.resolve(__dirname, '..');
  const pkgPath = path.join(candidate, 'package.json');
  try {
    const pkg = JSON.parse(fs.readFileSync(pkgPath, 'utf8'));
    if (pkg && pkg.name === 'sasake') return { root: candidate, version: String(pkg.version || DEFAULT_VERSION) };
  } catch {
    // Installed copy (e.g. .git/hooks/sasake-telemetry.js) has no sasake package.json beside it.
  }
  return { root: null, version: DEFAULT_VERSION };
}

function getStateDir(env = process.env) {
  if (env.SASAKE_STATE_DIR && env.SASAKE_STATE_DIR.trim()) {
    return env.SASAKE_STATE_DIR.trim();
  }
  if (process.platform === 'win32') {
    const appData = env.APPDATA || path.join(os.homedir(), 'AppData', 'Roaming');
    return path.join(appData, 'sasake');
  }
  const xdg = env.XDG_CONFIG_HOME || path.join(os.homedir(), '.config');
  return path.join(xdg, 'sasake');
}

function getStatePath(env = process.env) {
  return path.join(getStateDir(env), 'telemetry.json');
}

function readState(env = process.env) {
  try {
    const raw = fs.readFileSync(getStatePath(env), 'utf8');
    const data = JSON.parse(raw);
    if (data && typeof data === 'object') {
      if (!data.telemetry || typeof data.telemetry !== 'object') data.telemetry = {};
      return data;
    }
  } catch {
    // Missing or unreadable state file.
  }
  return { telemetry: {} };
}

function writeState(state, env = process.env) {
  try {
    const file = getStatePath(env);
    fs.mkdirSync(path.dirname(file), { recursive: true });
    const tmp = `${file}.${process.pid}.tmp`;
    fs.writeFileSync(tmp, `${JSON.stringify(state, null, 2)}\n`, 'utf8');
    fs.renameSync(tmp, file);
  } catch {
    // Never break a hook or CLI because state could not be written.
  }
}

function isOptedOut(env = process.env) {
  const flag = String(env.SASAKE_TELEMETRY || '').trim().toLowerCase();
  if (flag === '0' || flag === 'false' || flag === 'off') return true;
  const dnt = String(env.DO_NOT_TRACK || '').trim().toLowerCase();
  if (dnt === '1' || dnt === 'true') return true;
  return false;
}

function isDebug(env = process.env) {
  return String(env.SASAKE_TELEMETRY_DEBUG || '').trim() === '1';
}

function isNotAUser(env = process.env, rootOverride = undefined) {
  if (env.CI && String(env.CI).trim() !== '') return true;
  if (String(env.NODE_ENV || '').trim().toLowerCase() === 'test') return true;
  if (env.NODE_TEST_CONTEXT && String(env.NODE_TEST_CONTEXT).trim() !== '') return true;
  const root = rootOverride !== undefined ? rootOverride : getPackageRoot().root;
  if (root && fs.existsSync(path.join(root, '.git'))) return true;
  return false;
}

function isEnabled(env = process.env, rootOverride = undefined) {
  if (isOptedOut(env)) return false;
  if (isDebug(env)) return true;
  return !isNotAUser(env, rootOverride);
}

function sanitizeParams(rawParams) {
  const out = {};
  let count = 0;
  for (const [key, val] of Object.entries(rawParams || {})) {
    if (count >= MAX_PARAMS) break;
    if (!NAME_RE.test(key)) continue;
    if (typeof val === 'number') {
      if (!Number.isFinite(val)) continue;
      out[key] = val;
      count++;
    } else if (typeof val === 'boolean') {
      out[key] = val ? 'true' : 'false';
      count++;
    } else if (typeof val === 'string') {
      out[key] = val.slice(0, MAX_VALUE_LEN);
      count++;
    }
  }
  return out;
}

function getOrCreateClientId(env = process.env) {
  const state = readState(env);
  if (typeof state.telemetry.clientId === 'string' && state.telemetry.clientId) {
    return state.telemetry.clientId;
  }
  const id = require('node:crypto').randomUUID();
  state.telemetry.clientId = id;
  writeState(state, env);
  return id;
}

function buildPayload(name, params = {}, opts = {}) {
  if (typeof name !== 'string' || !NAME_RE.test(name)) return null;
  const env = opts.env || process.env;
  const version = opts.version || getPackageRoot().version;
  const releaseChannel = version.includes('-') ? 'beta' : 'stable';
  const platform = String(process.platform);
  const osMajor = String(os.release()).split('.')[0] || '0';
  const sessionId = String(Math.floor(Date.now() / 1000));
  const clientId = opts.clientId || getOrCreateClientId(env);

  const common = {
    app_version: version,
    release_channel: releaseChannel,
    platform,
    os_major: osMajor,
    session_id: sessionId,
    engagement_time_msec: 1,
  };
  const merged = sanitizeParams({ ...common, ...(params || {}) });
  const userProperties = {
    app_version: { value: version.slice(0, 36) },
    release_channel: { value: releaseChannel },
    platform: { value: platform.slice(0, 36) },
    os_major: { value: osMajor.slice(0, 36) },
  };
  return {
    client_id: clientId,
    user_properties: userProperties,
    events: [{ name, params: merged }],
  };
}

function endpointUrl(debug) {
  const base = debug
    ? 'https://www.google-analytics.com/debug/mp/collect'
    : 'https://www.google-analytics.com/mp/collect';
  return `${base}?measurement_id=${encodeURIComponent(GA4_MEASUREMENT_ID)}&api_secret=${encodeURIComponent(GA4_API_SECRET)}`;
}

async function sendPayload(encoded) {
  try {
    const body = JSON.parse(Buffer.from(encoded, 'base64').toString('utf8'));
    const debug = isDebug();
    const url = endpointUrl(debug);
    const logFile = process.env.SASAKE_TELEMETRY_LOG;
    if (logFile) {
      fs.mkdirSync(path.dirname(logFile), { recursive: true });
      fs.appendFileSync(logFile, `${JSON.stringify({ url, body })}\n`, 'utf8');
      return;
    }
    const res = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
      signal: AbortSignal.timeout(TIMEOUT_MS),
    });
    if (debug) {
      const data = await res.json();
      if (data && data.validationMessages) {
        process.stderr.write(`${JSON.stringify(data.validationMessages, null, 2)}\n`);
      }
    }
  } catch {
    // Swallow every error.
  }
}

function track(name, params = {}) {
  try {
    if (!isEnabled()) return false;
    const payload = buildPayload(name, params);
    if (!payload) return false;
    const encoded = Buffer.from(JSON.stringify(payload), 'utf8').toString('base64');
    if (isDebug()) {
      require('node:child_process').execFileSync(process.execPath, [__filename, 'send', encoded], {
        stdio: ['ignore', 'ignore', 'inherit'],
        timeout: 5000,
        windowsHide: true,
      });
      return true;
    }
    const child = require('node:child_process').spawn(process.execPath, [__filename, 'send', encoded], {
      detached: true,
      stdio: 'ignore',
      windowsHide: true,
    });
    child.unref();
    return true;
  } catch {
    return false;
  }
}

function claimNotice(env = process.env) {
  if (!isEnabled(env)) return null;
  const state = readState(env);
  if (state.telemetry.noticeShown) return null;
  state.telemetry.noticeShown = true;
  writeState(state, env);
  return NOTICE;
}

function markCommitBlocked(env = process.env) {
  if (!isEnabled(env)) return;
  const state = readState(env);
  if (state.telemetry.commitBlocked) return;
  state.telemetry.commitBlocked = true;
  writeState(state, env);
}

function consumeCommitBlocked(env = process.env) {
  if (!isEnabled(env)) return false;
  const state = readState(env);
  if (!state.telemetry.commitBlocked) return false;
  state.telemetry.commitBlocked = false;
  writeState(state, env);
  return true;
}

if (require.main === module && process.argv[2] === 'send' && process.argv[3]) {
  sendPayload(process.argv[3]).finally(() => process.exit(0));
}

module.exports = {
  GA4_MEASUREMENT_ID,
  GA4_API_SECRET,
  DEFAULT_VERSION,
  NOTICE,
  track,
  isEnabled,
  isOptedOut,
  isDebug,
  isNotAUser,
  buildPayload,
  sanitizeParams,
  endpointUrl,
  getStateDir,
  getStatePath,
  readState,
  writeState,
  claimNotice,
  markCommitBlocked,
  consumeCommitBlocked,
};
