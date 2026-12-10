# Developer docs

| Doc | Read it when |
|---|---|
| [README](../README.md) | You want to install it, or see how the hooks work |
| [CONTRIBUTING](../.github/CONTRIBUTING.md) | You want to open an issue or a PR |
| [ANALYTICS](ANALYTICS.md) | You change telemetry events, parameters, or off rules |
| [test/](../test/) | You change a hook: `node --test` |

Open work lives in GitHub Issues, not in a TODO file.

## Folders

| Folder | What goes in it | In git |
|---|---|---|
| `dev/` | Developer docs: architecture, setup, releases, QA notes | yes |
| `docs/` | Public docs | yes |
| `assets/` | Content the app uses: icons, images, data | yes |
| `tools/` | Code that makes images, icons and videos (large files it makes go to `notes/`) | yes |
| `notes/` | Private notes, design, store and marketing files, reports | no |
| `temp/` | Temporary files, safe to delete | no |
| `worktrees/` | Git worktrees: `worktrees/<branch>` | no |

Each folder has a README that says what goes in it. Code never reads a file from `notes/` or `temp/`.
