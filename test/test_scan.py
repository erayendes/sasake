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


def scan(text, lang):
    return list(check.scan_groups(check._paragraphs(text), lang, None, check.SHAPES))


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

    def test_negation_lists_and_leading_contrast_warn_alone(self):
        for lang, text, label in (
            ("en", "No ads, no tracking.", "negation list"),
            ("en", "No detector promises. No invented details.", "negation list"),
            ("tr", "Reklam yok, abonelik yok.", "negation list"),
            ("tr", "Reklam yok. Abonelik yok.", "negation list"),
            ("en", "Not artificial disguise, but honest assistance.", "contrast"),
            ("tr", "Sadece bir uygulama değil, aynı zamanda bir rehber.", "contrast"),
        ):
            with self.subTest(text=text):
                self.assertEqual(scan(text, lang), [(text, {label: "ban"})])

    def test_negative_endings_need_another_mark_in_the_same_paragraph(self):
        for lang, text, label, other, other_label in (
            ("en", "Honest assistance, not artificial disguise.", "contrast", "Just tap Save.", "filler word"),
            ("tr", "Dürüst yardım, yapay gizleme değil.", "contrast", "Kurulum basittir ve ücretsizdir.", "repeated copula"),
            ("en", "The options come from the selected item, no guessing.", "short negative tail",
             "Just tap Save.", "filler word"),
        ):
            with self.subTest(text=text):
                self.assertEqual(check.find(text, lang), [(label, "cap")])
                self.assertEqual(scan(text, lang), [])
                self.assertEqual(scan(text + "\n\n" + other, lang), [])
                paragraph = text + " " + other
                self.assertEqual(scan(paragraph, lang), [(paragraph, {label: "cap", other_label: "cap"})])

    def test_plain_corrections_and_separate_absences_stay_quiet(self):
        for lang, text in (
            ("en", "Use the app password, not your account password."),
            ("en", "Free, no account needed."),
            ("en", "Just press Save, no matter what."),
            ("tr", "Uygulama parolası, hesap parolası değil."),
            ("tr", "Yükleme yavaş, ama durmuş değil."),
            ("tr", "Ücretsiz, üyelik şartı yok."),
            ("en", "No ads.\n\nNo tracking."),
            ("tr", "Reklam yok.\n\nAbonelik yok."),
        ):
            with self.subTest(text=text):
                self.assertEqual(scan(text, lang), [])

    def test_long_lines_stay_linear_for_en_and_tr(self):
        for lang, sample in (("en", "word " * 15000), ("tr", "kelime " * 15000)):
            with self.subTest(lang=lang):
                started = time.monotonic()
                self.assertEqual(check.find(sample, lang), [])
                self.assertLess(time.monotonic() - started, 2.0)


if __name__ == "__main__":
    unittest.main()
