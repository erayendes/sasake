# The owner's wordplay

Use these steps only when the owner's text plays with words. There is no setting. Keep errors, payments, permissions and legal text plain, even when the owner usually jokes.

## Mark the lines before you write

Before editing an existing text, look for earlier marks in the commit bodies with `git log --grep='^Wordplay ' --format=%B -- <file>`. Match the language and the exact line. Use the most recent note for that line.

For each play on words, write down the line, what it means and how it should feel. If you are unsure, ask the owner. Keep a marked line through the word check, the scan and the cold read. A more common word or a reader's preference for a plainer line can spoil the joke. Still fix wrong facts, unclear wording and anything that could offend.

## Finish the source first

Write in the owner's language. For a single language, skip the approval step.

If something is missing, such as what changed or what a word means, ask that first. The answer is not approval of the text.

**Before you ask for approval, finish the word check, the scan and both cold reads** (the usual one and the separate one below) on the source. Do not put them off until after the yes: they can change the text the owner approved. Show the text with the results in one line, not the commit block.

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

End with this summary table every time, even for one line and even when nothing is committed. Keep the commit block out of the reply. Write it in the owner's language, one row per play on words per language. Include the source and any plain sentences you used in its place.

In the last column, say whether the wordplay was kept, weaker or dropped, and why. A common saying with the same meaning but without the joke is weaker.

| Dil | Metin | Anlamı | Kelime oyunu |
|---|---|---|---|
| tr | Aklınızda tutmayın, not tutun. | Unutmamak için yazın. | korundu |
| en | Take a note. Take a load off your mind. | Yazın, aklınız rahat etsin. | farklı bir kelime oyunuyla korundu |
| de | Schreiben Sie es auf, damit Sie es nicht vergessen. | Unutmamak için yazın. | çıkarıldı, düz cümle kullanıldı |

A weaker line, for the source "Ne kadar ekmek, o kadar köfte.":

| Dil | Metin | Anlamı | Kelime oyunu |
|---|---|---|---|
| en | You get out what you put in. | Ne kadar emek verirseniz o kadar karşılık alırsınız. | zayıfladı: anlam aynı, köfte şakası yok |
