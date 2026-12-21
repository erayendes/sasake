# Evals

These files measure two things: how well the scan finds machine-like sentences, and whether a model writes plainer text when it has the sasake skill.

| File | What it holds |
|---|---|
| `evals.json` | Texts with machine-like sentences, in English and Turkish, with the scan labels each one should get and the facts a rewrite must keep. |
| `adversarial.json` | Plain, well-written texts that should get no scan marks. `limit` is the highest share of these texts that may get a mark. |
| `scan_eval.py` | Runs the scan on both files and prints recall, precision and the false-alarm rate. Free and deterministic; CI runs it. |
| `run_models.py` | Asks two model families to rewrite the test texts, once with the skill and once without, and scores each rewrite. Costs model calls; run it by hand. |
| `RESULTS.md` | Dated results with model names. |

## evals.json

```json
{"version": 1, "cases": [
  {"id": "en-001", "split": "tune", "lang": "en", "kind": "store",
   "input": "Whether you're a student or a busy professional, ...",
   "expected": ["stock phrase", "contrast"],
   "keep": ["Notely", "iPhone", "iCloud"]}
]}
```

- `split`: about 70% of the cases are `tune` and 30% are `test`. Change the patterns while you look at `tune` cases only. The `test` cases show how the patterns do on texts they were not tuned on, and `run_models.py` uses only those.
- `kind`: `readme`, `changelog`, `store`, `ui` or `docs`. The scan uses the profile for that kind, as `--kind` does.
- `expected`: the labels from `check.find` in `skills/sasake/scripts` (`patterns_en.py`, `patterns_tr.py` and `check.py`). Every stock phrase counts as `stock phrase`. A weak (cap) label is listed only when the paragraph has a second mark, because the scan reports it only then.
- `keep`: the numbers, names and conditions that a rewrite must keep. `run_models.py` counts each one that is missing from a rewrite as a meaning error.

A few `test` cases hold a real machine-like sentence that the scan does not catch yet (for example "doesn't just" in `en-030`, "kalmadık" in `tr-025`). They stay in the set so that recall shows what the scan misses.

## adversarial.json

```json
{"version": 1, "limit": 0.10, "cases": [
  {"id": "adv-en-001", "lang": "en", "kind": "ui", "text": "Save changes",
   "source": "written for this set (MIT, same as this repository)"}
]}
```

Every text says where it comes from in `source`. Only add texts you may share: public domain (for example US government plain-language pages), CC BY or CC BY-SA with the attribution in `source`, this repository's own reviewed docs, or texts written for this set. Never copy copyrighted text.

## Run the scan eval

```bash
SASAKE_TELEMETRY=0 uv run -q --no-project --python 3.12 python evals/scan_eval.py
SASAKE_TELEMETRY=0 uv run -q --no-project --python 3.12 python evals/scan_eval.py --json
```

It prints recall and precision for each language and split, and the false-alarm rate on `adversarial.json`. It exits with 1 when the false-alarm rate is above `limit`.

## Run the model comparison

`run_models.py` sends each `test` case to every model twice: once with `skills/sasake/SKILL.md` and `references/sentences.md` in the prompt, once without. The rest of the prompt is the same. Each rewrite gets:

- **Marks per text:** labels the scan still finds, with the same rules as `--scan`.
- **Meaning errors:** facts the rewrite added (from `check.py --compare`) plus `keep` facts it lost.
- **Meaning warnings:** the warnings from `--compare`: dropped names or numbers, and changed negation or modal verbs.
- **Readability change:** the score of the rewrite minus the score of the input (Flesch Reading Ease for English, Ateşman for Turkish; higher is easier).

Look at the plan first. A dry run makes no calls:

```bash
python3 evals/run_models.py --dry-run --limit 2
```

Then run it:

```bash
python3 evals/run_models.py --models claude:sonnet,codex:gpt-6.2-sol
python3 evals/run_models.py --claude-config-dir ~/.claude-eval --codex-home ~/.codex-eval --limit 5
```

- It calls `claude -p --output-format json` and `codex exec --json`, so you need both CLIs installed and signed in. `--claude-config-dir` sets `CLAUDE_CONFIG_DIR` and `--codex-home` sets `CODEX_HOME`; without them, the script keeps the current values.
- Claude runs with `--safe-mode` and no tools, so an installed sasake plugin does not leak into the "without" runs. Codex has no such switch: use a `CODEX_HOME` where sasake is not installed. Both run in an empty temporary folder, out of reach of this repository.
- Raw outputs, `results.json` and `table.md` go to `evals/out/<date>/`. Add this line to the repository's `.gitignore` so they stay out of git:

  ```
  /evals/out/
  ```

- **Cost:** a full run makes 2 calls for each `test` case and each model. With 20 test cases and 2 models that is 80 calls. Half of them carry the skill text, about 19 KB. Run it by hand before a release. It never runs in CI and refuses to start when `CI` is set.

Copy the printed table into `RESULTS.md` with the date and the exact model names.
