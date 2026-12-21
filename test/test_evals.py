"""Exercise the measurement CLI on small fixtures and enforce the repository limit."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

EVALS = Path(__file__).resolve().parents[1] / "evals"
sys.path.insert(0, str(EVALS))
import scan_eval  # noqa: E402
import run_models  # noqa: E402


def example(case_id, split, kind, text, expected):
    return {"id": case_id, "split": split, "lang": case_id[:2], "kind": kind,
            "input": text, "expected": expected, "keep": []}


def clean(case_id, text, kind="docs"):
    return {"id": case_id, "lang": case_id[:2], "kind": kind, "text": text,
            "source": "written for this set"}


class ScanEval(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.cases = [
            example("en-1", "tune", "docs", "Utilize this — now.\n\nUtilize it.", ["stock phrase"]),
            example("en-2", "tune", "docs", "Just wait.\n\nIt was sent.", ["passive voice"]),
            example("en-3", "tune", "readme", "Click here", ["meaningless link text", "contrast"]),
            example("en-4", "test", "ui", "It was sent just now.", ["passive voice", "filler word"]),
            example("tr-1", "test", "ui", "Hata!", ["error without cause"]),
        ]
        self.clean = [clean("en-a", "Wait."), clean("en-b", "Just wait."), clean("tr-a", "Bekleyin.")]

    def cli(self, *options, limit=0.1, code=0):
        for name, data in [
            ("evals.json", {"version": 1, "cases": self.cases}),
            ("adversarial.json", {"version": 1, "limit": limit, "cases": self.clean}),
        ]:
            (self.root / name).write_text(json.dumps(data), encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(EVALS / "scan_eval.py"), "--evals", "evals.json",
             "--adversarial", "adversarial.json", *options],
            cwd=self.root, capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout

    def test_reject_duplicate_ids_split_leaks_and_missing_facts(self):
        for edit in ({"id": "en-1"}, {"input": self.cases[0]["input"]}, {"keep": None}):
            with self.subTest(edit=edit):
                self.cases.append({**example("en-5", "test", "docs", "A draft.", []), **edit})
                self.cli(code=2)
                self.cases.pop()

    def test_paired_comparison_excludes_incomplete_pairs(self):
        cases = [example("en-5", "test", "docs", "Utilize 6 pens.", ["stock phrase"]),
                 example("en-6", "test", "docs", "Utilize ink.", ["stock phrase"])]
        cases[0]["keep"] = ["6"]
        rows = []
        for case, condition, output in [(cases[0], "with", "Use 6 pens."), (cases[0], "without", "Add—ink."),
                                         (cases[1], "with", "Use ink."), (cases[1], "without", None)]:
            row = dict(model="codex:sample", condition=condition, lang="en", case=case["id"], ok=bool(output))
            if output:
                row.update(run_models.score(scan_eval.check, case, output))
            rows.append(row)
        report = run_models.table(rows, [("codex", "sample")], cases)
        self.assertIn("Recall", report)
        self.assertIn("Precision", report)
        self.assertIn("Damage", report)
        self.assertIn("| codex:sample | with | en | 1 | 0.0% | 0.0% |", report)
        self.assertIn("| codex:sample | without | en | 1 | 100.0% | 100.0% |", report)
        self.assertIsNone(run_models.readability(scan_eval.check, "~~~\ncode\n~~~", "en"))

    def test_label_counts_by_language_and_split(self):
        report = json.loads(self.cli("--json"))
        rows = {(r["lang"], r["split"]): r for r in report["scores"]}
        self.assertEqual(set(rows), {("en", "tune"), ("en", "test"), ("tr", "test")})
        # Two correct labels, one unexpected dash, two missed labels.
        tune = rows["en", "tune"]
        self.assertEqual(tune["recall"], 2 / 4)
        self.assertEqual(tune["precision"], 2 / 3)
        self.assertEqual(rows["en", "test"]["matched"], 2)
        self.assertEqual(rows["tr", "test"]["matched"], 1)
        self.assertEqual(report["adversarial"]["false_alarm_rate"], 0)
        text = self.cli()
        self.assertIn("recall 50.00% (2/4)", text)
        self.assertIn("precision 66.67% (2/3)", text)
        self.assertIn("false-alarm rate 0.00% (0/3)", text)

    def test_false_alarm_per_case_and_limit_inclusive(self):
        self.clean[0] = clean("en-a", "Utilize this — now.\n\nClick here")
        adv = json.loads(self.cli("--json", code=1))["adversarial"]
        self.assertEqual(adv["false_alarm_rate"], 1 / 3)
        self.assertEqual(adv["by_lang"]["en"]["false_alarm_rate"], 1 / 2)
        self.assertEqual(adv["by_lang"]["tr"]["false_alarm_rate"], 0)
        self.assertIn("en-a", self.cli(limit=1 / 3))

    def test_document_marks_follow_kind_profile(self):
        rhythm = "Cats run. Dogs bark. Birds fly. Fish swim. Owls hoot. Mice hide."
        self.clean = [clean("en-doc", rhythm), clean("en-ui", rhythm, "ui")]
        adv = json.loads(self.cli("--json", code=1))["adversarial"]
        self.assertEqual(adv["by_lang"]["en"]["ids"], ["en-doc"])


class RepositoryGate(unittest.TestCase):
    def test_scan_precision_and_recall(self):
        rows = scan_eval.scores(scan_eval.load(EVALS / "evals.json")["cases"])
        self.assertEqual(len(rows), 4)
        for row in rows:
            self.assertEqual(row["precision"], 1, row)
            target = 1 if row["split"] == "tune" else {"en": 16 / 18, "tr": 20 / 22}[row["lang"]]
            self.assertGreaterEqual(row["recall"], target, row)

    def test_adversarial_limit(self):
        path = EVALS / "adversarial.json"
        if not path.exists():
            self.skipTest("evals/adversarial.json is missing. Add the reviewed cases to run the false-alarm gate.")
        adv = scan_eval.adversarial_metrics(scan_eval.load(path))
        self.assertEqual(adv["false_alarms"], 0, adv["by_lang"])
        self.assertLessEqual(adv["false_alarm_rate"], adv["limit"], adv["by_lang"])


if __name__ == "__main__":
    unittest.main()
