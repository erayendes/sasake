# sasake

<p align="center"><img src="assets/social-preview.png" alt="sasake: simple words, with evidence" width="720"></p>

**Simple words, with evidence, for every text your users read. In every language.**

[![Yerli üretim](https://img.shields.io/badge/%F0%9F%A4%9D-YERL%C4%B0%20%C3%9CRET%C4%B0M-red)](https://github.com/erayendes) [![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-D97757?logo=claude&logoColor=white)](#install) [![Codex plugin](https://img.shields.io/badge/Codex-plugin-black?logo=openaigym&logoColor=white)](#install) [![Antigravity skill](assets/antigravity-badge.svg)](#install) [![Cursor skill](https://img.shields.io/badge/Cursor-skill-black?logo=cursor&logoColor=white)](#install) [![npm](https://img.shields.io/npm/v/sasake?logo=npm&color=CB3837)](https://www.npmjs.com/package/sasake) [![MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

When a coding agent writes a changelog, a What's New note, a store listing, a README or a UI string, it picks words by feel: "platform", "utilize", "leverage". People do not use those words, and they do not search for them. sasake makes the agent check each key word against real use in that language, use the form people use most, and put the evidence in the commit.

*Sasa ke?* means "Do you understand?" in Belter, the language of The Expanse. Every text your users read should pass that question.

## Quick start

You need [uv](https://docs.astral.sh/uv/) and Node.js. Compare two words, then scan a file:

```bash
npx sasake check --lang en "utilize|use"
npx sasake check --lang en --scan README.md
```

To make your coding agent use sasake, see [Install](#install).

## What it does

```text
$ npx sasake check --lang en "utilize|use" "note taking app|notes app" --store us
  utilize                      zipf 3.75  wiki   19922  sug g10 b8   store 6
* use                          zipf 5.81  wiki 3665976  sug g10 b8   store 10

  note taking app              zipf 4.57  wiki      27  sug g10 b8   store 10
~ notes app                    zipf 4.55  wiki      72  sug g10 b8   store 10
  ~ close call: decide by meaning first
```

For each word it shows:

| Column | Source | Shows |
|---|---|---|
| `zipf` | [wordfreq](https://github.com/rspeer/wordfreq) | How common the word is (0-8; +1 ≈ 10x). Broad, but frozen in 2021. |
| `wiki` | Wikipedia API of that language | Today's written use. Catches new words that `zipf` scores 0. |
| `sug` | Autocomplete from the search engines that language uses | What people type into search now. |
| `store` | App Store search hints, with `--store <country>` | What people type into the App Store. |
| `play` | Google Play search hints, with `--play <country>` | What people type into Google Play. |
| `tdk` | TDK's Turkish dictionary, with `--lang tr` | Whether the dictionary lists the word (`yes`, `no` or `-`). |
| `trends` | Google Trends, with `--trends` | Interest over the last 12 months in `--region`, compared within the set only. |
| `volume` | A paid keyword tool, with `--volume` | Monthly search volume. sasake uses the first one you have set up: DataForSEO (`DATAFORSEO_LOGIN` and `DATAFORSEO_PASSWORD`), Ahrefs (`AHREFS_API_KEY`) or Semrush (`SEMRUSH_API_KEY`). |

Engines by language: Google and Bing by default, Yandex for Russian, Kazakh, Belarusian and Turkish, Baidu for Chinese, Naver for Korean, DuckDuckGo when the others fail. `--engines` overrides the list.

`*` marks the winner. `~` marks a close call, where the meaning decides. If the meaning is the same, `wiki` breaks the tie first. Next come `sug`, the App Store and Google Play hints added together, `tdk` and `trends`. If a source fails, its column shows `-` and the others still count. Answers are cached for 30 days in `~/.cache/sasake`.

`--suggest WORD` lists related English words from [Datamuse](https://www.datamuse.com/api/), most common first, when you need candidates to compare:

```bash
npx sasake check --lang en --suggest utilize
```

The commit then includes the evidence:

```text
Word choice (en):
- utilize → use (3.75 → 5.81)
```

## Sentences

A sentence can use common words and still sound machine-written or translated. So the agent starts with what each sentence means and rewrites it instead of just swapping out a word. [references/sentences.md](skills/sasake/references/sentences.md) lists the patterns to look for, and `--scan` flags the ones the script can detect:

```text
$ npx sasake check --lang en --scan README.md
README.md: contrast: It is not a tool, but a teammate.
README.md: negation list: No setup, no waiting.
2 marked. Rewrite each from its meaning, or keep it if it is right (references/sentences.md).
```

The scan only warns. To keep a flagged line in a Markdown file, put `<!-- sasake-ignore-next-line -->` on the line above it. It skips quotations, quote blocks, code and tables. It checks each paragraph as a whole: a weak pattern (Cap in the table) counts only if the scan flags another match in the same paragraph. The scan also checks the whole file. It warns if every sentence is about the same length, or if too many Turkish sentences end in -mektedir or -maktadır. Use `--kind readme|changelog|store|ui|docs` to set the text type. By default, the scan uses the file path to find the type. For UI strings, it skips the long-sentence check and the same-length check. For store text, it skips only the same-length check.

For each mark, the scan shows the line where the paragraph starts. `--format json` prints the results as one JSON object for scripts, and `--format github` prints them as GitHub annotations. The exit code is 0 by default. Add `--strict` to exit with 1 if the scan marks anything. `--fix` replaces `...` with `…` and removes extra spaces in place. It never touches code, tables, JSON keys, dashes or quotes. `--rules FILE` adds your own patterns from a JSON list.

```bash
npx sasake check --lang en --scan README.md --format json
npx sasake check --lang en --scan README.md --format github --strict
```

Before writing, the agent also reviews examples of words and sentences in [Turkish](skills/sasake/references/examples-tr.md) and [English](skills/sasake/references/examples-en.md), with machine-like wording shown alongside natural alternatives.

[references/ui-copy.md](skills/sasake/references/ui-copy.md) shows how to write copy for buttons, error messages, empty states, forms, notifications and onboarding. It includes examples in English and Turkish. [references/store.md](skills/sasake/references/store.md) explains what each App Store and Google Play field is for and lists its limit. For each locale, `--kind store` checks fastlane metadata against the field limits in Apple's App Store Connect Help and Google's Play Console Help. It also flags repeated keywords and keywords already in the app name or subtitle. To keep your own voice, give the agent 2-3 paragraphs you wrote. It keeps a short note on your style ([references/voice.md](skills/sasake/references/voice.md)). The voice profile is off by default and has no effect while it is off.

Lists only catch what someone has seen before. So the last step is a **cold read**. A second agent that hasn't seen the draft, ideally from a different model family, reads only the final text as a user would. It flags every line a native speaker wouldn't write that way and suggests a natural rewrite for each. The reader marks each problem as critical, major or minor and scores the text out of 50. If a critical problem remains or the score is below 35, run another round, up to three rounds in total. Add the result to the commit message on one line, such as `Cold read (en): codex, 2 rounds, PASSED, 41/50`. The commit gate blocks the commit if that line says FAILED. The prompt and rules are in [references/cold-read.md](skills/sasake/references/cold-read.md).

A rewrite must keep the facts. `--compare` checks the rewrite against the original. It reports an error and exits with status 1 if the rewrite adds a fact: a number, date, time, name, link or code span. Two numbers that trade places count as an error too, if the words around them stay the same. If one of those words changed as well, it only warns. Units count as part of a number: KB, MB, GB, TB, mg, g, kg, mm, cm, m, km, miles, ml and liters. It also warns if the rewrite drops a fact, turns a yes into a no, or changes what is possible or required (for example, "can" becomes "must").

```bash
npx sasake check --compare old.md new.md --lang en
```

## Packs

The scan rules live in packs. Each pack covers one language or one text type. Most are on by default. The `inclusive` pack is off until you add it. It marks words such as whitelist or manpower and gives a neutral word for each. Turn packs on and off in `.sasake.json`:

```json
{ "packs": ["inclusive", "-store", "./team-pack.json"] }
```

A name turns a pack on. `-name` turns it off. A path that ends in `.json` adds your own pack. Each pack includes sentences that must be flagged and sentences that must not. `--test-rule` runs them and exits with 1 if one fails:

```bash
npx sasake check --test-rule tr
```

[references/packs.md](skills/sasake/references/packs.md) lists every pack and shows the format for your own.

## In your editor

sasake runs as a language server, so your editor can mark sentences while you type. Start it with `npx sasake lsp`. Each flagged paragraph gets a mark on its first line. Quick fixes clean up spaces and ellipses, and in Markdown they can add the ignore line. The server reads `lang`, `packs` and `skip` from `.sasake.json` and reloads them when the file changes.

For Neovim 0.11 or later, copy [editors/neovim.lua](editors/neovim.lua) into your `init.lua`. It sets up the server with `vim.lsp.config` and `vim.lsp.enable` for Markdown and text files.

For VS Code, install a generic LSP client extension and point it at `npx -y sasake lsp`. sasake has no extension of its own. [editors/vscode.md](editors/vscode.md) has the settings. For Helix, Sublime Text and Emacs, see [editors/other-editors.md](editors/other-editors.md).

## Measured

[evals/](evals/) contains 64 short English and Turkish samples with the flags each should get, plus 54 samples that should pass with no flags. On the 20 held-out samples, the scan now catches all 40 flags the set expects, and every flag it raises is correct. The 1.0.0 rules came from the sources in [sentences.md](skills/sasake/references/sentences.md#sources), but the people who wrote the rules could see these samples, so expect lower recall on new text. It flags none of the 54 samples that should pass, and CI fails if it flags more than 10% of them. We also asked Claude Sonnet and GPT-6.3 Astra to rewrite the held-out samples with and without the skill. Both removed almost every flag either way. In Turkish, both wrote text that was easier to read with the skill. In English, we saw no clear gain. The full numbers, dates and caveats are in [evals/RESULTS.md](evals/RESULTS.md).

`--readability` scores a single file, or compares a rewrite's score with the original's. It uses Flesch Reading Ease for English and Ateşman for Turkish. A higher score means the text is easier to read. The commit gate never requires a readability score.

```bash
npx sasake check --lang tr --readability old.md new.md
```

sasake works well alongside [humanizer](https://github.com/blader/humanizer) and [stop-slop](https://github.com/hardikpandya/stop-slop). They give the model rewrite prompts. sasake checks each key word against real use and adds a scan that can block a commit.

## Your own search data: mowteng

The best evidence is what people type to find *your* site. With the [mowteng](https://mowteng.app) MCP connected, the skill pulls the real queries from Google Search Console, Bing Webmaster Tools and Yandex Webmaster for each word, and they beat every public source. mowteng in turn points the agent to sasake when it writes a page's new title and description.

```bash
claude mcp add --scope user --transport http mowteng https://mowteng.app/mcp
```

## Hooks

Rules in a prompt get lost in long sessions. The hooks keep them in place:

| Hook | When | What |
|---|---|---|
| Prompt | You ask for a changelog, What's New, README, store text, UI copy, a translation | Brings the skill into context |
| Edit | The agent writes a user-facing file, or a store/listing MCP tool | Short reminder with the exact command |
| Store write | An MCP tool is about to send store text: metadata, What's New, localizations | Asks you to confirm, and lists the evidence you should see first |
| Commit | `git commit` changes user-facing files and the message has no `Word choice` block or no `Cold read` line | Holds the commit and lists each missing step, with an example line |

Run `npx sasake check-msg FILE` to test a commit message before you commit. It reads the message from standard input if you give no file. Each `Word choice` block needs at least one line under it, and the `Cold read` line needs a real result: "pending", "TBD", a missing score or a score above 50 does not pass.

A commit that changes no wording, such as a typo fix, a new link or a version bump, passes with `Word choice: none (typo fix)` and `Cold read: none (typo fix)`. Do not skip the gate with `--no-verify`. The GitHub Action below checks every commit again on the server.

Text that an MCP tool sends to App Store Connect, Google Play or a CMS never goes through a commit. So the Store write hook stops before the call and asks you. The question lists what the agent should have shown you for that exact text: the `Word choice` block, each field's length against its limit from [references/store.md](skills/sasake/references/store.md), the `--kind store` scan and the `Cold read` line. Tools that only read pass with no question. In Codex, this hook does not ask yet; the Edit reminder still runs after the call.

## Evidence in the changelog

The `Word choice` lines are already in your commits. [git-cliff](https://git-cliff.org) can copy them into the changelog, under each change. Add this to the `body` template in `cliff.toml` (git-cliff 2.0 or later):

```toml
[changelog]
body = """
{% for group, commits in commits | group_by(attribute="group") %}
### {{ group | upper_first }}
{% for commit in commits %}
- {{ commit.message | split(pat="\n") | first | trim }}
{%- for line in commit.raw_message | split(pat="\n") %}
{%- set l = line | trim %}
{%- if l is starting_with("Word choice") or l is starting_with("Kelime seçimi") or (l is starting_with("- ") and "→" in l) %}
  {{ "  " ~ l }}
{%- endif %}
{%- endfor %}
{%- endfor %}
{% endfor %}
"""
```

Each entry then shows the words that changed and why:

```markdown
- Shorter store text
  Word choice (en):
  - utilize → use (3.75 → 5.81)
```

The template keeps the `Word choice` heading and each line with an arrow. git-cliff removes the spaces at the start of each template line, so the indent is written inside the braces: `{{ "  " ~ l }}`. Edit the `if` line to keep other lines too, such as `Cold read`.

User-facing files: `README*`, `CHANGELOG*`, release notes, What's New, `fastlane/metadata/`, `.xcstrings`, `.strings`, `strings.xml`, `.arb`, `.po`, `.xliff`, `locales/`, `i18n/`, `l10n/`, `docs/**/*.md`.

## Install

| Agent | Skill | Hooks | How |
|---|---|---|---|
| Claude Code | yes | all four | `claude plugin marketplace add erayendes/sasake` then `claude plugin install sasake@sasake` |
| Codex (CLI and app) | yes | all but Store write | `codex plugin marketplace add erayendes/sasake` then `codex plugin add sasake@sasake`; trust the hooks in `/hooks` |
| Antigravity, Gemini CLI, Cursor, any Agent Skills agent | yes | commit gate through git | `npx sasake install`, then `npx sasake git-hook` in each repo |
| Any agent, or a person | - | commit gate | `npx sasake git-hook` in the repo |
| GitHub, on every pull request | - | commit gate and sentence scan | GitHub Action, see below |
| [pre-commit](https://pre-commit.com) | - | commit gate and sentence scan | `.pre-commit-config.yaml`, see below |
| Any MCP client | five tools | commit gate through git | `npx -y sasake mcp`, see below |

`npx sasake git-hook` adds a git `commit-msg` hook, so the commit gate works whoever writes the commit. On `git commit --amend`, this hook checks only newly staged files. `npx sasake where` shows where the skill is installed; `npx sasake uninstall` removes it.

The word check needs [uv](https://docs.astral.sh/uv/). The hooks need Node.js.

### MCP clients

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

### GitHub Action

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

#### Comment on the pull request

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

### pre-commit

```yaml
repos:
  - repo: https://github.com/erayendes/sasake
    rev: v1.0.0
    hooks:
      - id: sasake-scan
      - id: sasake-commit-msg
```

Then run `pre-commit install --hook-type pre-commit --hook-type commit-msg`. `sasake-commit-msg` runs the commit gate. `sasake-scan` marks sentences in staged user-facing files and reports them as warnings. It runs when `lang` is set in `.sasake.json`.

## Project settings: .sasake.json

Put a `.sasake.json` file in the root of your repository. All keys are optional.

```json
{
  "lang": "tr",
  "store": "tr",
  "packs": ["inclusive", "-store"],
  "rules": "sasake-rules.json",
  "skip": ["vendor/**", "docs/legacy/**"]
}
```

- `lang` and `store` are the defaults for `--lang` and `--store`. A flag you pass wins.
- `packs` turns scan packs on and off. See [Packs](#packs).
- `rules` adds your own patterns to `--scan`, as one more project pack. Set it to a file path or to the list of patterns itself. Each rule looks like `{"name": "...", "regex": "...", "lang": "en", "kind": "ban"}`. `kind` is `ban` or `cap`, `lang` can be `any`, and `fix` is optional.
- `skip` lists files that `--scan` and the hooks leave out. The globs are relative to the repository root, and `**` matches any number of folders. The git hook and the GitHub Action print the files they left out.

- `glossary` points to the project's glossary in JSON, CSV or TBX. Lokalise, Crowdin and Tolgee can export glossaries in these formats. Each JSON entry has a `term` and can also have `lang` and an `avoid` list. CSV uses the same column names; separate the words in `avoid` with semicolons. A CSV can also have one column per language, such as `en` and `tr`, with `forbidden` and `casesensitive` columns. If a candidate is a project term, or the winner is in an `avoid` list, sasake prints the project term below the list of candidates. A forbidden term gets a warning. The winner stays the same.

## Stable interface

From 1.0, the command-line flags stay backward compatible through every 1.x release. So does the JSON from `--scan --format json` and the MCP `scan_text` tool, which [schema/scan.json](schema/scan.json) describes. New flags and new fields can come in a 1.x release. Removing a flag or a field needs 2.0. If a flag gets a new name, the old name keeps working and prints a one-line notice.

## Limits

- wordfreq stopped updating in 2024 and its data ends in 2021. `wiki` and `sug` cover what is new.
- The Google and DuckDuckGo autocomplete endpoints and the App Store search hints are public but not official APIs. They can change or rate-limit; sasake waits between calls, retries once, caches, and goes on without a source that fails.
- Google Play search hints come from an unofficial endpoint that can change or rate-limit requests.
- The TDK lookup depends on the TDK website. When it fails, `tdk` shows `-`.
- `--suggest` uses the public Datamuse API, which covers English only.
- The TDK lookup uses `sozluk.gov.tr/gts`, which TDK does not document as a public API.
- Google Trends often refuses automated requests. Then the `trends` column shows `-`. Copilot has no public autocomplete, so sasake does not use it.
- The editor setups were tried in Neovim. The others follow each editor's documented LSP settings.
- Your own search data beats every source here; the skill tells the agent to use it first (see mowteng above).
- `--scan` has its own pattern lists for English and Turkish only. Other languages get the dash, question and long-sentence checks.
- Chinese, Japanese and Korean `zipf` needs extra tokenizers: `uv run --with "wordfreq[cjk]" check.py ...`. Without them `wiki` and `sug` decide.

## Credits

The scan patterns and their sources are listed in [sentences.md](skills/sasake/references/sentences.md#sources). The rest of sasake took ideas, not code, from these projects:

- [commitlint](https://github.com/conventional-changelog/commitlint) (MIT): checking a commit message on its own with `check-msg`
- [Vale](https://github.com/errata-ai/vale) (MIT) and [Harper](https://github.com/elijah-potter/harper) (Apache-2.0): the language server, quick fixes and the ignore comment
- [unsloppify](https://github.com/petems/unsloppify) and [anti-slop-writing](https://github.com/adewale/anti-slop-writing) (MIT): test cases for the scan
- [datamuse-mcp](https://github.com/lacausecrypto/datamuse-mcp), [mcp-appstore](https://github.com/appreply-co/mcp-appstore) and [mcp-gsc](https://github.com/AminForou/mcp-gsc) (MIT): what word and store data an agent needs
- readability-mcp, google-trends-mcp and mcp-turkce (MIT): readability scores, Trends requests and Turkish text handling
- [git-cliff](https://github.com/orhun/git-cliff) (MIT or Apache-2.0): the changelog template
- The public documentation of DataForSEO, Ahrefs, Semrush, Lokalise, Crowdin and Tolgee: the volume sources and glossary formats

## Telemetry

sasake sends anonymous usage events to Google Analytics (GA4) when a hook triggers, `check.py` runs, or `npx sasake install` finishes. Each event includes a random client ID, plugin version, release channel, and operating system. It also includes fixed parameters such as the language code or file category.

sasake never sends prompts, file paths, file contents, checked words, commit messages, repository names, or personal data.

Telemetry is off in CI, in test runs, and when running from a git checkout. To turn it off anywhere, set `SASAKE_TELEMETRY=0` or `DO_NOT_TRACK=1`.

## Türkçe

Ajan, son kullanıcının okuduğu her metinde, dil ne olursa olsun, insanların gerçekten kullandığı ve aradığı kelimeyi seçer. Bu seçimi neye dayandırdığını commit'e yazar. Ajan, sürüm notlarında, What's New bölümünde, mağaza açıklamasında, README'de ve uygulama metinlerinde geçen her önemli kelimeyi önce o dilde inceler. Kelimenin ne kadar sık kullanıldığına, Wikipedia'daki güncel kullanımına, arama önerilerine ve App Store önerilerine bakar. Sonra en yaygın biçimi kullanır. Kelimeler yaygın olsa bile cümle kulağa çeviri gibi gelebilir. Bu yüzden ajan kelimeyi eş anlamlısıyla değiştirmek yerine cümleyi aynı anlamı koruyarak baştan yazar. `--scan` kulağa yapay gelen cümle yapılarını gösterir ve yalnızca uyarır. Son adımda taslağı hiç görmemiş ikinci bir ajan metni bir kullanıcı gibi okur. Türkçede kulağa yapay gelen her satırı, doğal bir karşılığıyla birlikte gösterir. Hook'lar ajanı uyarır. Kullanıcıya yönelik bir dosyayı değiştiren commit'te `Kelime seçimi` bloğu ya da `Soğuk okuma` satırı yoksa commit durdurulur.

Ad, Belter dilindeki "Sasa ke?" ("Anladınız mı?") sorusundan gelir.

### Telemetri

sasake; bir hook tetiklendiğinde, `check.py` çalıştırıldığında ya da `npx sasake install` tamamlandığında Google Analytics (GA4) servisine anonim kullanım istatistikleri gönderir. Her olayda rastgele bir istemci kimliği, eklenti sürümü, yayın kanalı ve işletim sistemi yer alır. Dil kodu ya da dosya türü gibi sabit parametreler de eklenir.

İstemler, dosya yolları, dosya içerikleri, denetlenen kelimeler, commit mesajları, depo adları ve kişisel veriler hiçbir zaman gönderilmez.

CI ortamlarında, testlerde ve git deposundan doğrudan çalıştırıldığında telemetri kapalıdır. Kapatmak için `SASAKE_TELEMETRY=0` ya da `DO_NOT_TRACK=1` ortam değişkenini ayarlayabilirsiniz.

## License

MIT © [Eray Endes](https://github.com/erayendes)
