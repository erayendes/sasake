# tamirci

<p align="center"><img src="assets/tamirci.png" alt="A villager hammers a new plank onto a wooden sign and thinks: hallederim" width="720"></p>

**Simple words, with evidence, for every text your users read. In every language.**

[![Yerli üretim](https://img.shields.io/badge/%F0%9F%A4%9D-YERL%C4%B0%20%C3%9CRET%C4%B0M-red)](https://github.com/erayendes) [![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-D97757?logo=claude&logoColor=white)](#install) [![Codex plugin](https://img.shields.io/badge/Codex-plugin-black?logo=openaigym&logoColor=white)](#install) [![Antigravity skill](assets/antigravity-badge.svg)](#install) [![Cursor skill](https://img.shields.io/badge/Cursor-skill-black?logo=cursor&logoColor=white)](#install) [![npm](https://img.shields.io/npm/v/tamirci?logo=npm&color=CB3837)](https://www.npmjs.com/package/tamirci) [![MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

When a coding agent writes a changelog, a What's New note, a store listing, a README or a UI string, it picks words by feel: "platform", "utilize", "leverage". People do not use those words, and they do not search for them. tamirci makes the agent check each key word against real use in that language, use the form people use most, and put the evidence in the commit.

*Tamirci* is Turkish for "fixer": the villager who fixes buildings. This one fixes words.

## What it does

```text
$ uv run check.py --lang en "utilize|use" "note taking app|notes app" --store us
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

Engines by language: Google and Bing by default, Yandex for Russian, Kazakh, Belarusian and Turkish, Baidu for Chinese, Naver for Korean, DuckDuckGo when the others fail. `--engines` overrides the list.

`*` marks the winner. `~` marks a close call: then the meaning decides. A source that fails shows `-` and the others still count. Answers are cached for 30 days in `~/.cache/tamirci`.

The commit then includes the evidence:

```text
Word choice (en):
- utilize → use (3.75 → 5.81)
```

## Your own search data: mowteng

The best evidence is what people type to find *your* site. With the [mowteng](https://mowteng.app) MCP connected, the skill pulls the real queries from Google Search Console, Bing Webmaster Tools and Yandex Webmaster for each word, and they beat every public source. mowteng in turn uses tamirci when it drafts a page's new title and description.

```bash
claude mcp add --scope user --transport http mowteng https://mowteng.app/mcp
```

## Hooks

Rules in a prompt get lost in long sessions. The hooks keep them in place:

| Hook | When | What |
|---|---|---|
| Prompt | You ask for a changelog, What's New, README, store text, UI copy, a translation | Brings the skill into context |
| Edit | The agent writes a user-facing file, or a store/listing MCP tool | Short reminder with the exact command |
| Commit | `git commit` changes user-facing files and the message has no `Word choice` block | Holds the commit and says why |

A commit with no word choice in it (a typo, a link, a version number) passes with `Word choice: none (typo fix)`.

User-facing files: `README*`, `CHANGELOG*`, release notes, What's New, `fastlane/metadata/`, `.xcstrings`, `.strings`, `strings.xml`, `.arb`, `.po`, `.xliff`, `locales/`, `i18n/`, `l10n/`, `docs/**/*.md`.

## Install

| Agent | Skill | Hooks | How |
|---|---|---|---|
| Claude Code | yes | all three | `claude plugin marketplace add erayendes/tamirci` then `claude plugin install tamirci@tamirci` |
| Codex (CLI and app) | yes | all three | `codex plugin marketplace add erayendes/tamirci` then `codex plugin add tamirci@tamirci`; trust the hooks in `/hooks` |
| Antigravity, Gemini CLI, Cursor, any Agent Skills agent | yes | commit gate through git | `npx tamirci install`, then `npx tamirci git-hook` in each repo |
| Any agent, or a person | - | commit gate | `npx tamirci git-hook` in the repo |

`npx tamirci git-hook` adds a git `commit-msg` hook, so the commit gate works whoever writes the commit. `npx tamirci where` shows where the skill is installed; `npx tamirci uninstall` removes it.

The word check needs [uv](https://docs.astral.sh/uv/). The hooks need Node.js.

## Limits

- wordfreq stopped updating in 2024 and its data ends in 2021. `wiki` and `sug` cover what is new.
- The Google and DuckDuckGo autocomplete endpoints and the App Store search hints are public but not official APIs. They can change or rate-limit; tamirci waits between calls, retries once, caches, and goes on without a source that fails.
- Your own search data beats every source here; the skill tells the agent to use it first (see mowteng above).
- Chinese, Japanese and Korean `zipf` needs extra tokenizers: `uv run --with "wordfreq[cjk]" check.py ...`. Without them `wiki` and `sug` decide.

## Türkçe

Son kullanıcının okuduğu her metinde, her dilde, ajan insanların gerçekten kullandığı ve aradığı kelimeyi seçer ve kanıtını commit'e yazar. Sürüm notları, What's New, mağaza açıklaması, README ve uygulama metinlerinde ajan önce her önemli kelimeyi o dilde kontrol eder: kelime sıklığı, güncel Wikipedia, arama önerileri, App Store önerileri. Sonra en yaygın biçimi kullanır. Hook'lar ajanı uyarır. Kullanıcıya dönük bir dosyayı değiştiren commit'te `Kelime seçimi` bloğu yoksa commit durdurulur.

## License

MIT © [Eray Endes](https://github.com/erayendes)
