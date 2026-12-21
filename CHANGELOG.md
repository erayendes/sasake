# Changelog

## 0.4.0

- `--scan` shows the line number for each mark. `--format json` prints one JSON object for scripts, and `--format github` prints GitHub annotations.
- The exit code is 0 by default. With `--strict`, the command exits with 1 if the scan marks anything. It exits with 2 on a usage error.
- `--fix` replaces three dots with `…` and removes extra spaces in place. It never changes code, tables, JSON keys, dashes or quotes.
- `--rules FILE` adds your own patterns from a JSON list.
- `.sasake.json` in the repository root sets `lang`, `store`, `rules` and `skip` for the whole project.
- A GitHub Action (`uses: erayendes/sasake@v0.4.0`) checks every commit in a pull request, including commits made with `--no-verify`. It also scans the changed user-facing files.
- pre-commit hooks: `sasake-commit-msg` runs the commit gate, and `sasake-scan` marks sentences in staged files.
- When the gate blocks a commit, it lists the missing steps and shows an example line for each one.
- The scan skips YAML front matter at the top of a file.

## 0.3.0

- `--scan` flags many more patterns in English and Turkish. The full list is in `references/sentences.md`. For each pattern, the scan must flag certain test sentences and leave plain sentences alone.
- The scan flags stock phrases that have a shorter version, such as "in order to", "due to the fact that" and "şunu belirtmek gerekir ki". It shows the simpler wording next to each phrase.
- The scan checks each paragraph as a whole. A weak pattern (Cap) counts only if the scan flags another match in the same paragraph. A single "There are" no longer triggers a warning on its own.
- The scan also checks the whole file for two things. It flags files where every sentence is about the same length, or where too many Turkish sentences end in -mektedir or -maktadır.
- Quote blocks (`>`) are skipped like code and tables.
- Use `--kind readme|changelog|store|ui|docs` to set the text type. By default, the scan uses the file path to find the type. It skips both length checks for UI strings and the rhythm check for store text.
- Python tests for the scan run in CI: `npm run test:py`.
