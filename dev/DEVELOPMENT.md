# Development

## Set up

You need Node.js 18 or later and [uv](https://docs.astral.sh/uv/). There is nothing to install or build.

```bash
git clone https://github.com/erayendes/sasake.git
cd sasake
node cli/sasake.js check --lang en "utilize|use"
```

Telemetry is off when you run from a clone.

## Test

```bash
npm test
npm run test:py
node cli/sasake.js check --test-rule
```

- `npm test` covers the hooks, the CLI and the GitHub Action. One test needs [git-cliff](https://git-cliff.org) and is skipped without it.
- `npm run test:py` covers `check.py`, the packs, the MCP server and the language server.
- `--test-rule` runs every rule against its own example sentences.

CI runs both suites on Linux, macOS and Windows for each pull request and each push to `main`. A pull request also goes through sasake's own commit gate.

## Change a rule

1. Find the pack in `skills/sasake/packs/`. [packs.md](../skills/sasake/references/packs.md) shows the format.
2. Add sentences the rule must flag and sentences it must leave alone, then change the rule.
3. Run `node cli/sasake.js check --test-rule <pack>`.
4. Run the evals to see whether the change raises false alarms. [evals/README.md](../evals/README.md) has the commands.

For any other bug, write the test that fails first, then the fix.

## Commit

- A commit that changes user-facing text (the README, the changelog, `docs/`) needs a `Word choice` block and a `Cold read` line. [Hooks and the commit gate](../docs/commit-gate.md) explains both.
- Test the message first: `node cli/sasake.js check-msg FILE`.
- `main` takes changes only through a pull request. `Check (ubuntu-latest)` must pass, and GitHub squashes the commits.
