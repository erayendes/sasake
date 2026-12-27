# Settings

Put a `.sasake.json` file in the root of your repository. All keys are optional.

```json
{
  "lang": "tr",
  "store": "tr",
  "packs": ["inclusive", "-store"],
  "rules": "sasake-rules.json",
  "skip": ["vendor/**", "docs/legacy/**"]
}
```

- `lang` and `store` are the defaults for `--lang` and `--store`. A flag you pass wins.
- `packs` turns scan packs on and off. See [Packs](#packs).
- `rules` adds your own patterns to `--scan`, as one more project pack. Set it to a file path or to the list of patterns itself. Each rule looks like `{"name": "...", "regex": "...", "lang": "en", "kind": "ban"}`. `kind` is `ban` or `cap`, `lang` can be `any`, and `fix` is optional.
- `skip` lists files that `--scan` and the hooks leave out. The globs are relative to the repository root, and `**` matches any number of folders. The git hook and the GitHub Action print the files they left out.
- `limits` changes how long a text can get before `--scan` flags it. See [Length limits](#length-limits).
- `glossary` points to the project's glossary in JSON, CSV or TBX. Lokalise, Crowdin and Tolgee can export glossaries in these formats. Each JSON entry has a `term` and can also have `lang` and an `avoid` list. CSV uses the same column names; separate the words in `avoid` with semicolons. A CSV can also have one column per language, such as `en` and `tr`, with `forbidden` and `casesensitive` columns. If a candidate is a project term, or the winner is in an `avoid` list, sasake prints the project term below the list of candidates. A forbidden term gets a warning. The winner stays the same.

## Packs

The scan rules live in packs. Each pack covers one language or one text type. Most are on by default. The `inclusive` pack is off until you add it. It marks words such as whitelist or manpower and gives a neutral word for each. Turn packs on and off in `.sasake.json`:

```json
{ "packs": ["inclusive", "-store", "./team-pack.json"] }
```

A name turns a pack on. `-name` turns it off. A path that ends in `.json` adds your own pack. Each pack includes sentences that must be flagged and sentences that must not. `--test-rule` runs them and exits with 1 if one fails:

```bash
npx sasake check --test-rule tr
```

[references/packs.md](../skills/sasake/references/packs.md) lists every pack and shows the format for your own.

## Length limits

`--scan` flags a README over 900 words, a section over 300 words in a README or guide, and a changelog entry over 40 words. Code and links do not count. These limits are only guidelines. Set your own limits in `.sasake.json`, or use `0` to turn one off:

```json
{ "limits": { "readme": { "words": 1500, "section": 0 }, "docs": { "words": 2000 }, "changelog": { "entry": 60 } } }
```

`docs` has no limit for the whole file until you set one. [references/structure.md](../skills/sasake/references/structure.md) explains what to cut and what to keep.

## Stable interface

From 1.0, the command-line flags stay backward compatible through every 1.x release. So does the JSON from `--scan --format json` and the MCP `scan_text` tool, which [schema/scan.json](../schema/scan.json) describes. New flags and new fields can come in a 1.x release. Removing a flag or a field needs 2.0. If a flag gets a new name, the old name keeps working and prints a one-line notice.
