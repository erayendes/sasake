# The owner's wordplay

Use these steps only when the owner's text plays with words. There is no setting. Keep errors, payments, permissions and legal text plain, even when the owner usually jokes.

## Mark the lines before you write

Before editing an existing text, look for earlier marks in the commit bodies with `git log --grep='^Wordplay ' --format=%B -- <file>`. Match the language and the exact line. Use the most recent note for that line.

For each play on words, write down the line, what it means and how it should feel. If you are unsure, ask the owner. Keep a marked line through the word check, the scan and the cold read. A more common word or a reader's preference for a plainer line can spoil the joke. Still fix wrong facts, unclear wording and anything that could offend.

## Finish the source first

Write in the owner's language. Finish the usual checks and the separate read below. For a single language, skip the approval step.

If the text is going into more than one language, show the owner the final source and **stop**. Start no other language until the owner gives a clear yes in the chat to that exact text. If the source changes, check it again and get a new yes before continuing.

Find a play on words that sounds natural in each target language and keeps the meaning and tone. Never translate it word for word. If it sounds forced or could be misunderstood, write a plain sentence. Mark each play on words you keep before the separate read.

## A separate cold read

Keep the usual [cold read](cold-read.md) and its score. For this second check, use a fresh, strong model for each language, including the owner's. Choose another model family when available.

Give the reader only the project's own style rules (for example, address the reader as "siz" in Turkish) and the final lines in that language. Include the plain lines too. Leave out drafts, the source for comparison, sasake rules, notes, earlier findings and any hint that a line has a joke.

Fill in the brackets and send this prompt as is.

```text
Read each line as an ordinary reader. Answer three questions for each line.

1. What does it mean?
2. Is there a play on words? If so, what is it?
3. Does anything sound odd or offensive? If so, what?

Project style rules
[project style rules]

Lines
[final lines]
```

Compare each answer with your note. Did the reader get the meaning, catch the play on words and hear the intended tone? If the reader missed it, check why before changing the line. Ask the owner about an uncertain reading of the source. In a translation, try another wording or use the plain sentence. Check changed lines again.

## Record the marks

In the commit body, add the approval line after the owner's yes and a `Wordplay` block for each language that kept wordplay. Use one line per play on words, with the exact text, meaning and tone. Never put these marks in user-facing files.

```text
Source approved (tr): owner
Wordplay (tr):
- Aklınızda tutmayın, not tutun. → Unutmamak için yazın; rahatlatıcı
Wordplay (en):
- Take a note. Take a load off your mind. → Write it down and stop worrying about it; reassuring
```

The gate still checks `Word choice` and `Cold read`. It does not require approval or wordplay marks.

## Show the owner

Give the owner a summary in their language, one row per play on words per language. Include the source and any plain sentences you used in its place.

| Dil | Metin | Anlamı | Kelime oyunu |
|---|---|---|---|
| tr | Aklınızda tutmayın, not tutun. | Unutmamak için yazın. | korundu |
| en | Take a note. Take a load off your mind. | Yazın, aklınız rahat etsin. | farklı bir kelime oyunuyla korundu |
| de | Schreiben Sie es auf, damit Sie es nicht vergessen. | Unutmamak için yazın. | çıkarıldı, düz cümle kullanıldı |
