# Changelog

## 1.2.0

- To pass a cold read, a text now needs at least 6 out of 10 on each of the five criteria and 35 out of 50 in total. Before, a text could pass with one very low score if the others were high.
- If the reader gives a score below 6, it also points to at least one line that explains the score.

## 1.1.0

Every flag, every `.sasake.json` key and the `--format json` output from 1.0.0 still work.

### New

- In Claude Code, `/sasake:sasake` can run one job at a time: `words`, `scan`, `compare`, `read` or `voice`. Type `help` to see what each one does.
- `--compare OLD NEW --changes` shows each changed sentence before and after, along with the problems the scan no longer flags.
- `--voice SAMPLE DRAFT` compares a draft with your own writing: sentence length, punctuation and how often "I", "we" and "you" appear in each text. It sends nothing.
- The scan flags a README over 900 words, a section over 300 and a changelog entry over 40. Change these limits with `limits` in `.sasake.json`, or set one to `0` to turn it off.
- The scan also flags a README that does not say how to start, and a release note about the code instead of what changed for users.
- If your text contains wordplay, the agent waits for your approval before it writes the text in other languages. Then it looks for wordplay that works in each language.
- If your agent keeps a note on your writing style, it now records how you use headings and lists and how much you explain. The agent learns from text you write or edit yourself, unless you add `Learning: off` to the note.

### Better checks

- The scan flags what AI tools and pasted text leave behind: citation codes, ChatGPT tracking links, unfilled placeholders and invisible characters.
- It flags more stock phrases, such as "We're excited to announce" and "duyurmaktan heyecan duyuyoruz", and split lists such as "No ads. No tracking."
- It flags READMEs and guides that explain what a feature replaced, and long ones where sections repeat each other.
- `--compare` reports an error when a rewrite reverses a limit, changes a unit or swaps two roles. It warns about a changed quote, a changed or missing condition, and added praise.
- For a README, a guide or a changelog, the cold reader also says what the text is about and what to do first.
- The agent shows you the text and one line of results. The evidence behind its word choices goes in the commit message.

### Fixed

- `--compare` no longer reports "I'll", "I'm", "I've" and "I'd" as new names.
- `--fix` no longer changes code or text inside quotes when a list or a code block has an unmatched backtick or quotation mark.
- The commit gate now checks commits it used to miss, such as those made with `git commit --fixup` or by running `git commit` through `timeout` or `sudo`.
- The commit gate accepts a `Word choice` block that starts after an empty line.

### Before you update

- The scan has more rules, so a CI job that uses `--strict` or `strict: 'true'` can fail on text that passed in 1.0.0. Rewrite the text, or turn off a pack or a limit in `.sasake.json`.
- `--compare` can also exit with status 1 on a rewrite that passed before, because it now detects more changes to the facts.

## 1.0.0

From this release on, flags and the `--format json` output stay backward compatible through 1.x. Removing a flag needs 2.0.

- Scan rules now live in packs: `any`, `en`, `tr`, `docs`, `ui`, `store` and `inclusive`. Turn them on or off with `packs` in `.sasake.json` (`"inclusive"`, `"-store"`, `"./team-pack.json"`). `references/packs.md` lists every pack and the format for your own.
- `--test-rule [PACK[:LABEL]]` runs each rule against its example sentences and exits with 1 when one fails.
- The new `inclusive` pack is off by default. It flags English and Turkish words that leave people out or assume a gender, such as whitelist, manpower, bayanlar and özürlü, and suggests a neutral word for each.
- The new `store` pack flags ranking claims such as "#1" or "best app" in store text, and a price or "free" in the name or subtitle.
- `npx sasake lsp` shows scan flags in your editor. `editors/neovim.lua` sets it up for Neovim 0.11 or later, and `editors/vscode.md` explains how to use it with a generic LSP client in VS Code.
- `schema/scan.json` describes the `--format json` output, and the tests check real output against it.
- `npx sasake check` runs the word check and the scan without a path to `check.py`. `npx sasake check-msg` tests a commit message before you commit.
- The commit gate is stricter. A `Word choice` block with nothing under it fails, and so does a `Cold read` line that says "pending" or "TBD", has no score after "PASSED", or gives a score below 35 or above 50. If git cannot list the changed files, the gate stops the commit and says so. It also checks the files in `git commit --amend` and `git commit FILE`. When the skill is not installed, the gate's message points to `npx sasake check`.
- With `strict`, the GitHub Action fails when the scan cannot run, for example when `lang` is missing.
- The packs check more patterns, from stop-slop, humanizer, write-good, proselint, yontu, turkish-anti-ai-skill and turkish-humanizer. Examples are "doesn't just", "Oops! Something went wrong", "kalmadık", an unnamed "Araştırmalar", wrong suffixes after an apostrophe and English punctuation in Turkish.
- `--kind ui` flags an error message that is only a code, such as "Error 403". `--kind store` flags a description that opens with "Welcome to", and "app" or "free" as a term of its own in the keywords field.
- `references/store.md` names the official page behind each field limit. `references/ui-copy.md` adds tone and length targets and three kinds of empty state. In a cold read, findings you rejected in one round do not come back in the next.
- A long list sentence is no longer flagged on its own unless it reaches one and a half times the word limit.
- `--trends` adds Google Trends interest for `--region`. `--volume` can use Ahrefs or Semrush as well as DataForSEO.
- A glossary CSV can have one column per language, with `forbidden` and `casesensitive` columns. TBX 3 files work too.
- `--compare` now checks times, units and large numbers, and reports an error when two numbers trade places. It reads 9:00 pm and 21:00 as the same time, and 5 miles and 5 mi as the same distance.
- The language server offers quick fixes and reloads `.sasake.json` when it changes. `<!-- sasake-ignore-next-line -->` keeps the next line out of the scan. `editors/other-editors.md` covers Helix, Sublime Text and Emacs.
- The MCP server has a fifth tool, `fix_text`, and `explain_pattern` explains every built-in label. Its `scan_text` tool can check the length limit of a store field.
- `--lang` and `lang` in `.sasake.json` accept codes such as `en-US` and `pt-BR`. Both use the rules of the main language, `en` or `pt`.
- `--fix` leaves text inside HTML `<code>` and `<pre>` alone.
- The README shows a quick start, lists the limits of Datamuse, the TDK lookup and Google Trends, and credits the projects sasake took ideas from.

### Moving from 0.x

- Every 0.9.0 flag, hook mode and `.sasake.json` key still works. The `rules` key and `--rules` now load as one project pack.
- `scripts/patterns_en.py` and `scripts/patterns_tr.py` are gone. Code that imported them should import `packs/en.py` and `packs/tr.py`.

## 0.9.0

- `sasake mcp` starts an MCP server over stdio, so clients that cannot run hooks can still run the checks. Its four tools, `check_words`, `scan_text`, `compare_texts` and `explain_pattern`, use the same code as the CLI.
- `.sasake.json` can point to the project's glossary in JSON, CSV or TBX. If a candidate word is in the glossary, sasake prints the project term below the list of candidates. The winner stays the same.
- `--volume` adds Google Ads search volume from DataForSEO. It is off by default, and sasake calls DataForSEO only when `DATAFORSEO_LOGIN` and `DATAFORSEO_PASSWORD` are set.
- Claude Code asks for confirmation before an MCP tool writes store text, such as metadata, What's New or localizations. The prompt asks you to review the Word choice block and check that each field is within its length limit. It also asks you to review the `--kind store` scan and the Cold read line. Read-only tools run without confirmation.
- With `comment: 'true'`, the GitHub Action uses a single pull request comment to list each commit that is missing word notes and explain how to fix it. It updates that comment on every push.
- The skill now says to look for real search data in mowteng first, then in Google Search Console (mcp-gsc). For App Store text, check Appfigures next. Check public sources last.
- The README shows a git-cliff template that copies each commit's word notes into the changelog.

## 0.8.0

- `--play <country>` adds Google Play search hints and examples alongside the App Store hints from `--store`.
- With `--lang tr`, the `tdk` column shows whether the word appears in TDK's Turkish dictionary.
- `--suggest WORD` lists related English words from Datamuse, most common first.
- For close calls, the new order is `wiki`, `sug`, the combined App Store and Google Play hints, then `tdk`.
- The Turkish scan flags five TDK spelling errors. In three of them (yada, biliyorumki, gelecekmi), a separate word is joined to the word before it. In the other two (Ankara' da, kitap ta), a space splits a suffix from its word. Words with the suffix attached, such as evdeki, yarınki and Ankara'da, get no flag.
- `examples-tr.md` has a new "Yazım" section with before and after pairs.

## 0.7.0

- `--readability` scores English text with Flesch Reading Ease and Turkish text with Ateşman. With two files it shows the change, such as `Readability (tr): 48 → 61`.
- `evals/evals.json` contains 64 samples. For each one it lists what the scan should flag and which facts a rewrite must keep. `evals/adversarial.json` contains 54 samples the scan should leave unflagged.
- `evals/scan_eval.py` reports recall, precision and the false-alarm rate. CI fails if the scan flags more than 10% of the samples that should pass.
- `evals/run_models.py` asks two model families to rewrite the test texts with and without the skill. Run it by hand, because it makes model calls. The first results are in `evals/RESULTS.md`.
- `--compare` treats 12,5 and 12.5 as the same number.

## 0.6.0

- For each locale, `--kind store` checks App Store and Google Play fields against their length limits. It also flags repeated keywords and keywords already in the app name or subtitle. Apple measures keyword length in bytes, so each Turkish letter counts as two bytes.
- `--kind ui` flags generic link text like "click here" and "buraya tıklayın", error messages that do not say what went wrong, and long all-caps strings.
- The new `references/ui-copy.md` shows how to write copy for buttons, error messages, empty states, forms, notifications and onboarding. It includes English and Turkish examples and accessibility rules.
- The new `references/store.md` explains what each store field is for and lists its limit.
- New `references/voice.md`: an optional voice profile from 2-3 paragraphs you wrote. It is off by default and changes only the style.
- The example files add two rules from Strunk: omit needless words, and put statements in positive form.
- `--kind commit` and a profile for each text type.

## 0.5.0

- In a cold read, the reader scores the text from 1 to 10 on each of five criteria, for a total out of 50.
- Each finding includes a severity (critical, major or minor) and a rewrite. Before applying a rewrite, decide whether it fixes a real problem or only reflects the reader's taste. Record the findings you reject.
- Add the result to the commit message on one line, such as `Cold read (en): codex, 2 rounds, PASSED, 41/50`. The commit gate blocks the commit if that line says FAILED or shows a score below 35. The old format still passes for now.
- `check.py --compare OLD NEW` checks a rewrite against the original. It reports an error if the rewrite adds a number, date, name, link or code span. It warns if the rewrite drops any of those, or changes negation or words like "can" and "must".

## 0.4.0

- `--scan` shows the line number for each mark. `--format json` prints one JSON object for scripts, and `--format github` prints GitHub annotations.
- The exit code is 0 by default. With `--strict`, the command exits with 1 if the scan marks anything. It exits with 2 on a usage error.
- `--fix` replaces three dots with `…` and removes extra spaces in place. It never changes code, tables, JSON keys, dashes or quotes.
- `--rules FILE` adds your own patterns from a JSON list.
- `.sasake.json` in the repository root sets `lang`, `store`, `rules` and `skip` for the whole project.
- A GitHub Action (`uses: erayendes/sasake@v0.4.0`) checks every commit in a pull request, including commits made with `--no-verify`. It also scans the changed user-facing files.
- pre-commit hooks: `sasake-commit-msg` runs the commit gate, and `sasake-scan` marks sentences in staged files.
- When the gate blocks a commit, it lists the missing steps and shows an example line for each one.
- The scan skips YAML front matter at the top of a file.

## 0.3.0

- `--scan` flags many more patterns in English and Turkish. The full list is in `references/sentences.md`. For each pattern, the scan must flag certain test sentences and leave plain sentences alone.
- The scan flags stock phrases that have a shorter version, such as "in order to", "due to the fact that" and "şunu belirtmek gerekir ki". It shows the simpler wording next to each phrase.
- The scan checks each paragraph as a whole. A weak pattern (Cap) counts only if the scan flags another match in the same paragraph. A single "There are" no longer triggers a warning on its own.
- The scan also checks the whole file for two things. It flags files where every sentence is about the same length, or where too many Turkish sentences end in -mektedir or -maktadır.
- Quote blocks (`>`) are skipped like code and tables.
- Use `--kind readme|changelog|store|ui|docs` to set the text type. By default, the scan uses the file path to find the type. It skips both length checks for UI strings and the rhythm check for store text.
- Python tests for the scan run in CI: `npm run test:py`.
