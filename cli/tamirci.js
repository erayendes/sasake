#!/usr/bin/env node
'use strict';
// Installs the tamirci skill for agents without a plugin system, and the git commit-msg hook
// that holds the same commit gate for any agent or person.
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { execFileSync } = require('node:child_process');

const ROOT = path.join(__dirname, '..');
const SKILL = path.join(ROOT, 'skills', 'tamirci');
const HOME = os.homedir();
const TARGETS = [
  { id: 'claude', label: 'Claude Code', dir: path.join(HOME, '.claude', 'skills') },
  { id: 'codex', label: 'Codex', dir: path.join(HOME, '.codex', 'skills') },
  { id: 'antigravity', label: 'Antigravity', dir: path.join(HOME, '.gemini', 'config', 'skills') },
  { id: 'gemini', label: 'Gemini CLI', dir: path.join(HOME, '.gemini', 'skills') },
  { id: 'cursor', label: 'Cursor', dir: path.join(HOME, '.cursor', 'skills') },
  { id: 'agents', label: 'Agent Skills standard', dir: path.join(HOME, '.agents', 'skills') },
];
const HOOK_LINE = 'node "$(dirname "$0")/tamirci-hook.js" commit-msg "$1" || exit 1';

const argv = process.argv.slice(2);
const cmd = argv.find((a) => !a.startsWith('-')) || 'help';
const has = (f) => argv.includes(f);
const valueOf = (f) => { const i = argv.indexOf(f); return i === -1 ? null : argv[i + 1]; };
const exists = (p) => fs.existsSync(p);

function selected() {
  const only = valueOf('--only');
  const ids = only ? only.split(',').map((s) => s.trim()) : null;
  return TARGETS.filter((t) => (ids ? ids.includes(t.id) : has('--all') || exists(path.dirname(t.dir))));
}

function install() {
  const list = selected();
  if (!list.length) {
    console.log('No agent found. Force one with --only cursor, or use --all.');
    process.exit(1);
  }
  for (const t of list) {
    const dest = path.join(t.dir, 'tamirci');
    if (has('--dry-run')) { console.log(`would install  ${t.label.padEnd(22)} ${dest}`); continue; }
    fs.mkdirSync(dest, { recursive: true });
    fs.cpSync(SKILL, dest, { recursive: true });
    console.log(`installed      ${t.label.padEnd(22)} ${dest}`);
  }
  console.log('\nSkill only. Claude Code and Codex get the hooks too with the plugin (see README).');
  console.log('For the commit gate in any agent, run in a repo:  npx tamirci git-hook');
}

function uninstall() {
  let n = 0;
  for (const t of TARGETS) {
    const dest = path.join(t.dir, 'tamirci');
    if (!exists(dest)) continue;
    fs.rmSync(dest, { recursive: true, force: true });
    console.log(`removed        ${t.label.padEnd(22)} ${dest}`);
    n++;
  }
  if (!n) console.log('Not installed anywhere.');
}

function where() {
  for (const t of TARGETS) {
    const state = exists(path.join(t.dir, 'tamirci')) ? 'installed' : exists(path.dirname(t.dir)) ? 'detected' : '-';
    console.log(`${state.padEnd(10)} ${t.id.padEnd(12)} ${t.dir}`);
  }
}

function gitHook() {
  let dir;
  try {
    dir = execFileSync('git', ['rev-parse', '--git-path', 'hooks'], { encoding: 'utf8' }).trim();
  } catch {
    console.log('Not a git repository.');
    process.exit(1);
  }
  const custom = (() => { try { return execFileSync('git', ['config', 'core.hooksPath'], { encoding: 'utf8' }).trim(); } catch { return ''; } })();
  if (custom) dir = custom;
  const file = path.join(dir, 'commit-msg');
  if (exists(file) && !fs.readFileSync(file, 'utf8').includes('tamirci-hook.js')) {
    console.log(`${file} already exists. Add this line to it, then run this command again to copy the script:`);
    console.log(`  ${HOOK_LINE}`);
    fs.copyFileSync(path.join(ROOT, 'hooks', 'tamirci.js'), path.join(dir, 'tamirci-hook.js'));
    process.exit(1);
  }
  fs.mkdirSync(dir, { recursive: true });
  fs.copyFileSync(path.join(ROOT, 'hooks', 'tamirci.js'), path.join(dir, 'tamirci-hook.js'));
  fs.writeFileSync(file, `#!/bin/sh\n# tamirci: hold commits that change user-facing text without a "Word choice" note.\n${HOOK_LINE}\n`, { mode: 0o755 });
  console.log(`installed      commit-msg hook  ${file}`);
}

function help() {
  console.log(`tamirci: simple words, with evidence, for every text your users read

  npx tamirci install [--only claude,codex,antigravity,gemini,cursor,agents] [--all] [--dry-run]
      copy the skill into each agent found (skill only, no hooks)
  npx tamirci git-hook     add the commit gate to this repo as a git commit-msg hook (any agent)
  npx tamirci where        where the skill is installed
  npx tamirci uninstall    remove the skill everywhere

Claude Code and Codex: install the plugin instead, it brings the hooks (see README).`);
}

(({ install, uninstall, where, 'git-hook': gitHook })[cmd] || help)();
