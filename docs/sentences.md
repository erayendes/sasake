# Checking sentences

A sentence can use common words and still sound machine-written or translated. So the agent starts with what each sentence means and rewrites it instead of just swapping out a word. [references/sentences.md](../skills/sasake/references/sentences.md) lists the patterns to look for, and `--scan` flags the ones the script can detect:

```text
$ npx sasake check --lang en --scan README.md
README.md: contrast: It is not a tool, but a teammate.
README.md: negation list: No setup, no waiting.
2 marked. Rewrite each from its meaning, or keep it if it is right (references/sentences.md).
```

The scan only warns.

## What the scan checks

To keep a flagged line in a Markdown file, put `<!-- sasake-ignore-next-line -->` on the line above it. It skips quotations, quote blocks, code and tables. It checks each paragraph as a whole. A weak pattern (labeled Cap in the table in references/sentences.md) counts only if the scan flags another match in the same paragraph. The scan also checks the whole file. It warns if every sentence is about the same length, or if too many Turkish sentences end in -mektedir or -maktadır. In a README or guide of 400 words or more, it also warns when two neighboring sections, or the first and the last, repeat much of the same text. Summaries and steps can repeat. Use `--kind readme|changelog|store|ui|docs` to set the text type. By default, the scan uses the file path to find the type. For UI strings, it skips the long-sentence check and the same-length check. For store text, it skips only the same-length check.

## Length and order

A text can have good sentences and still be too long. The scan flags READMEs, sections and changelog entries that are too long. It also flags READMEs that don't show how to get started, and release notes that describe the code instead of what changed for the reader. The limits are only guidelines, and you can [change them](settings.md#length-limits). [references/structure.md](../skills/sasake/references/structure.md) shows what to put first in each kind of text and what to keep when you cut.

## Leftovers and output

In every language, the scan also flags what gets left behind when you use an AI tool or paste text. Examples are citation codes, links with ChatGPT tracking, placeholders such as `[Your Name]` and invisible characters. In READMEs and docs, it marks English and Turkish sentences that explain what a feature replaced instead of what it does.

For each mark, the scan shows the line where the paragraph starts. `--format json` prints the results as one JSON object for scripts, and `--format github` prints them as GitHub annotations. The exit code is 0 by default. Add `--strict` to exit with 1 if the scan marks anything. `--fix` replaces `...` with `…` and removes extra spaces in place. It never touches code, tables, JSON keys, dashes or quotes. `--rules FILE` adds your own patterns from a JSON list.

```bash
npx sasake check --lang en --scan README.md --format json
npx sasake check --lang en --scan README.md --format github --strict
```

Before writing, the agent also reviews examples of words and sentences in [Turkish](../skills/sasake/references/examples-tr.md) and [English](../skills/sasake/references/examples-en.md), with machine-like wording shown alongside natural alternatives.

[references/ui-copy.md](../skills/sasake/references/ui-copy.md) shows how to write copy for buttons, error messages, empty states, forms, notifications and onboarding. It includes examples in English and Turkish. [references/store.md](../skills/sasake/references/store.md) explains what each App Store and Google Play field is for and lists its limit. For each locale, `--kind store` checks fastlane metadata against the field limits in Apple's App Store Connect Help and Google's Play Console Help. It also flags repeated keywords and keywords already in the app name or subtitle.

## Your voice and wordplay

To keep your own voice, give the agent 2-3 paragraphs you wrote. It keeps a short note on your style in your project, one for each language ([references/voice.md](../skills/sasake/references/voice.md)). Once you have a note, the agent updates it from what you write or edit yourself, and tells you each time it does. A draft you approve without changes teaches it nothing. Add the line `Learning: off` to the note to stop this. Without a note, the agent collects nothing.

`--voice` puts your text and a draft side by side:

```text
$ npx sasake check --voice sample.md draft.md --lang en
                             sample    draft
words per sentence              6.5     12.3
shortest sentence                 3        8
longest sentence                 12       19
contractions per 100 words     11.5        0
dashes                            0        0
parentheses                       0        0
exclamation marks                 1        0
I                                 1        0
we                                1        0
you                               1        0
```

It gives no score and sends nothing. Each file needs at least 20 words and three sentences. In Turkish, it counts ben, biz and siz instead of I, we and you.

If your text plays with words, the agent marks each line so that a later edit does not flatten it. When the text will appear in more than one language, the agent shows you the final version and waits for your approval. Then it looks for wordplay that sounds natural in each language, or writes a plain sentence if nothing fits. A second agent reads the result without knowing there is a joke. Error messages and text about payments, permissions or legal terms stay plain. The steps are in [references/wordplay.md](../skills/sasake/references/wordplay.md).

## Cold read

Lists only catch what someone has seen before. So the last step is a **cold read**. A second agent that hasn't seen the draft, ideally from a different model family, reads only the final text as a user would. It flags every line a native speaker wouldn't write that way and suggests a natural rewrite for each. The reader marks each problem as critical, major or minor. It also scores the text from 1 to 10 on each of five criteria, for a total out of 50. If a critical problem remains, any score is below 6 or the total is below 35, run another round, up to three rounds in total. For a README, a guide or a changelog, the reader also says what the text is about and what to do first. Add the result to the commit message on one line, such as `Cold read (en): codex, 2 rounds, PASSED, 41/50`. The commit gate blocks the commit if that line says FAILED. The prompt and rules are in [references/cold-read.md](../skills/sasake/references/cold-read.md).

## Comparing two versions

A rewrite must keep the facts. `--compare` checks the rewrite against the original. It reports an error and exits with status 1 if the rewrite adds a fact: a number, date, time, name, link or code span. Two numbers that trade places count as an error too, if the words around them stay the same. If one of those words changed as well, it only warns. Units count as part of a number: KB, MB, GB, TB, mg, g, kg, mm, cm, m, km, miles, ml and liters. In English and Turkish, it also reports an error if the rewrite reverses a limit ("at most" becomes "at least"), changes a unit or swaps two roles.

It warns if the rewrite:

- drops a fact, a limit or a condition
- turns a yes into a no, or changes what is possible or required (for example, "can" becomes "must")
- changes, adds or drops a quote; it can miss very short ones
- adds praise or an invisible character

Add `--changes` to see each changed sentence and which problems the scan no longer finds. A `-` means the scan could not find a reason for the change:

```text
$ npx sasake check --compare old.md new.md --changes --lang en
warning: negation lost (not)
new.md:1
  old: Notely is not just a notes app, but a game changer.
  new: Notely keeps your notes in order.
  why: contrast; stock phrase: game changer
new.md:1
  old: Open it on your phone.
  new: Open it on any phone.
  why: -
```

## Measured

[evals/](../evals/) contains 64 short English and Turkish samples with the flags each should get, plus 54 samples that should pass with no flags. On the 20 held-out samples, the scan now catches all 40 flags the set expects, and every flag it raises is correct. The 1.0.0 rules came from the sources in [sentences.md](../skills/sasake/references/sentences.md#sources), but the people who wrote the rules could see these samples, so expect lower recall on new text. It flags none of the 54 samples that should pass, and CI fails if it flags more than 10% of them. We also asked Claude Sonnet and GPT-6.3 Astra to rewrite the held-out samples with and without the skill. Both removed almost every flag either way. In Turkish, both wrote text that was easier to read with the skill. In English, we saw no clear gain. The full numbers, dates and caveats are in [evals/RESULTS.md](../evals/RESULTS.md).

`--readability` scores a single file, or compares a rewrite's score with the original's. It uses Flesch Reading Ease for English and Ateşman for Turkish. A higher score means the text is easier to read. The commit gate never requires a readability score.

```bash
npx sasake check --lang tr --readability old.md new.md
```
