# Documentation

| Page | What it covers |
|---|---|
| [Install](install.md) | Agents, editors, MCP clients, the GitHub Action and pre-commit |
| [Checking words](words.md) | What each column means, where the numbers come from, and their limits |
| [Checking sentences](sentences.md) | The scan, fixes, your voice and wordplay, the cold read, comparing two versions, and test results |
| [Hooks and the commit gate](commit-gate.md) | What each hook does, what a commit message needs, and how to copy the evidence into a changelog |
| [Settings](settings.md) | `.sasake.json`, rule packs, your project's glossary, and what stays the same through 1.x |
| [Telemetry](telemetry.md) | What sasake sends, what it never sends, and how to turn it off |

The guides the agent reads are in [skills/sasake/references](../skills/sasake/references). To work on sasake itself, see [dev/](../dev/README.md).

## Credits

The scan patterns and their sources are listed in [sentences.md](../skills/sasake/references/sentences.md#sources). The rest of sasake took ideas, not code, from these projects:

- [commitlint](https://github.com/conventional-changelog/commitlint) (MIT): checking a commit message on its own with `check-msg`
- [Vale](https://github.com/errata-ai/vale) (MIT) and [Harper](https://github.com/elijah-potter/harper) (Apache-2.0): the language server, quick fixes and the ignore comment
- [unsloppify](https://github.com/petems/unsloppify) and [anti-slop-writing](https://github.com/adewale/anti-slop-writing) (MIT): test cases for the scan
- [datamuse-mcp](https://github.com/lacausecrypto/datamuse-mcp), [mcp-appstore](https://github.com/appreply-co/mcp-appstore) and [mcp-gsc](https://github.com/AminForou/mcp-gsc) (MIT): what word and store data an agent needs
- readability-mcp, google-trends-mcp and mcp-turkce (MIT): readability scores, Trends requests and Turkish text handling
- [git-cliff](https://github.com/orhun/git-cliff) (MIT or Apache-2.0): the changelog template
- The public documentation of DataForSEO, Ahrefs, Semrush, Lokalise, Crowdin and Tolgee: the volume sources and glossary formats
