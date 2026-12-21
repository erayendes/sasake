# Voice profile (optional)

A voice profile is a short style note that makes text sound like its owner. It is off by default. Without a profile, nothing changes: sasake works exactly as it did in 0.5.0.

Use it only when the user asks for it, or when the project points to a style note the user wrote or approved.

## Make the note

1. **Ask for 2-3 paragraphs the user wrote.** Text they wrote themselves, without an AI or an editor in between. The same kind of text works best: README paragraphs for a README, past release notes for a changelog.
2. **Write the note from those paragraphs only.** Measure what you can count, and quote the user's own words. Do not guess at a habit that appears once.
3. **Show the note to the user** and keep it where they say, for example `dev/voice.md` in the project.

The note covers five things, a line or two each:

| Item | What to write down |
|---|---|
| Sentence length | Average words per sentence and the range, for example "12 on average, 4 to 25" |
| Person | Who speaks and to whom: I, we, you; in Turkish siz or no person |
| Formality | Contractions, greetings, how direct the instructions are |
| Favourite connectors | The linking words they reach for: "so", "also", "then"; "yani", "ayrıca", "sonra" |
| Punctuation habits | Commas before "and", parentheses, colons, exclamation marks, emoji, quote style |

Example note, from three README paragraphs:

```text
Voice (en), from 3 README paragraphs:
- Sentences: 11 words on average, 4 to 22. Short ones open each paragraph.
- Person: "we" for the team, "you" for the reader.
- Formality: contractions (don't, it's). No greetings.
- Connectors: "so", "then". Never "furthermore".
- Punctuation: no comma before "and". Parentheses for asides. No exclamation marks.
```

## Use the note

- **Style only.** The note sets sentence length, person, tone, connectors and punctuation. It never adds a fact, a claim or a feature. Facts always come from the draft and the project.
- **The rules still win.** Word-check winners stay. The patterns in [sentences.md](sentences.md) are still marked. Turkish text addressed to the reader still uses siz or no person, even if the sample uses sen. Buttons and system labels keep the platform's wording ([ui-copy.md](ui-copy.md)).
- **Best on longer text.** READMEs, changelogs, docs, emails and store descriptions carry a voice. A button or an error message has little room for one.
- **One note per language.** A voice in English does not carry over to Turkish. Make a separate note from Turkish paragraphs.
- **The cold read stays cold.** The reader in step 7 gets the final text and nothing else. When a finding is about a habit the note asks for, sort it as "reader's taste" and write the reason, unless the habit breaks one of the rules above.
