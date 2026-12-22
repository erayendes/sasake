# Install

| Agent | Skill | Hooks | How |
|---|---|---|---|
| Claude Code | yes | all four | `claude plugin marketplace add erayendes/sasake` then `claude plugin install sasake@sasake` |
| Codex (CLI and app) | yes | all but Store write | `codex plugin marketplace add erayendes/sasake` then `codex plugin add sasake@sasake`; trust the hooks in `/hooks` |
| Antigravity, Gemini CLI, Cursor, any Agent Skills agent | yes | commit gate through git | `npx sasake install`, then `npx sasake git-hook` in each repo |
| Any agent, or a person | - | commit gate | `npx sasake git-hook` in the repo |
| GitHub, on every pull request | - | commit gate and sentence scan | [GitHub Action](#github-action) |
| [pre-commit](https://pre-commit.com) | - | commit gate and sentence scan | [`.pre-commit-config.yaml`](#pre-commit) |
| Any MCP client | five tools | commit gate through git | [`npx -y sasake mcp`](#mcp-clients) |

`npx sasake git-hook` adds a git `commit-msg` hook, so the commit gate works whoever writes the commit. `npx sasake where` shows where the skill is installed; `npx sasake uninstall` removes it.

The word check needs [uv](https://docs.astral.sh/uv/). The hooks need Node.js.

## Editors

sasake runs as a language server, so your editor can mark sentences while you type. Start it with `npx sasake lsp`. Each flagged paragraph gets a mark on its first line. Quick fixes clean up spaces and ellipses, and in Markdown they can add the ignore line. The server reads `lang`, `packs` and `skip` from `.sasake.json` and reloads them when the file changes.

For Neovim 0.11 or later, copy [editors/neovim.lua](../editors/neovim.lua) into your `init.lua`. It sets up the server with `vim.lsp.config` and `vim.lsp.enable` for Markdown and text files.

For VS Code, install a generic LSP client extension and point it at `npx -y sasake lsp`. sasake has no extension of its own. [editors/vscode.md](../editors/vscode.md) has the settings. For Helix, Sublime Text and Emacs, see [editors/other-editors.md](../editors/other-editors.md).

## MCP clients

Clients that cannot run hooks can still run the same checks through MCP tools over stdio. They need Node.js and uv.

For Claude Code:

```bash
claude mcp add --scope user sasake -- npx -y sasake mcp
```

For other clients, add this server to the MCP configuration:

```json
{
  "mcpServers": {
    "sasake": {
      "command": "npx",
      "args": ["-y", "sasake", "mcp"]
    }
  }
}
```

- `check_words` compares candidate words using the same sources as the CLI.
- `scan_text` flags sentence shapes and stock phrases. For store text, add `field` (such as `subtitle`) to check the length limit too.
- `compare_texts` checks a rewrite for added or dropped facts, negation and modal verbs.
- `explain_pattern` shows the row for a pattern in `references/sentences.md`, including the fix.
- `fix_text` returns the text with the same space and ellipsis fixes as `--fix`. It writes no files.

The commit gate still runs in git, and a second agent still does the cold read.

## GitHub Action

The Action runs the commit gate on the server. It checks every commit in the pull request except merge commits. `--no-verify` does not skip this check. It also scans the changed user-facing files and marks sentences on the lines where they appear.

```yaml
on: pull_request
jobs:
  sasake:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
        with: { fetch-depth: 0 }
      - uses: erayendes/sasake@v1.0.0
```

Keep `fetch-depth: 0`. The gate needs every commit in the pull request, and a shallow checkout has only the last one. The scan reports warnings. Add `with: { strict: 'true' }` to the sasake step to make those warnings fail the job. With `strict`, the job also fails if the scan cannot run, for example when `lang` is missing from `.sasake.json`. GitHub's own `setup-node` is the only action it uses, and it installs uv with pip.

### Comment on the pull request

Set `comment: 'true'` to get a single comment on the pull request. The comment lists each commit that is missing a `Word choice` block or a `Cold read` line and explains how to fix it. On the next push, sasake looks for the hidden `<!-- sasake -->` line to find and update the comment, so it never adds a second one. When all commits pass, sasake updates the existing comment to say so. If there is no comment yet, sasake skips posting one.

```yaml
on: pull_request
permissions:
  contents: read
  pull-requests: write
jobs:
  sasake:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
        with: { fetch-depth: 0 }
      - uses: erayendes/sasake@v1.0.0
        with: { comment: 'true' }
```

The job needs `pull-requests: write` to post the comment. It uses its `GITHUB_TOKEN` unless you pass another token with `token:`. If the job has no token, or only a read-only token, as on pull requests from forks, it prints a notice and continues. The comment has no effect on whether the job passes or fails.

## pre-commit

```yaml
repos:
  - repo: https://github.com/erayendes/sasake
    rev: v1.0.0
    hooks:
      - id: sasake-scan
      - id: sasake-commit-msg
```

Then run `pre-commit install --hook-type pre-commit --hook-type commit-msg`. `sasake-commit-msg` runs the commit gate. `sasake-scan` marks sentences in staged user-facing files and reports them as warnings. It runs when `lang` is set in `.sasake.json`.
