"""Readability scores for English and Turkish prose."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "sasake" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import check  # noqa: E402

EN = "Rabbits eat carrots. Kittens drink milk."
TR = "Işıklar söndü. Çocuklar evlerine döndü."


class Readability(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / ".git").mkdir()
        (self.root / "en.md").write_text(EN, encoding="utf-8")
        (self.root / "tr.md").write_text(TR, encoding="utf-8")

    def cli(self, *args, code=0):
        result = subprocess.run(
            [sys.executable, str(SCRIPTS / "check.py"), "--readability", *args],
            cwd=self.root, env={**os.environ, "SASAKE_TELEMETRY": "0"},
            capture_output=True, encoding="utf-8",
        )
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result.stdout

    def test_flesch(self):
        # 2+1+2 and 2+1+1 syllables. 206.835 - 1.015 * 6/2 - 84.6 * 9/6 = 76.89.
        self.assertAlmostEqual(check.readability([EN], "en"), 76.89, delta=1)
        self.assertEqual(self.cli("en.md"), "Readability (en): 77\n")

    def test_adjacent_turkish_vowels_and_english_silent_e(self):
        self.assertEqual(check.readability(["Saat kaç?"], "tr"), round(198.825 - 40.175 * 3 / 2 - 2.61 * 2))
        self.assertEqual(check.readability(["Save the file."], "en"), round(206.835 - 1.015 * 3 - 84.6))
        self.assertEqual(check.readability(["Make a table."], "en"), round(206.835 - 1.015 * 3 - 84.6 * 4 / 3))

    def test_atesman(self):
        # 3+2 and 3+4+2 syllables. 198.825 - 40.175 * 14/5 - 2.610 * 5/2 = 79.81.
        self.assertAlmostEqual(check.readability([TR], "tr"), 79.81, delta=1)
        self.assertEqual(self.cli("tr.md", "--lang", "tr"), "Readability (tr): 80\n")

    def test_two_files_in_project_language(self):
        (self.root / ".sasake.json").write_text('{"lang":"tr"}', encoding="utf-8")
        (self.root / "new.md").write_text("Çocuklar döndü.", encoding="utf-8")
        self.assertEqual(self.cli("tr.md", "new.md"), "Readability (tr): 80 → 93\n")
        self.assertEqual(self.cli("en.md", "--lang", "en"), "Readability (en): 77\n")

    def test_only_prose_counts(self):
        (self.root / "mixed.md").write_text(
            EN + "\n```python\nprint('extra syllables')\n```\n"
            "| Description | Count |\n| --- | --- |\n| Vegetables | 12 |\n",
            encoding="utf-8")
        self.assertEqual(self.cli("mixed.md"), "Readability (en): 77\n")

    def test_usage_errors(self):
        (self.root / "empty.md").write_text("```\nno prose\n```", encoding="utf-8")
        for args in [(), ("empty.md",), ("missing.md",), ("en.md", "--lang", "fr"),
                     ("en.md", "en.md", "en.md"), ("en.md", "--fix"), ("en.md", "--scan", "en.md")]:
            with self.subTest(args=args):
                self.cli(*args, code=2)

    def test_telemetry_has_only_fixed_values(self):
        argv = ["check.py", "--readability", str(self.root / "tr.md"), "--lang", "tr"]
        with patch.object(sys, "argv", argv), patch.object(sys, "stdout"), \
                patch.object(check, "_telemetry_track") as track:
            self.assertEqual(check.main(), 0)
        track.assert_called_once_with("check_run", {
            "lang": "tr", "store": "false", "scan": "false", "readability": "true",
        })
        payload = check._telemetry_build_payload("check_run", {"scan": "true"}, client_id="test")
        self.assertEqual(payload["events"][0]["params"]["readability"], "false")


if __name__ == "__main__":
    unittest.main()
