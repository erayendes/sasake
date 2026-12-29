---
name: sasake
argument-hint: "[words|scan|compare|read|voice|help]"
description: Simple words, with evidence, for every text end users read, in every language. Use when writing or editing UI strings (Localizable.xcstrings, strings.xml, .arb, i18n/locales JSON), changelogs and release notes, App Store / Google Play "What's New", descriptions and metadata (fastlane), READMEs and docs/, website copy, notifications, emails, error and permission messages. Also when the user says sasake, "plain language", "simpler words", "copy", "microcopy".
---

# sasake: simple words, with evidence

**Problem:** text written by taste picks words users do not know or do not search for ("platform", "utilize", "leverage"), and sentences that read as machine-written or translated even when every word is common.
**Rule:** for each key word, use the form people use most; write each sentence again from its meaning instead of swapping words; have a reader who never saw the draft read the result; put the evidence in the commit.

## Scope

Any text an end user reads: UI strings, changelogs, What's New, store descriptions and metadata, READMEs, docs/, web pages, notifications, emails, error and permission messages.
Each text type has its own job and its own limits: buttons, errors, empty states, form labels and hints, notifications and onboarding in the UI; name, subtitle, keywords and descriptions in the stores; READMEs, changelogs and docs in the repository.
Out of scope: code, code comments, internal notes.

Check **only the languages written or changed in this task.** A Turkish text runs `--lang tr` and nothing else; other localizations stay untouched unless they change too.

## Commands

When the user types `/sasake` or `/sasake:sasake` with one of these words first, do only that job, show the result and stop. Change no file unless the user asks. With no word, or with any other text, follow the steps below.

- `words "a|b"`: compare the words (step 3) and name the winner. If the user gives one word, add 1-3 common alternatives yourself.
- `scan <file>...`: run `--scan` (step 6) and suggest a rewrite for each marked sentence.
- `compare <old> <new>`: run `--compare` with `--changes` (step 5) and explain each error and warning.
- `read <file or text>`: get one round of the cold read (step 7) and show the findings and the score.
- `voice <sample> <draft>`: run `--voice` ([references/voice.md](references/voice.md)) and say where the draft differs from the sample.
- `help`: list these commands, one line each, in the user's language.

Take the language from the text and pass it as `--lang`. If a file or a word is missing, ask for it.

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
   - `play`: Google Play search hints, with `--play <country>`. Use it for Android store text.
   - `tdk`: whether the TDK dictionary lists the word (Turkish only).
   - `trends`: Google Trends interest over the last 12 months in `--region`, with `--trends` (at most five candidates per set). Google often refuses automated requests; then the column shows `-`.
   - `--suggest <word>` (English) lists related words from Datamuse by frequency, when you need alternatives to compare.
   - `*` winner, `~` close call (zipf gap < 0.3): decide by meaning, then by wiki, sug, store and play hints, then tdk, then trends.
   - A source that fails shows `-`; the others still count. Answers are cached for 30 days. `--offline` uses zipf only and sends nothing. `--region <country>` and `--engines google,bing,...` change where `sug` asks; `--storefront <id>` reaches an App Store country that `--store` does not know.
   - Do not swap a technical or product term ("Face ID", "widget") when the swap changes the meaning.
   - **Real query data outranks every source above.** Before deciding, pull it for each candidate, filtered to queries that contain the word; more impressions wins. Use the first source that is connected, in this order:
     1. The [mowteng](https://mowteng.app) MCP: `gsc_search_analytics` (Google), `bing_search_stats` (Bing), `yandex_search_queries` (Yandex).
     2. Otherwise any connected source with the site's own search queries.
     3. For App Store text, any connected source with the app's own keyword rankings or search terms.
     4. Then the public sources above (`zipf`, `wiki`, `sug`, `store`, `play`, `tdk`, `trends`).
     Write the source next to each line of the Word choice block, for example `(GSC: 1,240 → 3,910 impressions)`.
   - **The project's glossary.** If `.sasake.json` has `glossary`, the word check reads that file (JSON, CSV or TBX, as Lokalise, Crowdin or Tolgee export it). When a candidate is a glossary term, or the winner is a word the glossary says to avoid, it prints a `! glossary:` line under the set. The glossary never picks the winner for you. It warns, and you decide: follow the glossary, or say in the commit why not.
   - **`--volume`** adds monthly search volume. It is optional and paid, and uses the first source with its keys set: DataForSEO (`DATAFORSEO_LOGIN` and `DATAFORSEO_PASSWORD`), Ahrefs (`AHREFS_API_KEY`) or Semrush (`SEMRUSH_API_KEY`). Without keys, the column is not shown and nothing is sent.
   - A client that cannot run hooks or shell commands can reach the same checks through `sasake mcp` (or `uv run check.py --mcp`), a local MCP server with `check_words`, `scan_text`, `compare_texts`, `fix_text` and `explain_pattern`.
4. **Write.** Use the winners. Write each sentence again from its meaning: first say its point in one plain sentence, as you would say it out loud, then write that. Swapping a word for a synonym keeps the sentence's shape, and readers notice the shape. One idea per sentence, in the active voice (name who does it: "your files are uploaded" → "the app uploads your files"). Two old rules from Strunk do most of the rest: **leave out needless words** (cut each word the sentence still means the same without: "in order to" → "to") and **say it in positive form** (say what is, not what is not: "don't forget to save" → "save your changes"; keep a warning negative when it must be: "this can't be undone"). Sections 10 and 11 of the examples files show both.
   - **README, docs, changelog:** put what the reader needs first and say each thing once. [references/structure.md](references/structure.md) has the order and the soft length limits for each kind of text, and what a cut must never lose.
   - **UI text:** follow [references/ui-copy.md](references/ui-copy.md). It has a pattern and a template for buttons, errors, confirmation dialogs, success and progress messages, empty states, forms, notifications and onboarding, the tone and length for each, and the accessibility rules. Before writing, find out where the string appears, the tone and the character limit; ask the user if the project does not say.
   - **Store fields:** follow [references/store.md](references/store.md). It gives each App Store and Google Play field its job and its limit.
   - **Voice.** Use the project's [voice note](references/voice.md) for this language, or make one if the owner asks. Learn only from words the owner wrote. Facts come from the draft.
   - **Wordplay.** Before editing, look for [earlier marks](references/wordplay.md) in the commit history. If the owner's text plays with words, mark each play on words before applying the word choices.
5. **Check that the rewrite keeps the meaning.** When you rewrite text that already exists, save the old and the new version to two files and compare them:
   ```bash
   uv run -q <this skill's folder>/scripts/check.py --compare <old file> <new file> --lang <code>
   ```
   It lists numbers, dates, names, links and code spans that the new text added or dropped. It also flags changes to quotes, negations and modal verbs (can, must, değil, -mAlI). Use `--format json` for tools. **Fix every `error`** (something the new text added that the old one did not say). **Check every `warning`**: keep it only if the change is meant, and say why in the commit body. Run it again after each cold read round that changes the text. Optional: `--readability <old> <new>` scores both files (Flesch for English, Ateşman for Turkish; higher reads easier).
   Add `--changes` to see each sentence before and after the edit and which scan marks disappeared. Fill in the word evidence and cold read findings from the commit message yourself.
6. **Check the sentences.** [references/sentences.md](references/sentences.md) lists the shapes that read as machine-written or translated, and how to fix them. Mark them with:
   ```bash
   uv run -q <this skill's folder>/scripts/check.py --lang <code> --scan <file>...
   ```
   The scan only warns. Rewrite each flagged sentence, or leave it as is if it reads well. The scan uses the file path to find the text type; pass `--kind readme|changelog|store|ui|docs|commit` if the path does not show it. `--kind store` also checks each store field against its limit and marks words repeated between name, subtitle and keywords, and `--kind ui` skips the length and rhythm checks that do not fit short strings. `--format json|github` prints findings for tools and CI, `--strict` exits 1 when anything is marked, `--fix` first repairs `...` and runs of spaces in place, and `--rules <file>` adds a JSON rule list for this run. A weak pattern counts only if the scan flags another match in the same paragraph. At the end of its output, the scan may also warn about the whole file: every sentence about the same length, too many -mektedir endings, a long text or section, or a README with no first step. The rules come from packs (language, text type, and the optional `inclusive`), which `.sasake.json` `packs` turns on or off; `--test-rule` checks each pack against its own examples ([references/packs.md](references/packs.md)). Editors can show the same marks while you type through `sasake lsp` (or `uv run check.py --lsp`). Before writing, read the matching sections of [references/examples-tr.md](references/examples-tr.md) or [references/examples-en.md](references/examples-en.md). They show machine-like and natural examples of words and sentences side by side.
   Check headings and lists by eye. Keep marked wordplay unless a fact is wrong, the meaning is unclear or the line could offend.
7. **Cold read.** Give the final text to a reader that never saw the draft, ideally another model family. It returns each finding with a severity (critical, major, minor) and a rewrite, then a score out of 50 on five axes. Sort each finding into "real problem" or "reader's taste" before you apply it, and check that its rewrite keeps every fact; write the rejected ones with their reason. Run another round with a new reader while a critical finding is left, any axis is under 6/10 or the score is under 35/50, three rounds at most; give it the rejected findings so it does not raise them again. Stop at PASSED; do not chase minor findings. For a README, a guide or a changelog, also ask what it is and what to do first. [references/cold-read.md](references/cold-read.md) has who reads, the exact prompt and the rules for each round. This is the step that catches what no list knows.
   For wordplay, also run the [separate cold read](references/wordplay.md#a-separate-cold-read) in each language.
8. **Each language on its own.** If the owner's text has wordplay and will appear in more than one language, stop for their final read. Before you ask for approval, finish the word check, the scan and both cold reads on the source. Wait for a clear yes in chat to the exact source text before starting another language. Ask again if the source changes. Adapt the wordplay or use a plain sentence.
   After translating, run steps 1-7 again in the target language. Follow the project's own style rules (formal/informal address etc.).
9. **Put the evidence in the commit body:**
   ```
   Word choice (tr):
   - platform → site (zipf 4.34 → 5.19)
   - ne kadara mal olduğu → ne kadar tuttuğu (3.10 → 4.13)
   Word choice (en):
   - utilize → use (3.75 → 5.81)
   - note taking app → notes app (GSC: 1,240 → 3,910 impressions)
   Cold read (tr): codex, 2 rounds, PASSED, 41/50
   Rejected: "Face ID" → "yüz tanıma" (product name)
   Cold read (en): fresh subagent, 1 round, PASSED, 44/50
   ```
   The Cold read line is always `Cold read (<lang>): <reader>, <N> round(s), PASSED|FAILED, <score>/50`, with the score from the last round. A FAILED line holds the commit: fix the text, run another round, or ask the user.
   For wordplay, add the [marks and any source approval](references/wordplay.md#record-the-marks). End your reply with the [summary table](references/wordplay.md#show-the-owner) in the owner's language, always, even when nothing is committed.
   **In the chat, show the final text and the results in one line**, in the user's language: "Checks passed. Cold read: 45/50." If a check failed or was skipped, say so in that line. Keep the evidence block out of the reply, even when nothing is committed yet. Show it only if the user asks.
   The one exception: before an MCP tool sends store text, show the block first, because that text never reaches a commit (see Hooks).

## When to skip the evidence

A typo fix, a link, a version number or any edit with no word choice needs no check and no reader; the commit says `Word choice: none (typo fix)` and `Cold read (<lang>): none (typo fix)`.

## Hooks

The plugin's hooks keep this from being forgotten:
- **Prompt:** a request that mentions a changelog, What's New, README, store text or UI copy brings this skill into context.
- **Edit:** writing a user-facing file (or a store/metadata MCP tool) brings a short reminder.
- **Store write:** before an MCP tool sends store text (metadata, What's New, localizations), Claude Code asks the user to confirm. The question names what the user should see from you first: the Word choice block for that exact text, each field's length against its limit, the `--kind store` scan, and the Cold read line. Show them in your reply before the call. Read-only MCP tools pass with no question.
- **Commit:** `git commit` that changes user-facing files without a `Word choice` (or `Kelime seçimi`) block and a `Cold read` (or `Soğuk okuma`) line is held, and so is one whose Cold read line says FAILED (or KALDI). The refusal lists what is missing or what failed, step by step, with an example line for each. A Cold read line in the old free form (no PASSED or FAILED) still passes for now. Do those steps, add the notes to the commit message (or `Word choice: none (<why>)` and `Cold read: none (<why>)`), and commit again.
- **Other agents:** where the plugin hooks do not run, `npx sasake git-hook` adds the same commit check as a git `commit-msg` hook.
- **Never bypass the gate** with `--no-verify` or by committing outside the hooks. Fix the commit message instead. The server check (`sasake.js ci`, the GitHub Action) runs the same test on every commit in the pull request and fails it.
- **`.sasake.json`** at the repository root can set `lang`, `store`, `packs`, `rules`, `skip` and `glossary`. Files matched by `skip` are not checked; do not add a `skip` entry to get a commit through.
