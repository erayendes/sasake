# Store fields: App Store and Google Play

Each store field has one job and a hard limit. The store cuts or rejects text over the limit, so write to the limit from the start. The word check from SKILL.md step 3 still decides the words: add `--store <country>` for App Store text and `--play <country>` for Google Play text to see what people type in that country.

## App Store

| Field | fastlane file | Limit | Its job | Source of the limit |
|---|---|---|---|---|
| App name | `name.txt` | 30 characters | The name plus the one word people search for most: "[Name]: Budget Planner" | App Store Connect Help, App information |
| Subtitle | `subtitle.txt` | 30 characters | What the app does, in searched words that are not in the name. Shown under the name in search results | App Store Connect Help, App information |
| Keywords | `keywords.txt` | 100 bytes | Search words that are not in the name or subtitle, separated by commas. Readers never see this field | App Store Connect Help, Platform version information (100 bytes) |
| Promotional text | `promotional_text.txt` | 170 characters | Current news: a sale, a season, a new feature. You can change it without a new version | App Store Connect Help, Platform version information |
| Description | `description.txt` | 4000 characters | What the app does and for whom. Most readers see only the first lines before "more" | App Store Connect Help, Platform version information |
| What's New | `release_notes.txt` | 4000 characters | What changed in this version, the change the reader will notice first | App Store Connect Help, Platform version information |

Files live under `fastlane/metadata/<locale>/`, for example `fastlane/metadata/tr/subtitle.txt`.

**What the App Store searches.** The name, the subtitle and the keywords. It does not search the promotional text, the description or What's New, so a search word placed only there gains nothing. Write those for the person reading.

**Keywords count in bytes.** App Store Connect Help gives the keyword field as 100 bytes. The scan counts UTF-8 bytes. Some guides, such as aso-skills, say 100 characters; for plain Latin letters the two are the same. Turkish letters such as ç, ğ, ı, ö, ş and ü take two bytes each, so 100 bytes of Turkish keywords hold fewer letters than 100 bytes of English. Leave out spaces after the commas; they cost bytes and add nothing.

## Google Play

| Field | fastlane file | Limit | Its job | Source of the limit |
|---|---|---|---|---|
| Title | `title.txt` | 30 characters | The name plus the main searched word | Play Console Help, Create and set up your app |
| Short description | `short_description.txt` | 80 characters | One sentence on what the app does, with the 2-3 searched words that are not in the title | Play Console Help, Create and set up your app |
| Full description | `full_description.txt` | 4000 characters | What the app does and for whom. Google Play searches this text, so use the searched words where they read naturally | Play Console Help, Create and set up your app |
| Release notes | `changelogs/<versionCode>.txt` | 500 characters | What changed in this version | Play Console Help, Prepare and roll out a release (500 Unicode characters per language) |

Files live under `fastlane/metadata/android/<locale>/`, for example `fastlane/metadata/android/tr-TR/short_description.txt`.

**What Google Play searches.** The title, the short description and the full description. Play has no hidden keyword field, so every word you want found must sit in a sentence a person reads. Each language is its own listing and is searched on its own.

## Rules for every field

- **No repeated words between name, subtitle and keywords.** The App Store reads these three fields together for search. A word in the name already counts, so repeating it in the subtitle or keywords wastes room. Put a new word there instead. On Google Play, the short description should not repeat the title's main word either.
- **Each country on its own.** Every locale folder is its own listing with its own limits. Choose its words with `check.py --lang <code> --store <country>` (or `--play <country>`) for that country. Do not translate the English keywords and stop: people in another country may search with other words.
- **Facts only.** Do not claim a rank you cannot prove ("#1", "best app", "top-rated app", "the most downloaded app"), and do not name other apps. aso-skills calls competitor names in metadata a policy violation, and readers distrust a rank the listing does not show.
- **No price or sale in the name, subtitle or title.** "Free", "bedava", "$2.99", "49 TL", "50% off" or "%50 indirim" there can get the listing rejected, and the price changes faster than the name. Say it in the description or the promotional text instead.
- **Each keyword once, and only words that search for something.** Every byte in the keywords field counts. Do not spend it on a word that is already in the name or subtitle, on the same keyword twice, on the app's own name, or on "app", "uygulama", "free" and "ücretsiz": the store already knows it is an app, and the price is not a search word. The scan marks all of these.
- **English keywords in the singular.** aso-skills notes that the App Store matches the plural of an English keyword on its own. Do not assume the same for Turkish endings (-lar, -ler, -ı): check each form with the word check.
- **No ™ or ® in the name or title.** They use room and add no search word.
- **Open with what the app does.** The first lines of a description are all most readers see. "Welcome to [App]" or "[Uygulama]'ya hoş geldiniz" spends them on a greeting.
- **Searched words inside sentences.** A bare list of search words in a description reads badly. On Google Play, use the main word a few times across the full description, in different sentences, never as a block.
- **Plain letters.** Emoji in the name or title, words in ALL CAPS and fake bold letters (𝐁𝐨𝐥𝐝) can get a listing rejected, and screen readers spell fake bold letters out one by one. The [examples](examples-en.md) and [Turkish examples](examples-tr.md) files (section 6) show machine-like and natural store lines.

## Check

```bash
uv run -q <this skill's folder>/scripts/check.py --lang <code> --kind store --scan $(find fastlane/metadata -name '*.txt')
```

The scan finds the field from the file name, then checks each file against the limit in the tables above and marks words that repeat between name, subtitle and keywords. It checks each locale folder on its own. Run it once per language you changed. The `store` profile also skips the rhythm check, because store fields are short.

The `store` pack adds four marks:

- `store ranking claim`, in every field: "#1", "best app", "top-rated app", "number one app", "en çok indirilen uygulama", "1 numaralı uygulama". The other forms are marked only if they name the app, so "the most downloaded songs" in a description stays unmarked. So do numbered items such as "Step #1".
- `price in name or subtitle`, only in the name, subtitle and title files: "free", "ücretsiz", "bedava", an amount with a currency, or a percent discount ("50% off", "%50 indirim"). "100% offline" stays unmarked.
- `welcome opener`: a paragraph that starts with "Welcome to", "Welcome!", "Hoş geldiniz" or "[Name]'ya hoş geldiniz". "Welcome screens load faster" and "hoş geldiniz hediyesi" stay unmarked.
- `wasted keyword`, only in the keywords file: a comma-separated list that holds "app", "free", "uygulama", "ücretsiz" or "bedava" as a term of its own. "gluten free" and any sentence with a period stay unmarked.

## Sources

- aso-skills (MIT), read for this guide: `skills/metadata-optimization.mdx` (field limits, what each store searches, keyword field rules, "Welcome to" openers), `AGENTS.md` (the same limits in one list), `plugin/skills/android-aso/SKILL.md` (Google Play fields and search), `plugin/skills/app-rejection-recovery/SKILL.md` (accurate metadata). Rules are written in our own words.
- Official pages read for this guide: App Store Connect Help, "App information" (name and subtitle) and "Platform version information" (the other App Store fields); Play Console Help, "Create and set up your app" (title and descriptions) and "Prepare and roll out a release" (500 characters of release notes per language).
- Not read for this guide, named so you know where to check: the rules on rank claims, prices, emoji and capitals follow Apple's App Store Review Guidelines (2.3) and Google Play's Metadata policy. Check those pages when a store changes its rules.
