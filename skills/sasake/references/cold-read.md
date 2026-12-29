# Cold read

The writer cannot hear its own text: a model that wrote "a seamless experience" reads it back as fine. A cold reader is a second agent that never saw the draft, the notes or the word checks. It gets only the final text and judges it by ear, the way a user would. It also gives a score, so the result can be measured and written in the commit.

If the owner's text plays with words, also give each language a [separate cold read](wordplay.md#a-separate-cold-read) with a fresh reader. Only the usual cold read gives a score.

## Who reads

1. **Another model family, if one is installed** (for example `codex exec`, `claude -p` or `gemini -p` when the writer is a different family). Its ear differs from the writer's, and a model tends to rate text like its own more kindly.
2. **Otherwise a fresh agent of the same model**: a subagent with no history (Claude Code's Agent tool), or a new session or `exec` run.
3. **Never the writer in its own context.** Rereading your own text is not a cold read.

## What to give the reader

Only this, nothing from the writing process:

- the language and the country (`tr`, Türkiye; `en`, US)
- each string as the user will see it, with where it appears: button, error, notification, store subtitle, What's New, README section
- the project's own style rules, if any (for example: Turkish sentences address the user as "siz")
- from the second round on, the findings you rejected in earlier rounds, each with its reason (see Rounds)

Do not give it the old version, the reason a word was chosen, the example lists or the pattern list. It should hear the text, not check it against rules.

## The prompt

Fill in the brackets and send it as is:

```text
You are a native [language] speaker in [country] and an ordinary user of this app. Read each line below as you would see it in the app or the store. Judge by ear, not by rules. If you cannot judge this language with confidence, write only "Cannot judge" and stop.

1. Findings. List every line that a native speaker would not write or say this way. Do not list lines that are fine, and do not rewrite them to your taste. Do not invent findings to look thorough: "Findings: none" is a good answer for a good text. For each one write:

Line: <the line as it is>
Severity: critical | major | minor
Rewrite: <a natural version, written again from its meaning>
Why: <a few words>

Severity:
- critical: the meaning is wrong, or a user cannot understand it on first reading; a placeholder or code shows as text (Lorem ipsum, TODO, {name}, %@); a name or term listed under "Style rules" is written another way
- major: it reads like a translation or like machine text; stiff, bureaucratic or ad-like; two words do not go together; the tone is wrong for where it appears; the form of address changes inside the text (siz and sen, tu and vous); the same thing has two names
- minor: a matter of taste

The rewrite keeps every fact, number, name, limit and condition, and adds nothing that is not in the line. If every line is fine, write "Findings: none".

2. Score. Score the whole text from 1 to 10 on each axis, then add them up. If you score an axis under 6, the findings must include at least one line that shows why. End your answer with this block, filled in, and nothing after it:

SCORE
directness: <1-10>   (says the point first, no detours)
rhythm: <1-10>       (sentence lengths and sounds vary like speech)
trust: <1-10>        (trusts the reader; no over-explaining or repeating)
naturalness: <1-10>  (a native speaker would write it this way)
density: <1-10>      (every word earns its place; nothing missing)
total: <sum>/50

The score and the findings are separate: a high score does not cancel a critical finding.
[for a README, a guide or a changelog, add the questions below]

Style rules of this project: [rules, or "none"]

Settled in earlier rounds (raise one again only with a reason not given here): [the Rejected lines, or "none"]

Lines:
[where it appears] | [text]
```

For a README, a guide or a changelog, give the reader the whole file as it is, not line by line, and replace the bracketed line above with this:

```text
Before the findings, answer from the text alone, one short sentence each. Write "Not found" if the text does not say.

What is this, or what changed?
Who is it for, or who does the change affect?
What do I do first to use it? For a changelog: do I have to do anything, and what?
What did you have to read twice, or could have skipped?
```

Check the answers against the facts. A wrong answer, or "Not found" for something this reader needs, is a real problem of at least major severity, whatever the score. Fix it with [structure.md](structure.md) and ask a new reader. "Not found" is fine when the question does not fit the text: most changelogs ask nothing of the reader.

If the answer has no `SCORE` block or its total does not add up, ask the same reader once to send the block again. If it still does not, the round does not count: start it again with a new reader. "Cannot judge" does not count as a round either: find a reader that knows the language.

## Rounds

1. **Sort each finding first (skeptic filter).** Before you change anything, put each finding in one of two groups:
   - **real problem**: the line is wrong, unclear, or reads as translated or machine-made. Apply the rewrite, or a better one of your own that keeps its fix.
   - **reader's taste**: the reader is plainly wrong (a product name, a quoted text, a legal term, a fixed UI label) or only prefers another wording. Keep the line, and write it in the evidence on a `Rejected:` line with the reason.

   A critical finding can be rejected only when the reader misread a fixed term; say so in the reason.

   If the reader simply prefers a marked play on words in plainer language, keep the line and record the reason. Still fix errors of fact, unclear wording and offensive readings.

   Before you apply a finding, check three things:
   - **The line exists.** Find the quoted line in your text. Drop any finding about a line the text does not have.
   - **The rewrite keeps every fact.** Readers drop a number, a limit or a "not" while making a line sound better. Run `check.py --compare` on the changed text (SKILL.md step 5) and fix every `error`.
   - **You know the fact the fix needs.** If the fix needs something you do not know (a price, a date, why a limit exists), ask the user. Do not invent it to close the finding.

   A minor finding is reader's taste unless you agree the new line is better. When in doubt about a major finding, treat it as real: the reader heard something.
2. **Run another round** when a critical finding is left (not fixed and not rejected), any axis is under 6/10, or the total is under 35/50. A good total does not make up for a weak axis: 9, 9, 9, 9 and 4 add up to 40, and the text still needs work. Give the changed text to a new cold reader that never saw the earlier rounds. Put the findings you rejected so far, with their reasons, in its "Settled" line, so it does not raise them again without a new reason.
3. **Stop** when no critical finding is left, every axis is 6/10 or more and the total is 35/50 or more. That round is PASSED. Do not run more rounds to chase minor findings: a reader can always find one more, and PASSED means nothing blocking is left.
4. **Three rounds at most.** If the third round still has a critical finding left, an axis under 6/10 or a total under 35/50, the result is FAILED. Do not commit it: tell the user what is left and let them decide.
5. **Each language gets its own reader and its own rounds.** Never let one reader check a translation against its source.

## Evidence

Write one result line per language in the commit body, next to the word choice block. The score is the one from the last round:

```text
Cold read (<lang>): <reader>, <N> round(s), PASSED|FAILED, <score>/50
```

Under it, one `Rejected:` line per finding you did not apply:

```text
Cold read (tr): codex, 2 rounds, PASSED, 41/50
Rejected: "Face ID" → "yüz tanıma" (product name; Apple's Turkish UI keeps "Face ID")
Cold read (en): fresh subagent, 1 round, PASSED, 44/50
```

Turkish commit bodies may write `Soğuk okuma (tr): codex, 2 tur, GEÇTİ, 41/50` (`KALDI` for FAILED). The commit gate reads both.

An edit with no new wording (a typo, a link, a version number) needs no reader and says:

```text
Cold read (<lang>): none (typo fix)
Soğuk okuma (tr): yok (yazım düzeltmesi)
```

The line carries only the total, so the commit gate cannot see a weak axis: write FAILED when one is under 6/10.

The commit gate holds a commit whose Cold read line says FAILED, says PASSED with no score, has a score under 35/50 or over 50/50, or only promises a reading ("pending", "TODO", "-", "yapılmadı"). A line in the old free form (no PASSED or FAILED) still passes for now, but write the new form.

## Sources

Rewritten in our own words:

- stop-slop (MIT), `README.md` Scoring: five axes scored 1-10 and another pass under 35/50
- ethereum.org intl-review (MIT), `.claude/skills/intl-review/` (`SKILL.md`, `references/critical-vs-warning.md`, `references/scoring-rubric.md`, `references/known-patterns.md`, `evals/evals.json`): severity tiers kept apart from the score, placeholders and broken terms as critical, mixed forms of address as a tone problem, zero findings as a valid result, refusing to score a language the reader cannot judge
- review-for-reader (MIT), `skills/review-for-reader/SKILL.md`: a reader blind to the draft, a skeptic pass that keeps only real findings, checking that each rewrite keeps every fact, asking instead of inventing a reason
- Fresh Eyes (MIT), `README.md`: a reader from another model family, PASSED or FAILED, a round limit, declined findings carried to the next round with their reasons, and stopping once nothing blocks
