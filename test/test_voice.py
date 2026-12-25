"""Local measurements for the optional voice note."""
import json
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

SAMPLE = ("I'll bring the well-worn charts — you bring lunch! We’ve booked a room (upstairs). "
          "I think you'll like it. It's quiet – we can talk.")
DRAFT = ("We reached the old wooden bridge just before the sun came up. "
         "You took a picture. Then we went home.")


class Voice(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / ".git").mkdir()
        self.write(SAMPLE, DRAFT)

    def write(self, sample, draft):
        for name, text in (("sample.md", sample), ("draft.md", draft)):
            (self.root / name).write_text(text, encoding="utf-8")

    def cli(self, *args, code=0):
        result = subprocess.run(
            [sys.executable, "-S", str(SCRIPTS / "check.py"), "--voice", *args],
            cwd=self.root, env={**os.environ, "SASAKE_TELEMETRY": "0"},
            capture_output=True, encoding="utf-8",
        )
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result.stdout

    def report(self, *args):
        return json.loads(self.cli("sample.md", "draft.md", "--format", "json", *args))

    def test_json_counts_and_no_verdict(self):
        self.assertEqual(self.report(), {"version": 1, "lang": "en", "sample": {
            "words": 24, "sentences": 4, "words_per_sentence": 6, "shortest": 5, "longest": 9,
            "contractions_per_100": 16.7, "dashes": 2, "parentheses": 1, "exclamation_marks": 1,
            "i": 2, "we": 2, "you": 2,
        }, "draft": {
            "words": 20, "sentences": 3, "words_per_sentence": 6.7, "shortest": 4, "longest": 12,
            "contractions_per_100": 0, "dashes": 0, "parentheses": 0, "exclamation_marks": 0,
            "i": 0, "we": 2, "you": 1,
        }})

    def test_side_by_side(self):
        rows = [" ".join(line.split()) for line in self.cli("sample.md", "draft.md").splitlines()]
        self.assertEqual(rows, [
            "sample draft", "words per sentence 6 6.7", "shortest sentence 5 4", "longest sentence 9 12",
            "contractions per 100 words 16.7 0", "dashes 2 0", "parentheses 1 0", "exclamation marks 1 0",
            "I 2 0", "we 2 2", "you 2 1",
        ])

    def test_excludes_markup_from_words_sentences_and_punctuation(self):
        extra = ("---\ntitle: We won't count!\n---\n# We won't count!\n"
                 "~~~\nI will (we will)!\n~~~\n| I | You |\n|---|---|\n| We | You |\n"
                 "    I won't count!\n\n")
        inline = ("`I'm here!` <code>You're here!</code> [We're here!](docs/you_(we)) "
                  "![I](img.png) [we][you] https://example.org/you")
        self.write(extra + SAMPLE.replace("charts", "charts " + inline) + "\n\n[you]: /we", SAMPLE)
        result = self.report()
        self.assertEqual(result["sample"], result["draft"])

    def test_link_and_code_blocks_leave_the_surrounding_sentences_intact(self):
        sample = DRAFT.replace("up.", "up https://example.org/you.")
        sample = sample.replace("picture", 'picture <a href="/we"><em>I will!</em></a>')
        self.write("<pre>\n\nWe shouldn't measure this!\n\n</pre>\n\n" + sample, DRAFT)
        result = self.report()
        self.assertEqual(result["sample"], result["draft"])

    def test_reference_links_keep_prose_on_the_next_line(self):
        sample = DRAFT.replace("bridge", "bridge [we]")
        self.write('[We]: guide.md "You and I!"\n' + sample, DRAFT)
        result = self.report()
        self.assertEqual(result["sample"], result["draft"])

    def test_english_apostrophes_and_dashes(self):
        self.write("Nora's clock struck nine. O’Neill’s dog slept on the well-worn mat. "
                   "The notes on pages 3–5 list the owners' addresses.",
                   "Don't take the blue path. You’re near the river now. "
                   "We can't cross here -- let's take the next stone bridge.")
        result = self.report()
        self.assertEqual(result["sample"]["contractions_per_100"], 0)
        self.assertEqual(result["sample"]["dashes"], 0)
        self.assertEqual(result["draft"]["contractions_per_100"], 20)
        self.assertEqual(result["draft"]["dashes"], 1)

    def test_pronouns_and_contractions_are_whole_words(self):
        self.write("I'm sure we'd have heard. You've seen who's at the door. "
                   "The young woman said she’d call and I believed her.",
                   "Iris took the west path. The young twins waited for their parents. "
                   "The teacher’s bicycle was still outside the school.")
        result = self.report()
        self.assertEqual([result["sample"][k] for k in ("i", "we", "you")], [2, 1, 1])
        self.assertEqual(result["sample"]["contractions_per_100"], round(500 / 21, 1))
        for key in ("i", "we", "you", "contractions_per_100"):
            self.assertEqual(result["draft"][key], 0)

    def test_project_turkish_pronouns_and_siz_endings(self):
        (self.root / ".sasake.json").write_text('{"lang":"tr-TR"}', encoding="utf-8")
        self.write("Ben bu sabah yola çıktım. BİZ iki gece orada kaldık. SİZ de kıyıdan yürüyebilirsiniz. "
                   "Hazır mısınız? İsterseniz size yolu göstereyim.",
                   "Adınız ve soyadınız ilk satırda yazıyor. Sınırsız erişim için giriş yapın. "
                   "Deniz bugün çok sessiz. İzmir’in kıyılarını yarın birlikte gezeceğiz.")
        result = self.report()
        self.assertEqual(result["lang"], "tr")
        for key, count in (("ben", 1), ("biz", 1), ("siz", 5)):
            self.assertEqual(result["sample"][key], count)
            self.assertEqual(result["draft"][key], 0)
        self.assertNotIn("contractions_per_100", result["sample"])
        self.assertIn("you", self.report("--lang", "en-US")["draft"])

    def test_turkish_cases_and_ambiguous_endings(self):
        self.write("Bize bu sabah bir mektup geldi. Sizinle geçen hafta orada karşılaştık. "
                   "Bana göre bu yolu seçerseniz eve daha erken varırsınız.",
                   "Adresiniz ve telefon numaranız aynı kaldı. Sesiniz biraz kısık geliyor. "
                   "Şansınız yaver giderse bu masanız da yarın sabah hazır olur.")
        result = self.report("--lang", "tr")
        self.assertEqual([result["sample"][k] for k in ("ben", "biz", "siz")], [1, 1, 3])
        self.assertEqual([result["draft"][k] for k in ("ben", "biz", "siz")], [0, 0, 0])

    def test_other_languages_only_show_common_rows(self):
        result = self.report("--lang", "fr")
        for side in ("sample", "draft"):
            self.assertEqual(set(result[side]), {"words", "sentences", "words_per_sentence", "shortest",
                                                 "longest", "dashes", "parentheses", "exclamation_marks"})

    def test_short_files_are_independent_and_exit_zero(self):
        for short in ("", "Go. Now. Run.", DRAFT.replace("old ", ""), DRAFT.replace("up.", "up,"),
                      "word " * 24, "```\n" + DRAFT + "\n```"):
            with self.subTest(short=short):
                self.write(short, DRAFT)
                result = self.report()
                self.assertIn("too short to measure", result["sample"]["message"])
                self.assertNotIn("words_per_sentence", result["sample"])
                self.assertEqual(result["draft"]["longest"], 12)
        self.write(DRAFT, "Stop.")
        text = self.cli("sample.md", "draft.md")
        self.assertIn("draft is too short to measure", text)
        self.assertIn("6.7", text)
        self.write("", "")
        self.assertEqual(self.cli("sample.md", "draft.md").count("too short to measure"), 2)

    def test_no_telemetry_or_word_lookup(self):
        argv = ["check.py", "--voice", str(self.root / "sample.md"), str(self.root / "draft.md")]
        with patch.object(sys, "argv", argv), patch.object(sys, "stdout"), \
                patch.object(check, "_telemetry_track") as track, patch.object(check, "fetch") as fetch, \
                patch.object(check, "zipf") as zipf:
            self.assertEqual(check.main(), 0)
        track.assert_not_called()
        fetch.assert_not_called()
        zipf.assert_not_called()

    def test_usage_errors(self):
        for args in [(), ("sample.md",), ("sample.md", "missing.md"),
                     *[("sample.md", "draft.md", *other) for other in [
                         ("draft.md",), ("--readability", "sample.md"), ("--scan", "draft.md"),
                         ("--format", "github"), ("--fix",), ("--strict",), ("--kind", "ui"), ("--rules", "x")]]]:
            with self.subTest(args=args):
                self.cli(*args, code=2)


if __name__ == "__main__":
    unittest.main()
