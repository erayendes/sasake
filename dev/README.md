# Developer docs

| Doc | Read it when |
|---|---|
| [ARCHITECTURE](ARCHITECTURE.md) | You want to know which file does what |
| [DEVELOPMENT](DEVELOPMENT.md) | You set up the repo, run the tests, change a rule or commit |
| [RELEASE](RELEASE.md) | You publish a new version |
| [ANALYTICS](ANALYTICS.md) | You change telemetry events, parameters, or the rules that turn telemetry off |
| [CONTRIBUTING](../.github/CONTRIBUTING.md) | You want to open an issue or a PR |
| [evals/](../evals/README.md) | You measure how well the scan or the skill works |

For help using sasake, see [docs/](../docs/README.md). Open work lives in GitHub Issues, not in a TODO file.

## Folders

| Folder | What goes in it |
|---|---|
| `docs/` | Docs for the people who use sasake |
| `dev/` | Docs for the people who work on it |
| `assets/` | Icons and images the project uses |
| `tools/` | Code that makes images, icons and videos (large files it makes go to `notes/`) |

Three folders exist only on your computer and never go into git:

- `notes/`: private notes, design and marketing files, reports
- `temp/`: temporary files, safe to delete at any time
- `worktrees/`: git worktrees, one folder per branch (`git worktree add worktrees/<branch>`)

Code never reads a file from `notes/` or `temp/`.
