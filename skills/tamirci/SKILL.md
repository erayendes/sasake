---
name: tamirci
description: Simple words, with evidence, for every text end users read, in every language. Use when writing or editing UI strings (Localizable.xcstrings, strings.xml, .arb, i18n/locales JSON), changelogs and release notes, App Store / Google Play "What's New", descriptions and metadata (fastlane), READMEs and docs/, website copy, notifications, emails, error and permission messages. Also when the user says tamirci, "plain language", "simpler words", "copy", "microcopy".
---

# tamirci: simple words, with evidence

**Problem:** text written by taste picks words users do not know or do not search for ("platform", "utilize", "leverage").
**Rule:** for each key word, use the form people use most; write short, simple sentences; put the evidence in the commit.

## Scope

Any text an end user reads: UI strings, changelogs, What's New, store descriptions and metadata, READMEs, docs/, web pages, notifications, emails, error and permission messages.
Out of scope: code, code comments, internal notes.

Check **only the languages written or changed in this task.** A Turkish text runs `--lang tr` and nothing else; other localizations stay untouched unless they change too.

## Steps

1. **List the key words.** The nouns, verbs and phrases that carry the meaning: feature names, actions, the product type. Skip function words and proper names.
2. **Write 1-3 common alternatives for each.** Shorter, everyday, searched-for forms ("platform|site", "utilize|use", "note taking app|notes app").
3. **Collect evidence, in that language:**
   ```bash
   uv run -q <this skill's folder>/scripts/check.py --lang <code> "a|b" "c|d"
   ```
   The hook reminders give the full path. Needs [uv](https://docs.astral.sh/uv/); it fetches `wordfreq` into its own cache on first run.
   Add `--store <country>` for App Store text (title, subtitle, keywords, description, What's New).
   - `zipf`: word frequency, 0-8; +1 ≈ 10x more common. Broad, but frozen in 2021.
   - `wiki`: hits in today's Wikipedia of that language. Use it for new terms that zipf scores 0.
   - `sug`: search autocomplete from the engines that language uses (Google and Bing by default; Yandex for Russian, Turkish and nearby; Baidu for Chinese; Naver for Korean; DuckDuckGo as fallback). Shows what people type now.
   - `store`: App Store search hints in that country.
   - `*` winner, `~` close call (zipf gap < 0.3): decide by meaning, then by wiki and sug.
   - A source that fails shows `-`; the others still count. Answers are cached for 30 days.
   - Do not swap a technical or product term ("Face ID", "widget") when the swap changes the meaning.
   - **The site's own search queries outrank every source above.** If the [mowteng](https://mowteng.app) MCP is connected, pull them for each candidate before deciding: `gsc_search_analytics` (Google), `bing_search_stats` (Bing), `yandex_search_queries` (Yandex), filtered to queries that contain the word; more impressions wins. The same goes for App Store Connect search terms or any other real query data the project has.
4. **Write.** Use the winners. One idea per sentence. Active, direct verbs instead of indirect phrases ("allows you to" → "you can").
5. **Each language on its own.** Never translate and stop: after translating, run steps 1-4 again in the target language. Follow the project's own style rules (formal/informal address etc.).
6. **Put the evidence in the commit body:**
   ```
   Word choice (tr):
   - platform → site (zipf 4.34 → 5.19)
   - ne kadara mal olduğu → ne kadar tuttuğu (3.10 → 4.13)
   Word choice (en):
   - utilize → use (3.75 → 5.81)
   - note taking app → notes app (GSC: 1,240 → 3,910 impressions)
   ```
   When nothing is committed (text written straight to App Store Connect or a CMS), give the same block to the user.

## When to skip the evidence

A typo fix, a link, a version number or any edit with no word choice needs no check; the commit says `Word choice: none (typo fix)`.

## Hooks

The plugin's hooks keep this from being forgotten:
- **Prompt:** a request that mentions a changelog, What's New, README, store text or UI copy brings this skill into context.
- **Edit:** writing a user-facing file (or a store/metadata MCP tool) brings a short reminder.
- **Commit:** `git commit` that changes user-facing files without a `Word choice` (or `Kelime seçimi`) block is held, with the reason; add the block, or `Word choice: none (<why>)`, and commit again.
