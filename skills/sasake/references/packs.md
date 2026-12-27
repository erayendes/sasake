# Packs

A pack is a set of scan rules for one language or one text type. `--scan`, the hooks, the MCP `scan_text` tool and the editor server all use the same packs.

Each pack is a plain Python file in [packs/](../packs/). It holds:

- `LANG`: the language it checks (`en`, `tr` or `any`).
- `KINDS`: the text kinds it checks (`readme`, `changelog`, `store`, `ui`, `docs`, `commit`), or `None` for all of them.
- `DEFAULT`: `True` if the pack is on unless the project turns it off.
- `DESCRIPTION`: one sentence on what the pack flags.
- `SHAPES`: sentence shapes as `(regex or function, label, level)`.
- `PHRASES`: stock phrases as `(regex, plain alternative, level)`. They match regardless of letter case.
- `EXAMPLES`: for each label, sentences that must get it (`hit`) and sentences that must not (`miss`). Stock phrases share the label `stock phrase`.

`level` is `ban` or `cap`. A `ban` mark counts on its own, even if it shows up once. A `cap` mark counts only when another mark is in the same paragraph.

## Built-in packs

| Pack | On by default | Checks |
|---|---|---|
| `any` | yes, every language | Dashes used as a pause, short questions the text answers itself, citation codes, ChatGPT tracking links, unfilled placeholders and stray invisible characters. |
| `en` | yes, English | The English shapes and stock phrases in [sentences.md](sentences.md). |
| `tr` | yes, Turkish | The Turkish shapes, stock phrases and TDK spelling rules in [sentences.md](sentences.md). |
| `docs` | yes, for `readme`, `docs` and `ui` | Link text that says nothing, such as "click here" or "read more". |
| `doc_history` | yes, for `readme` and `docs` | Explanations of what a feature replaced in English and Turkish. |
| `changelog` | yes, for `changelog` and `store` | Release notes about refactoring, source files or dependency updates instead of what changed for the reader. |
| `ui` | yes, for `ui` | An error message that gives no cause or is only a code, "Invalid" with no rule, an instruction that names a control only by its color or place, and long strings in all caps. See [ui-copy.md](ui-copy.md). |
| `store` | yes, for `store` | Claims that stores reject or readers distrust, such as "#1", "best app" or "top-rated app"; "free", a price or a percent discount in the name, subtitle or title; a listing that opens with "Welcome to"; "app" or "free" as a term in the keywords field. See [store.md](store.md). |
| `inclusive` | no | English and Turkish words that leave people out or assume a gender, each with a neutral word to use instead. |

A pack runs when it is on, its `LANG` matches the text or is `any`, and its `KINDS` includes the text kind or is `None`.

## Text kinds

The text kind comes from the file path, or from `--kind`. It picks the packs that run and the checks that fit that kind of text:

| Kind | Packs on top of `any` and the language pack | Checks it leaves out |
|---|---|---|
| `readme`, `docs` | `docs`, `doc_history` | none |
| `changelog` | `changelog` | none |
| `commit` | none | none |
| `store` | `store`, `changelog` | same rhythm (fields are short); adds field limits and repeated keywords |
| `ui` | `docs`, `ui` | same rhythm and long sentences (strings are short) |

The `-mektedir` share is checked for Turkish in every kind. [sentences.md](sentences.md) has the numbers the scan uses for each kind.

Each kind also has a target for the writer. The scan does not check these; they say what a good text of that kind sounds like. [structure.md](structure.md) has the order and the length limits.

| Kind | Sentences | Tone |
|---|---|---|
| `readme`, `docs` | Most under 20 words. Steps as a numbered list, one action each | Present tense. Speaks to the reader ("you"; Turkish siz or no person) and tells them what to do |
| `changelog` | One change per line, the result the reader notices first | Says what changed for the reader, not how the code changed. No greetings, no thanks |
| `commit` | A short subject line, then why in the body | Plain and factual, in the project's own commit style |
| `store` | The first lines carry the point; one claim per sentence | Present tense, facts the app can show, no rank or price claims ([store.md](store.md)) |
| `ui` | As short as the type allows ([ui-copy.md](ui-copy.md), "Tone and length") | Commands for actions, sentences for messages; Turkish siz or no person |

A [voice profile](voice.md), when the user gives one, sets the style inside these targets.

## Turn packs on and off

Add a `packs` list to `.sasake.json`:

```json
{
  "lang": "en",
  "packs": ["inclusive", "-store", "./team-pack.json"]
}
```

- A name turns a pack on: `inclusive`.
- A name with `-` in front turns a pack off: `-store`.
- A path that ends in `.json` adds your own pack. The path is relative to the repository root.

The older `rules` key still works. sasake reads it as one more project pack.

## Your own pack

A project pack is a JSON file with the rules and, if you like, examples for them:

```json
{
  "rules": [
    {"name": "old product name", "regex": "\\bAcme Notes\\b", "lang": "en", "kind": "ban", "fix": "Write Acme"},
    {"name": "informal you", "regex": "\\bsen(?:in)?\\b", "lang": "tr", "kind": "cap"}
  ],
  "examples": {
    "old product name": {
      "hit": ["Acme Notes now syncs faster."],
      "miss": ["Acme now syncs faster.", "Notes sync faster in Acme."]
    }
  }
}
```

Each rule is the same as in the `rules` key: `name`, `regex`, `lang` (`en`, `tr` or `any`), `kind` (`ban` or `cap`) and an optional `fix`. Here `kind` means the same as `level` in a built-in pack; the name stays so that 0.x files keep working. The keys in `examples` are rule names. A file that holds only a list of rules works too; it has no examples.

## Test a pack

`--test-rule` checks each pack against its own examples:

```bash
uv run check.py --test-rule                          # every pack
uv run check.py --test-rule tr                       # one pack
uv run check.py --test-rule "tr:ki written attached" # one label in one pack
```

It prints one line for each sentence that fails, then a summary line in the form `N rules, M examples, K failures`:

```text
FAIL tr:ki written attached hit "biliyorumki"
```

The exit code is 0 when nothing fails and 1 otherwise. Run it after you change a pack, and add a `hit` and a `miss` for each new rule.

## The inclusive pack

`inclusive` is off by default. Turn it on with `"packs": ["inclusive"]`. It marks words such as whitelist, master/slave, manpower, guys and sanity check in English, and bayanlar, özürlü, bilim adamı and adam/gün in Turkish. Each mark shows a neutral word in common use: allowlist, primary/replica, staff, everyone, quick check, kadınlar, engelli, bilim insanı, kişi/gün.

It leaves out words whose ordinary or technical meaning has no common replacement. "master branch", "master password" and "master key" stay, and so do the Turkish "sakatlık" (an injury) and "kadın doktoru" (a gynecologist). The full list of what it leaves out and why is at the top of [packs/inclusive.py](../packs/inclusive.py). The idea comes from [alex](https://github.com/get-alex/alex) (MIT); every entry is written in our own words.
