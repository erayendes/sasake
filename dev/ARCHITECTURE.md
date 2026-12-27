# Architecture

sasake has two programs and one skill. The hooks and the CLI run on Node.js with no packages. The checks run on Python through [uv](https://docs.astral.sh/uv/), which installs what `check.py` needs.

| Path | Role |
|---|---|
| `skills/sasake/SKILL.md` | The steps the agent follows. It points to `references/` for detail. |
| `skills/sasake/references/` | Guides and examples the agent reads: sentences, structure and length, UI copy, store fields, cold read, voice, packs |
| `skills/sasake/scripts/check.py` | Every check: the word table, `--scan`, `--fix`, `--compare` (add `--changes` for sentence pairs), `--readability`, `--voice`, `--test-rule`, plus the MCP server (`--mcp`) and the language server (`--lsp`) |
| `skills/sasake/packs/` | The scan rules, one file per language or text type, each with its own examples |
| `hooks/sasake.js` | The agent hooks, the git `commit-msg` hook, the GitHub Action's gate and the pre-commit scan |
| `hooks/hooks.json` | Tells Claude Code and Codex when to call `hooks/sasake.js` |
| `hooks/telemetry.js` | Sends usage events. See [ANALYTICS](ANALYTICS.md). |
| `cli/sasake.js` | The `npx sasake` command: installs the skill, and passes `check`, `mcp` and `lsp` on to `check.py` |
| `action.yml` | The GitHub Action |
| `.pre-commit-hooks.yaml` | The two pre-commit hooks |
| `.claude-plugin/`, `.codex-plugin/`, `.agents/` | Plugin and marketplace manifests |
| `schema/scan.json` | The shape of the `--format json` output |
| `editors/` | Editor setups for the language server |
| `evals/` | Labelled texts and the scripts that measure how well the scan and the skill work |

## Hook modes

`hooks/sasake.js` reads the hook's JSON from standard input and writes JSON back.

| Mode | Called by | Does |
|---|---|---|
| `prompt` | `UserPromptSubmit` | Reminds the agent of the skill when the request is about user-facing text |
| `edit` | `PostToolUse` | Reminds the agent after it changes a user-facing file |
| `commit` | `PreToolUse` on the shell | Denies a `git commit` whose message lacks the evidence |
| `mcp-write` | `PreToolUse` on MCP tools | Asks before store text is sent |
| `commit-msg FILE` | git | The same gate for any commit, whoever makes it |
| `ci [BASE] [HEAD]` | the GitHub Action | The same gate for every commit in a pull request, and the scan |
| `scan FILE...` | pre-commit | Scans the staged user-facing files |

`npx sasake git-hook` copies `hooks/sasake.js` and `hooks/telemetry.js` into `.git/hooks`. The copy has no `check.py` beside it, so its messages point to `npx sasake check`.

## Word sources

`check.py` caches results from the web for 30 days in `~/.cache/sasake`. A source that fails shows `-`, and the others still count. `--offline` skips the web and uses `zipf` alone.
