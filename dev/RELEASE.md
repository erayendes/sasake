# Release

1. Run `npm run set-version -- 1.2.3`. It writes the version into every file that carries it and sets `date-released` in `CITATION.cff` to today. CI checks that the files agree.
2. Add the version to `CHANGELOG.md`.
3. Open a pull request to `main` and wait for CI. It runs on Ubuntu and Windows. Start the macOS run by hand:

   ```bash
   gh workflow run ci.yml --ref release/1.2.3
   ```

4. Merge the pull request. On `main`, run both test suites, then tag the merge commit. **Pushing the tag publishes the release:** [publish.yml](../.github/workflows/publish.yml) runs the Node.js tests, publishes to npm and opens the GitHub release. You cannot move or delete a `v*` tag after you push it, and npm does not accept the same version number twice.

   ```bash
   git tag -a v1.2.3 -m "sasake 1.2.3"
   git push origin v1.2.3
   ```

5. The workflow writes the GitHub release notes from the pull request titles. Replace them with the changelog section:

   ```bash
   gh release edit v1.2.3 --title "sasake 1.2.3" --notes-file NOTES.md
   ```

6. Update your own copy with `claude plugin marketplace update sasake` and `claude plugin update sasake@sasake`.
