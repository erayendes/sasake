# sasake in VS Code

sasake has no VS Code extension of its own. Its language server works with any extension that can start a language server from a command. Search the Marketplace for "generic LSP client" and pick one that lets you set the command, its arguments and the languages.

You need Node.js 18 or later and [uv](https://docs.astral.sh/uv/).

## Settings

Set these in the extension's settings:

| Setting | Value |
|---|---|
| Command | `npx` |
| Arguments | `-y`, `sasake`, `lsp` |
| Languages | `markdown`, `plaintext` |

From a clone of the repository, you can use `uv` as the command with the arguments `run`, `-q`, `<path to the clone>/skills/sasake/scripts/check.py` and `--lsp`.

The names of these settings differ from one extension to the next. Check its README for the exact keys.

## What you see

Each paragraph the scan flags gets a mark on its first line. The message lists the labels, such as `contrast; dash`. A paragraph with a `ban` mark shows a warning. A paragraph with only `cap` marks shows an information mark.

The server reads `lang`, `packs` and `skip` from the nearest `.sasake.json` above the file. Without one it checks the text as English. Files that match `skip` get no marks.

To check that the server starts, run `npx -y sasake lsp` in a terminal. It waits for input and prints nothing. Press Ctrl+C to stop it.
