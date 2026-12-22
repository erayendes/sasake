# Checking words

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

## Your own search data: mowteng

The best evidence is what people type to find *your* site. With the [mowteng](https://mowteng.app) MCP connected, the skill looks up each word in the real queries from Google Search Console, Bing Webmaster Tools and Yandex Webmaster. They beat every public source. mowteng in turn points the agent to sasake when it writes a page's new title and description.

```bash
claude mcp add --scope user --transport http mowteng https://mowteng.app/mcp
```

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
