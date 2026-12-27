# Structure and length

Clear sentences can still add up to a long text that repeats itself. Before writing, decide what the reader must be able to do after reading, and put that first.

A reader should be able to answer two questions quickly: **What is this?** and **How do I use it?**

## Start from this order

| Text | Default order |
|---|---|
| README | One sentence on what it does. Who it helps and why, in a few lines. A quick start with a command or an example that works. Links to installation options, settings and reference |
| Changelog | Version and date. One entry per change, with what the reader notices. Breaking changes and the steps to migrate, only if there are any. A link to technical detail |
| Store "What's New" | What users can do now, or what no longer goes wrong. No code detail and no general praise ([store.md](store.md)) |
| Docs and guides | The goal. What the reader needs before starting, if anything. The steps. The result they should see. Background and reference come last |
| UI and notifications | One purpose, the action and only the context it needs ([ui-copy.md](ui-copy.md)) |

This is a starting point. A library, a book and a list of links need different READMEs. Leave out any part that has nothing to say, and keep the order the project already uses when it works.

Say each thing once. Keep reference for experts and agents on its own page, and link to it.

## Soft limits

`--scan` counts words of prose. Code, links and comments do not count.

| Text | Limit | Mark |
|---|---:|---|
| README, whole file | 900 words | `long text` |
| README or guide, under one heading | 300 words | `long section` |
| Changelog, one entry | 40 words | `long entry` |

The scan has two more marks. `no quick start` means the README shows no command, and none of its headings or links lead to a first step. `code detail in release note` means the entry is about refactoring, source files or dependencies. Marks for sections that repeat each other and for openings such as "This section explains" are in [sentences.md](sentences.md).

Change a limit in `.sasake.json`. `0` turns that check off:

```json
{ "limits": { "readme": { "words": 1500, "section": 400 }, "docs": { "words": 2000 }, "changelog": { "entry": 60 } } }
```

## What a cut must keep

A limit never justifies losing something the reader needs. Go over it to keep:

- one complete example of the main task, ready to copy, in the README itself. A reader who has to open another page to finish that task has lost it
- facts, numbers, limits and conditions
- what the reader needs before starting
- migration steps and breaking changes, with the full list of who is affected. If the reader has two options, keep both
- security, privacy, payment and data loss warnings, and any mark that says a change is important
- legal text

Cut in this order: text that says the same thing twice, openings about the text itself, praise, then detail about how the code works. Move reference to a linked page before you delete it. After the cut, run `--compare` and check every dropped number, name and condition. If a change matters only to people who build on the project, such as a new minimum version of a dependency, keep it and say what they must do.

## Examples

A README opening:

| Before | After |
|---|---|
| Welcome to Tidy! This README explains what Tidy is. Tidy is a powerful tool built on a plugin system with a queue and a worker pool. | Tidy renames your photos by date. Run `npx tidy ~/Pictures` to see the new names. Nothing changes until you add `--write`. |
| Bu belgede Tidy'nin ne olduğu anlatılmaktadır. Tidy, kuyruk ve eklenti yapısı üzerine kurulu güçlü bir araçtır. | Tidy, fotoğraflarınızı tarihe göre adlandırır. Yeni adları görmek için `npx tidy ~/Pictures` komutunu çalıştırın. `--write` eklemeden hiçbir dosya değişmez. |

A changelog entry:

| Before | After |
|---|---|
| Refactored src/sync/queue.ts so that the retry logic runs in a worker. | Sync no longer stops when the connection drops. |
| Eşitleme kuyruğu refactor edildi ve yeniden deneme mantığı ayrı bir sürece taşındı. | Bağlantı kopunca eşitleme artık durmuyor. |

An entry that is right to keep long:

> **Breaking:** Node.js 18 is no longer supported. Install Node.js 20 or later before you update. If you cannot, stay on 2.x: it gets security fixes until June 2027.

## Ask the cold reader

For a README, a guide or a changelog, the [cold read](cold-read.md) also asks what the text is about and what the reader should do. If the reader cannot answer from the text, fix the order or add what is missing, even when every sentence sounds natural.
