# sasake in Helix, Sublime Text and Emacs

These editors can start a language server from a command, so sasake needs no plugin of its own. Each setup below runs `npx -y sasake lsp`, which needs Node.js 18 or later and [uv](https://docs.astral.sh/uv/). For Neovim, see [neovim.lua](neovim.lua). For VS Code, see [vscode.md](vscode.md).

From a clone of the repository, you can start it with `uv run -q <clone>/skills/sasake/scripts/check.py --lsp` instead.

## Helix

Add this to `languages.toml`:

```toml
[language-server.sasake]
command = "npx"
args = ["-y", "sasake", "lsp"]

[[language]]
name = "markdown"
language-servers = ["marksman", "sasake"]
```

Helix has no way to add a server to the default list, so list each server you use for Markdown, then `sasake`. Drop `marksman` if you do not use it.

## Sublime Text

Install the [LSP](https://lsp.sublimetext.io/) package. Then open Preferences > Package Settings > LSP > Settings and add this to `clients`:

```json
{
  "clients": {
    "sasake": {
      "enabled": true,
      "command": ["npx", "-y", "sasake", "lsp"],
      "selector": "text.html.markdown | text.plain"
    }
  }
}
```

## Emacs

Emacs 29 and later have Eglot built in. Add this to `init.el`:

```elisp
(with-eval-after-load 'eglot
  (add-to-list 'eglot-server-programs
               '((markdown-mode text-mode) . ("npx" "-y" "sasake" "lsp"))))
```

Then run `M-x eglot` in a Markdown or text buffer.

## What you see

The marks are the same in every editor: each paragraph the scan flags gets a mark on its first line, with its labels, such as `contrast; dash`. The server reads `lang`, `packs` and `skip` from the nearest `.sasake.json` above the file. Without one, it checks the text as English.
