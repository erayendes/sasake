"""Scan cases for check.py: every shape catches its "hit" sentences and leaves its "miss" ones.

    uv run --no-project --python 3.12 python -m unittest discover -s test -p "test_*.py"
"""
import json, os, sys, time, unittest
from pathlib import Path

os.environ.setdefault("SASAKE_TELEMETRY", "0")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills" / "sasake" / "scripts"))
import check  # noqa: E402


def labels(text, lang):
    return [label for label, _ in check.find(text, lang)]


def has(found, label):
    return any(l == label or l.startswith(label + ":") or l.startswith(label + " ") for l in found)


class ScanCases(unittest.TestCase):
    def test_installed_packs_include_every_case(self):
        for path in sorted((ROOT / "test" / "scan_cases").glob("*.json")):
            examples = check.packs.BUILTINS[path.stem].EXAMPLES
            for case in json.loads(path.read_text(encoding="utf-8")):
                with self.subTest(lang=path.stem, label=case["label"]):
                    for outcome in ("hit", "miss"):
                        self.assertLessEqual(set(case[outcome]), set(examples[case["label"]][outcome]))

    def test_cases(self):
        for path in sorted((ROOT / "test" / "scan_cases").glob("*.json")):
            lang = path.stem
            for case in json.loads(path.read_text(encoding="utf-8")):
                for text in case["hit"]:
                    with self.subTest(lang=lang, label=case["label"], hit=text):
                        self.assertTrue(has(labels(text, lang), case["label"]), labels(text, lang))
                for text in case["miss"]:
                    with self.subTest(lang=lang, label=case["label"], miss=text):
                        self.assertFalse(has(labels(text, lang), case["label"]), labels(text, lang))

    def test_long_lines_stay_linear_for_en_and_tr(self):
        for lang, sample in (("en", "word " * 15000), ("tr", "kelime " * 15000)):
            with self.subTest(lang=lang):
                started = time.monotonic()
                self.assertEqual(check.find(sample, lang), [])
                self.assertLess(time.monotonic() - started, 2.0)


if __name__ == "__main__":
    unittest.main()
