# sasake

<p align="center"><img src="assets/social-preview.png" alt="sasake: simple words, with evidence" width="720"></p>

**Simple words, with evidence, for every text your users read. In every language.**

[![Yerli üretim](https://img.shields.io/badge/%F0%9F%A4%9D-YERL%C4%B0%20%C3%9CRET%C4%B0M-red)](https://github.com/erayendes) [![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-D97757?logo=claude&logoColor=white)](#install) [![Codex plugin](https://img.shields.io/badge/Codex-plugin-black?logo=openaigym&logoColor=white)](#install) [![Antigravity skill](assets/antigravity-badge.svg)](#install) [![Cursor skill](https://img.shields.io/badge/Cursor-skill-black?logo=cursor&logoColor=white)](#install) [![npm](https://img.shields.io/npm/v/sasake?logo=npm&color=CB3837)](https://www.npmjs.com/package/sasake) [![MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

When a coding agent writes a changelog, a What's New note, a store listing, a README or a UI string, it picks words by feel: "platform", "utilize", "leverage". People do not use those words, and they do not search for them. sasake makes the agent check each key word against real use in that language, use the form people use most, and put the evidence in the commit.

*Sasa ke?* means "Do you understand?" in Belter, the language of The Expanse. The answer should be yes for everything your users read.

## Try it

You need [uv](https://docs.astral.sh/uv/) and Node.js. Compare the words you are choosing between:

```text
$ npx sasake check --lang en "utilize|use"
  utilize                      zipf 3.75  wiki   19922  sug g10 b8
* use                          zipf 5.81  wiki 3665976  sug g10 b8
```

`*` marks the word people use most. Now look for sentences that sound machine-written:

```text
$ npx sasake check --lang en --scan README.md
README.md: contrast: It is not a tool, but a teammate.
README.md: negation list: No setup, no waiting.
2 marked. Rewrite each from its meaning, or keep it if it is right (references/sentences.md).
```

## What your agent does with it

- **Picks words people know.** It compares each key word by how common it is, how Wikipedia uses it today, and what people type into search engines and app stores. This works in any language that has the data.
- **Rewrites stiff sentences.** The scan has its own rules for English and Turkish. The agent rewrites the whole sentence and keeps its meaning, instead of swapping out one word.
- **Keeps it short.** The agent puts what the reader needs first, such as what the project does and how to get started. The scan flags READMEs, sections and changelog entries that are too long. You can change the limits.
- **Keeps the facts.** `--compare` reports an error if a rewrite adds a number, date, name or link that was not in the original. It warns when a quote changes. Add `--changes` to see each sentence before and after.
- **Sounds like you.** Give the agent text you wrote and it keeps a note on your style. `--voice` shows how a draft differs from your own writing. If your text plays with words, the agent waits for your approval before writing versions in other languages, and looks for wordplay that works in each one.
- **Gets a second opinion.** Another agent that never saw the draft reads the final text as a user would, and scores it out of 50.
- **Fits the store.** It checks App Store and Google Play text against the length limit of each field.
- **Shows its work.** The commit says which word won and why. If that evidence is missing, the commit gate stops the commit.

```text
Word choice (en):
- utilize → use (3.75 → 5.81)
Cold read (en): codex, 1 round, PASSED, 44/50
```

In Claude Code, you can also ask sasake to do one job at a time:

| Command | What you get |
|---|---|
| `/sasake:sasake words "utilize\|use"` | The word people use most |
| `/sasake:sasake scan README.md` | Sentences that sound machine-written, with a rewrite for each |
| `/sasake:sasake compare old.md new.md` | What a rewrite changed |
| `/sasake:sasake read README.md` | A cold read with a score out of 50 |
| `/sasake:sasake voice sample.md draft.md` | How a draft differs from your own writing |
| `/sasake:sasake help` | This list |

## Install

| Agent | How |
|---|---|
| Claude Code | `claude plugin marketplace add erayendes/sasake` then `claude plugin install sasake@sasake` |
| Codex | `codex plugin marketplace add erayendes/sasake` then `codex plugin add sasake@sasake`; trust the hooks in `/hooks` |
| Antigravity, Gemini CLI, Cursor and others | `npx sasake install`, then `npx sasake git-hook` in each repo |

sasake also runs in your editor, in any MCP client, in pre-commit and as a GitHub Action. See [Install](docs/install.md).

## Documentation

- [Checking words](docs/words.md): what each number means and where it comes from
- [Checking sentences](docs/sentences.md): the scan, the cold read, comparing two versions, and test results
- [Hooks and the commit gate](docs/commit-gate.md): what a commit message needs
- [Settings](docs/settings.md): `.sasake.json`, rule packs and your project's glossary
- [Working on sasake](dev/README.md): how the code fits together, tests and releases

## Telemetry

sasake sends anonymous usage events to Google Analytics. It never sends your text, the words you check, file paths or repository names. To turn it off, set `SASAKE_TELEMETRY=0`. [What it sends](docs/telemetry.md)

## Türkçe

Bir ajan sürüm notu, mağaza açıklaması, README ya da uygulama metni yazarken kelimeleri çoğu zaman kulağa nasıl geldiklerine göre seçer. sasake, ajanın her önemli kelimeyi o dildeki gerçek kullanımla karşılaştırmasını ve insanların en çok kullandığı biçimi seçmesini sağlar. Kelimenin seçilme nedeni commit'e yazılır.

- Kelimenin ne kadar yaygın olduğuna, Vikipedi'deki kullanımına, arama ve mağaza önerilerine, Türkçede ayrıca TDK sözlüğüne bakar.
- Çeviri gibi duran ya da yapay gelen cümleleri gösterir. Ajan her birini anlamından yola çıkarak baştan yazar.
- Yeni metni eskisiyle karşılaştırır. Metne sayı, tarih ya da ad eklenmişse bunu hata sayar, bir alıntı değişmişse uyarır.
- Kelime oyunlarınızı korur. Siz metni onaylamadan başka dile geçmez, sonra her dilde doğal duran bir karşılık arar.
- Taslağı hiç görmemiş ikinci bir ajan son metni bir kullanıcı gibi okur ve 50 üzerinden puanlar.
- Kanıt eksikse commit durdurulur.

```bash
npx sasake check --lang tr "kullanmak|istifade etmek"
```

Kurulum komutları yukarıdaki [Install](#install) tablosunda. sasake anonim kullanım verisi gönderir; metinlerinizi göndermez. Ayrıntılar ve kapatma yolu: [Telemetri](docs/telemetry.md#türkçe).

Ad, Belter dilindeki "Sasa ke?" ("Anladınız mı?") sorusundan gelir.

## License

MIT © [Eray Endes](https://github.com/erayendes)
