"""Paragraph, document and CLI checks for check.py --scan."""
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "sasake" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import check  # noqa: E402


class ScanTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def write(self, name, text):
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return str(path)

    def test_front_matter_skipped(self):
        path = self.write("SKILL.md", "---\nname: x\ndescription: One, two, three, four, five words in a long list.\n---\n\nBody text.\n")
        self.assertEqual([str(p) for p in check.texts(path)], ["Body text."])

    def test_paragraph_boundaries(self):
        path = self.write("guide.md", """The first
  line wraps.
# Settings
Open the menu.
- Select
  a color.
* Pick a size.
1. Save it.
2. Close the menu.

Done.
   > A quoted line.
   >> Another quote.
Next section.
| Name | Value |
Before code.
```python
print("skip")
```
After code.
~~~
skip this too
~~~
Last line.""")
        self.assertEqual(check.texts(path), [
            "The first line wraps.", "# Settings", "Open the menu.",
            "- Select a color.", "* Pick a size.", "1. Save it.", "2. Close the menu.",
            "Done.", "Next section.", "Before code.", "After code.", "Last line.",
        ])

    def test_json_values_are_separate_and_keep_newlines(self):
        data = {"title": "> Next", "lines": ["A\nB", {"status": "Ready"}, 1, None]}
        path = self.write("en.json", json.dumps(data))
        self.assertCountEqual(check.texts(path), ["> Next", "A\nB", "Ready"])

    def test_strength_counts_only_within_a_paragraph(self):
        shapes = [(r"red", "color", "ban"), (r"small", "size", "cap")]
        phrases = [(r"round", "circular", "cap")]
        path = self.write("sample.md", "Red.\n\nSmall.\n\nRound.\n\nSmall\nround.\n\nSmall red.")
        output = io.StringIO()
        with patch.dict(check.SHAPES, xx=shapes), patch.dict(check.PHRASES, xx=phrases):
            self.assertEqual(check.find("Small.", "xx"), [("size", "cap")])
            self.assertEqual(check.marks("Small.", "xx"), ["size"])
            with redirect_stdout(output):
                check.scan([path], "xx")
        self.assertEqual(output.getvalue().splitlines()[:-1], [
            f"{path}: color: Red.",
            f"{path}: size, stock phrase: round (try: circular): Small round.",
            f"{path}: color, size: Small red.",
        ])

    def test_infer_per_file_and_override_from_cli(self):
        text = ("The archive contains maps, notes, sketches, and a list of every address "
                "we visited during our trip to the coast last summer and the photos we took on the long drive back home.")
        ui = self.write("Demo.xcstrings", json.dumps({"message": text}))
        docs = self.write("README.md", text)

        def run(*args):
            return subprocess.run(
                [sys.executable, str(SCRIPTS / "check.py"), "--lang", "en", "--scan", ui, docs, *args],
                env={**os.environ, "SASAKE_TELEMETRY": "0"}, check=True,
                capture_output=True, encoding="utf-8",
            ).stdout

        auto = run()
        self.assertNotIn(f"{ui}: long sentence, many commas", auto)
        self.assertIn(f"{docs}: long sentence, many commas", auto)
        self.assertIn(f"{ui}: long sentence, many commas", run("--kind", "docs"))
        self.assertNotIn("long sentence, many commas", run("--kind", "ui"))

    def test_ui_excludes_long_sentence_before_counting_caps(self):
        path = self.write("Demo.strings", "A long line.")
        with patch.object(check, "find", return_value=[(check.LONG_SENTENCE, "ban"), ("size", "cap")]):
            with redirect_stdout(io.StringIO()) as output:
                check.scan([path], "en")
        self.assertIn("No marks.", output.getvalue())

    def test_document_warning_follows_paragraph_once_per_file(self):
        path = self.write("guide.md", "Start—here now.\n\n" + "Read this. " * 5)
        with redirect_stdout(io.StringIO()) as output:
            check.scan([path], "xx")
        lines = output.getvalue().splitlines()
        self.assertEqual(lines[:2], [
            f"{path}: dash: Start—here now.",
            f"{path}: same rhythm (sentence length CV 0.00)",
        ])
        self.assertTrue(lines[2].startswith("2 marked."))

    def test_scan_telemetry_kind(self):
        for args, expected in [([], "auto"), (["--kind", "store"], "store")]:
            argv = ["check.py", "--lang", "tr", "--scan", "private/README.md", *args]
            with patch.object(sys, "argv", argv), patch.object(sys, "stdout"), \
                    patch.object(check, "_telemetry_track") as track, patch.object(check, "scan"):
                check.main()
            track.assert_called_once_with("check_run", {
                "lang": "tr", "store": "false", "scan": "true", "kind": expected,
            })


class DocumentTests(unittest.TestCase):
    def test_turkish_endings_and_minimum(self):
        formal = ["Ayarlar burada bulunmaktadır.", "Veriler silinmektedir!",
                  "Paket indirilmekte.", "İşlem sürmekte.", "Kayıt yapılmakta."]
        self.assertEqual(check.doc_marks(formal[:4], "tr", None), [])
        self.assertEqual(check.doc_marks(formal, "en", None), [])
        self.assertEqual(check.doc_marks(formal, "tr", None), ["-mAktAdIr endings in 100% of sentences"])

    def test_density_requires_more_than_thirty_percent(self):
        for count in (2, 3, 4):
            with self.subTest(count=count):
                text = "Kayıt açılmaktadır. " * count + "Dosyayı açın. " * (10 - count)
                expected = ["-mAktAdIr endings in 40% of sentences"] if count == 4 else []
                self.assertEqual(check.doc_marks([text], "tr", "ui"), expected)

    def test_only_sentence_endings_count(self):
        text = ["Bir yedek bulunmaktadır.", "Kayıt sürmekte ancak bitmedi.",
                "Dosyayı açın.", "Ayarları seçin.", "Kaydı kapatın.",
                "“Uygulama çalışmaktadır.”", "`sürmektedir`", "1. Başlık"]
        self.assertEqual(check.doc_marks(text, "tr", None), [])

    def test_rhythm_minimum_variation_and_short_fields(self):
        same = ["Read the map."] * 5
        self.assertEqual(check.doc_marks(same, "en", "docs"), [])
        similar = same + ["Read the next map."]
        self.assertEqual(check.doc_marks(similar, "en", "docs"), ["same rhythm (sentence length CV 0.13)"])
        self.assertEqual(check.doc_marks(same + ["Read the map on the next page."], "en", None), [])
        for kind in ("ui", "store"):
            self.assertEqual(check.doc_marks(similar, "en", kind), [])

    def test_exact_rhythm_threshold_does_not_warn(self):
        # Four pairs of 7 and 13 words plus one of 10 give a sample stdev of 3.
        short = "The last train leaves at eight tonight."
        long = "The last train leaves the station at the end of the line tonight."
        middle = "The last train leaves the station at eight o'clock sharp."
        self.assertEqual(check.doc_marks([short, long] * 4 + [middle], "en", None), [])

    def test_code_quotes_and_headings_do_not_meet_sentence_minimum(self):
        text = ["Save.", "Close.", "Open.", "Print.", "Exit.", "`quit`.", "“Stop.”", "# Next.", "- Menu"]
        self.assertEqual(check.doc_marks(text, "en", None), [])

    def test_file_kind(self):
        cases = {
            "README.md": "readme", "CHANGELOG.md": "changelog",
            "fastlane/metadata/tr/description.txt": "store", "Localizable.xcstrings": "ui",
            "res/values/strings.xml": "ui", "locales/en.json": "ui",
            "docs/guide.md": "docs", "src/app.py": None,
            r"App\RES\values-tr\strings.xml": "ui", "en.stringsdict": "ui",
            "docs/README.tr.md": "readme", "metadata/tr/news.txt": "store",
            "store/labels.strings": "ui", "app-store/README.md": "store",
            "docs/release-notes.mdx": "changelog", "i18n/docs/page.mdx": "docs",
            "lib/app.arb": "ui", "translations/en.yml": "ui", "src/mylocales/en.json": None,
        }
        for path, expected in cases.items():
            with self.subTest(path=path):
                self.assertEqual(check.file_kind(path), expected)


if __name__ == "__main__":
    unittest.main()
