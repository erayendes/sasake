# Hooks and the commit gate

Rules in a prompt get lost in long sessions. The hooks keep them in place:

| Hook | When | What |
|---|---|---|
| Prompt | You ask for a changelog, What's New, README, store text, UI copy, a translation | Brings the skill into context |
| Edit | The agent writes a user-facing file, or a store/listing MCP tool | Short reminder with the exact command |
| Store write | An MCP tool is about to send store text: metadata, What's New, localizations | Asks you to confirm, and lists the evidence you should see first |
| Commit | `git commit` changes user-facing files and the message has no `Word choice` block or no `Cold read` line | Holds the commit and lists each missing step, with an example line |

Run `npx sasake check-msg FILE` to test a commit message before you commit. It reads the message from standard input if you give no file. Each `Word choice` block needs at least one line under it. The `Cold read` line needs a real result. It does not pass with "pending" or "TBD", without a score, or with a score above 50.

A commit that changes no wording, such as a typo fix, a new link or a version bump, passes with `Word choice: none (typo fix)` and `Cold read: none (typo fix)`. Do not skip the gate with `--no-verify`. The [GitHub Action](install.md#github-action) checks every commit again on the server.

Text that an MCP tool sends to App Store Connect, Google Play or a CMS never goes through a commit. So the Store write hook stops before the call and asks you. The question lists what the agent should have shown you for that exact text: the `Word choice` block, each field's length against its limit from [references/store.md](../skills/sasake/references/store.md), the `--kind store` scan and the `Cold read` line. Tools that only read pass with no question. In Codex, this hook does not ask yet; the Edit reminder still runs after the call.

## User-facing files

The hooks treat these as user-facing: `README*`, `CHANGELOG*`, release notes, What's New, `fastlane/metadata/`, `.xcstrings`, `.strings`, `strings.xml`, `.arb`, `.po`, `.xliff`, `locales/`, `i18n/`, `l10n/`, `docs/**/*.md`.

## Evidence in the changelog

The `Word choice` lines are already in your commits. [git-cliff](https://git-cliff.org) can copy them into the changelog, under each change. Add this to the `body` template in `cliff.toml` (git-cliff 2.0 or later):

```toml
[changelog]
body = """
{% for group, commits in commits | group_by(attribute="group") %}
### {{ group | upper_first }}
{% for commit in commits %}
- {{ commit.message | split(pat="\n") | first | trim }}
{%- for line in commit.raw_message | split(pat="\n") %}
{%- set l = line | trim %}
{%- if l is starting_with("Word choice") or l is starting_with("Kelime seçimi") or (l is starting_with("- ") and "→" in l) %}
  {{ "  " ~ l }}
{%- endif %}
{%- endfor %}
{%- endfor %}
{% endfor %}
"""
```

Each entry then shows the words that changed and why:

```markdown
- Shorter store text
  Word choice (en):
  - utilize → use (3.75 → 5.81)
```

The template keeps the `Word choice` heading and each line with an arrow. git-cliff removes the spaces at the start of each template line, so the indent is written inside the braces: `{{ "  " ~ l }}`. Edit the `if` line to keep other lines too, such as `Cold read`.
