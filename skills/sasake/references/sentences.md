# Sentences that read as written by a person

The word check measures one word at a time. A sentence made of common words can still read as machine-written or translated, because readers notice its shape, not its words. Swapping one word for a synonym keeps the shape.

## Rewrite, do not swap

1. **Say the point first.** Put what the sentence must tell the reader in one plain sentence, as you would say it out loud to them. Write from that, not from the old sentence.
2. **Give the fact.** Every claim names something real: a number, a name, a step, what the reader does or gets.
3. **Swap test.** If the sentence would fit another app or site unchanged, it says nothing yet. Rewrite it.
4. **Translations start from the meaning.** Do not keep the source sentence's shape or its idioms; a word-for-word idiom (calque) is the clearest sign of a translation.
5. **Do not invent to fill a gap.** When the fact is missing, ask for it.
6. **Vary the fix.** If every fixed sentence ends the same way, that is the next pattern.

## Patterns

**Ban:** a sign even once. **Cap:** fine once, a sign when it repeats or two meet in one paragraph.

| Pattern | Shape (en / tr) | Kind | Fix |
|---|---|---|---|
| Contrast reveal | not X, but Y; not just X / X değil, Y; sadece X değil, aynı zamanda Y | Ban | Say Y with its reason |
| Negation list | no X, no Y / X yok, Y yok; -sız, -sız | Ban (one absence next to the button is fine) | Say what happens |
| Trailing pile-on | a full claim, a comma, then an -ing clause or more benefits / …, …arak | Ban | End at the claim; a new fact gets its own sentence |
| Question, then answer | The result? … / Sonuç mu? … | Ban (FAQ questions are fine) | Keep only the answer |
| Colon reveal | The best part: … / En güzeli: … | Ban | Write a plain sentence |
| Dash as a pause | — | Ban in short text, 1-2 per page | Period, comma or parentheses |
| Empty opener or frame | in today's … world; whether you're X or Y; when it comes to / günümüzün … dünyasında; … söz konusu olduğunda | Ban | Start with the subject |
| Tidy closer | a quotable last line that could close any page | Ban | End on a fact or the action |
| Dodging "is" and "has" | serves as, boasts / olarak hizmet verir, -e sahiptir | Cap | Use is/has, or the real verb |
| Abstract subject | the app lets you, enables / uygulama … olanak tanır, imkân sunar | Cap | Make the reader the subject: you can / …yapabilirsiniz |
| Reflexive threes | three adjectives, three benefits | Cap | As many as the facts |
| Hype words | seamless, unlock, elevate, journey / kesintisiz, deneyim, yolculuk, dönüştürün | Cap | The fact behind the word |
| Synonym cycling | one thing, several names on one page | Cap | Pick one word and repeat it |
| Same rhythm | every sentence the same length | Cap | Let each sentence be as long as its thought |

The shapes are signs, not a full list. A sentence that matches none of them can still be wrong; the steps below catch the rest.

## Check

1. `check.py --lang <code> --scan <file>...` marks what a script can see: dashes, contrast and negation shapes (en, tr), a short question answered in the same text, a sentence over 20 words with more than two commas. It only warns.
2. Read every marked sentence. Rewrite it, or keep it if it is right; a mark is not a verdict.
3. Read the whole text out loud. Mark every place it sounds like an ad, a press release or a translation, and rewrite it.
4. Read the last sentence of each block for a tidy closer, and run the swap test on the title and the first sentence.

## Sources

Rewritten in our own words from:
- the `copywriting` skill's `references/ai-tells.md` in [marketingskills](https://github.com/coreyhaines31/marketingskills) (MIT)
- Wikipedia, [Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing)
