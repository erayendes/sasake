-- sasake in Neovim 0.11 or later.
-- Copy this into your init.lua.
--
-- The server scans Markdown and text files as you type and marks each paragraph the scan flags.
-- It reads `lang`, `packs` and `skip` from the nearest .sasake.json; without one it checks English.
-- It needs Node.js 18 or later and uv (https://docs.astral.sh/uv/).

vim.lsp.config('sasake', {
  -- From a clone of the repository, use this instead:
  -- cmd = { 'uv', 'run', '-q', '/path/to/sasake/skills/sasake/scripts/check.py', '--lsp' },
  cmd = { 'npx', '-y', 'sasake', 'lsp' },
  filetypes = { 'markdown', 'text' },
  root_markers = { '.sasake.json', '.git' },
})

vim.lsp.enable('sasake')

-- A paragraph with a ban mark is a warning; one with only cap marks is information. To see the label next to the line:
-- vim.diagnostic.config({ virtual_text = true })
