# Store fields: App Store and Google Play

Each store field has one job and a hard limit. The store cuts or rejects text over the limit, so write to the limit from the start. The word check from SKILL.md step 3 still decides the words: add `--store <country>` to see what people type into the App Store in that country.

## App Store

| Field | fastlane file | Limit | Its job |
|---|---|---|---|
| App name | `name.txt` | 30 characters | The name plus the one word people search for most: "[Name]: Budget Planner" |
| Subtitle | `subtitle.txt` | 30 characters | What the app does, in searched words. Shown under the name in search results |
| Keywords | `keywords.txt` | 100 bytes | Search words that are not in the name or subtitle, separated by commas. Readers never see this field |
| Promotional text | `promotional_text.txt` | 170 characters | Current news: a sale, a season, a new feature. You can change it without a new version |
| Description | `description.txt` | 4000 characters | What the app does and for whom. Most readers see only the first lines before "more" |
| What's New | `release_notes.txt` | 4000 characters | What changed in this version, the change the reader will notice first |

Files live under `fastlane/metadata/<locale>/`, for example `fastlane/metadata/tr/subtitle.txt`.

**Keywords are counted in bytes.** A plain Latin letter is one byte. Turkish letters such as ç, ğ, ı, ö, ş and ü take two bytes each in UTF-8, so 100 bytes of Turkish keywords hold fewer letters than 100 bytes of English. Leave out spaces after the commas; they cost bytes and add nothing.

## Google Play

| Field | fastlane file | Limit | Its job |
|---|---|---|---|
| Title | `title.txt` | 30 characters | The name plus the main searched word |
| Short description | `short_description.txt` | 80 characters | One sentence on what the app does. Shown above the fold on the listing |
| Full description | `full_description.txt` | 4000 characters | What the app does and for whom. Google Play indexes this text for search, so use the searched words where they read naturally |
| Release notes | `changelogs/<versionCode>.txt` | 500 characters | What changed in this version |

Files live under `fastlane/metadata/android/<locale>/`, for example `fastlane/metadata/android/tr-TR/short_description.txt`.

## Rules for every field

- **No repeated words between name, subtitle and keywords.** The App Store reads these three fields together for search. A word in the name already counts, so repeating it in the subtitle or keywords wastes room. Put a new word there instead.
- **Each country on its own.** Every locale folder is its own listing with its own limits. Choose its words with `check.py --lang <code> --store <country>` for that country. Do not translate the English keywords and stop: people in another country may search with other words.
- **Facts only.** Both stores reject ranking claims you cannot prove, such as "#1" or "best", and the names of other apps.
- **Searched words inside sentences.** A bare list of search words in the description reads badly, and Google Play's metadata policy forbids it.
- **Plain letters.** Emoji in the title, words in ALL CAPS and fake bold letters can get a listing rejected, and screen readers spell fake bold letters out one by one. The [examples](examples-en.md) and [Turkish examples](examples-tr.md) files (section 6) show machine-like and natural store lines.

## Check

```bash
uv run -q <this skill's folder>/scripts/check.py --lang <code> --kind store --scan fastlane/metadata/**
```

The scan finds the field from the file name, then checks each file against the limit in the table above and marks words that repeat between name, subtitle and keywords. It checks each locale folder on its own. Run it once per language you changed. The `store` profile also skips the rhythm check, because store fields are short.

## Sources

Limits and rules from the official pages, read by their names:

- Apple, App Store Connect Help: "App information" and "Platform version information"
- Apple Developer: "Creating your product page" (App Store)
- Google, Play Console Help: "Create and set up your app" (store listing fields)
- Google Play Policy Center: "Metadata"
