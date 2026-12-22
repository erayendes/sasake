# Release

1. Set the version in `package.json`, `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json` and `CITATION.cff`. Update `date-released` in `CITATION.cff` too.
2. Update the version tags in [docs/install.md](../docs/install.md) (`erayendes/sasake@v…` and `rev: v…`).
3. Add the version to `CHANGELOG.md`.
4. Open a pull request and wait for CI on all three systems. Merge it.
5. On `main`, run both test suites, then tag the merge commit. A `v*` tag cannot be moved or deleted once it is pushed.

   ```bash
   git tag -a v1.2.3 -m "sasake 1.2.3"
   git push origin v1.2.3
   ```

6. Remove the compiled Python files that the tests leave behind. npm packs them even though git ignores them.

   ```bash
   find skills -name __pycache__ -type d -prune -exec rm -r {} +
   npm pack --dry-run
   ```

   The list must not show a `.pyc` file.
7. Publish with `npm publish`. npm does not accept the same version number twice.
8. Create the GitHub release from the changelog section:

   ```bash
   gh release create v1.2.3 --verify-tag --latest --title "sasake 1.2.3" --notes-file NOTES.md
   ```

9. Update your own copy with `claude plugin marketplace update sasake` and `claude plugin update sasake@sasake`.
