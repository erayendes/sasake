# Cold read

The writer cannot hear its own text: a model that wrote "a seamless experience" reads it back as fine. A cold reader is a second agent that never saw the draft, the notes or the word checks. It gets only the final text and judges it by ear, the way a user would.

## Who reads

1. **Another model family, if one is installed** (for example `codex exec`, `claude -p` or `gemini -p` when the writer is a different family). Its ear differs from the writer's.
2. **Otherwise a fresh agent of the same model**: a subagent with no history (Claude Code's Agent tool), or a new session or `exec` run.
3. **Never the writer in its own context.** Rereading your own text is not a cold read.

## What to give the reader

Only this, nothing from the writing process:

- the language and the country (`tr`, Türkiye; `en`, US)
- each string as the user will see it, with where it appears: button, error, notification, store subtitle, What's New, README section
- the project's own style rules, if any (for example: Turkish sentences address the user as "siz")

Do not give it the old version, the reason a word was chosen, the example lists or the pattern list. It should hear the text, not check it against rules.

## The prompt

Fill in the brackets and send it as is:

```text
You are a native [language] speaker in [country] and an ordinary user of this app. Read each line below as you would see it in the app or the store.

List every line that a native speaker would not write or say this way: it sounds translated, like an ad, stiff or bureaucratic; two words do not go together; the tone is wrong for where it appears; or it is hard to understand on first reading. For each one give:
- the line as it is
- a natural version, written again from its meaning. Keep every fact, number, name, limit and condition; add nothing that is not in the line
- a reason in a few words

Do not list lines that are fine, and do not rewrite them to your taste. Judge by ear, not by rules. If every line is fine, answer only: OK

Style rules of this project: [rules, or "none"]

Lines:
[where it appears] | [text]
```

## Rounds

1. Take each natural version, or a better one of your own that keeps its fix. Do not keep a flagged line unchanged unless the reader is plainly wrong (a product name, a quoted text, a legal term); say which and why in the evidence.
2. Give the changed text to a new cold reader. Stop when it answers `OK`, or after three rounds.
3. Each language gets its own reader. Never let one reader check a translation against its source.

## Evidence

Add one line per language to the commit body, next to the word choice block:

```text
Cold read (tr): codex, 2 rounds, 4 of 31 lines rewritten
Cold read (en): fresh subagent, 1 round, OK
```

An edit with no new wording (a typo, a link, a version number) says `Cold read: none (typo fix)`.
