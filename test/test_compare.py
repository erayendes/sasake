"""Check the meaning of a rewrite through both compare() and the CLI."""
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


class CompareCLI(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / ".git").mkdir()

    def cli(self, *args, code=0):
        result = subprocess.run(
            [sys.executable, str(SCRIPTS / "check.py"), "--compare", *args],
            cwd=self.root, env={**os.environ, "SASAKE_TELEMETRY": "0"},
            capture_output=True, encoding="utf-8",
        )
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result.stdout

    def rewrite(self, lang, old, new, *options, code=0):
        (self.root / "old").write_text(old, encoding="utf-8")
        (self.root / "new").write_text(new, encoding="utf-8")
        args = ["--lang", lang] if lang else []
        return self.cli("old", "new", *args, *options, code=code)

    def test_added_and_dropped_facts(self):
        for lang, old, new, fact in [
            ("en", "Wait.", "Wait 30 days.", "number 30"),
            ("tr", "Bekleyin.", "30 gün bekleyin.", "number 30"),
            ("en", "Sign in.", "Sign in with Face ID.", "name Face ID"),
            ("tr", "Uygulamayı açın.", "Şimdi Mimir’i açın.", "name Mimir"),
            ("en", "See the guide.", "Visit https://example.org/v2.", "URL https://example.org/v2"),
            ("tr", "Kılavuzu okuyun.", "[Kılavuz](https://example.org/v2)", "URL https://example.org/v2"),
        ]:
            with self.subTest(lang=lang, fact=fact):
                self.assertEqual(self.rewrite(lang, old, new, code=1), f"error: added {fact}\n")
                self.assertEqual(self.rewrite(lang, new, old), f"warning: dropped {fact}\n")

    def test_decimal_separator_is_the_same_number(self):
        # Turkish writes 12,5 where English writes 12.5; moving to the local form keeps the fact.
        self.assertEqual(self.rewrite("tr", "Takvim %12.5 daha hızlı.", "Takvim %12,5 daha hızlı."), "")
        self.assertEqual(self.rewrite("en", "Up to 1,000 notes.", "Up to 1.000 notes."), "")

    def test_negation_and_modality(self):
        for lang, old, new, warning in [
            ("en", "It is not ready.", "It is ready.", "negation lost (not)"),
            ("tr", "Bu ücretsiz değil.", "Bu ücretsiz.", "negation lost (değil)"),
            ("en", "You can save.", "You must save.", "modality changed (can -> must)"),
            ("tr", "Bunu yapabilirsiniz.", "Bunu yapmalısınız.", "modality changed (-Abil- -> -mAlI)"),
        ]:
            with self.subTest(lang=lang, warning=warning):
                self.assertEqual(self.rewrite(lang, old, new), f"warning: {warning}\n")

    def test_faithful_rewrites(self):
        for lang, old, new in [
            ("en", "You can use Face ID on Dec 21. The fee is 3.5%.",
             "On Dec 21, you can use Face ID. You pay a 3.5% fee."),
            ("tr", "21 Aralık'ta Mimir'i %12,5 indirimle alabilirsiniz. Bu cihazda Face ID yok.",
             "Mimir’i 21 Aralık’ta %12,5 indirimle satın alabilirsiniz. Bu cihaz Face ID desteklemiyor."),
        ]:
            with self.subTest(lang=lang):
                self.assertEqual(check.compare(old, new, lang), [])
                self.assertEqual(self.rewrite(lang, old, new), "")

    def test_common_word_at_sentence_start_is_not_a_name(self):
        # Real wordfreq values: "alice" (4.26) is more frequent than "exports" (4.09).
        REAL_ZIPF = {"exports": 4.09, "launch": 4.69, "sync": 3.86, "open": 5.48,
                     "yedekler": 3.11, "notlar": 4.12, "alice": 4.26, "bob": 4.63}
        # wordfreq ignores case, so "exports" and "Alice" look alike; a first word alone never counts as a name.
        for lang, old, new in [("en", "Sync works offline.", "Exports work offline."),
                               ("en", "Open the app.", "Launch the app."),
                               ("tr", "Notlar hızlı açılır.", "Yedekler hızlı açılır.")]:
            with self.subTest(new=new), patch.object(check, "zipf", lambda w, l: REAL_ZIPF.get(w)):
                self.assertEqual(check.compare(old, new, lang), [])

    def test_first_word_counts_as_a_name_when_it_is_one_elsewhere(self):
        self.assertIn({"severity": "warning", "kind": "dropped name", "value": "Alice"},
                      check.compare("Alice signed in. Ask Alice.", "Bob signed in.", "en"))

    def test_swapped_numbers_in_the_same_sentence(self):
        for lang, old, new in [("tr", "İlk ay 10 TL, sonra 50 TL.", "İlk ay 50 TL, sonra 10 TL."),
                               ("en", "Pay $5 now and $20 later.", "Pay $20 now and $5 later.")]:
            with self.subTest(lang=lang):
                self.assertEqual([f["kind"] for f in check.compare(old, new, lang)], ["swapped numbers"])
        # Moving a number to another sentence or rewording around it is not a swap.
        self.assertEqual(check.compare("The fee is 3.5%. It starts on day 5.", "It starts on day 5. The fee is 3.5%.", "en"), [])
        self.assertEqual(check.compare("İlk ay 10 TL, sonra 50 TL.", "İlk ay 10 TL ödersiniz, sonra 50 TL.", "tr"), [])

    def test_json_contract(self):
        for lang, old, new in [("en", "Wait 5 days.", "Wait 30 days."),
                               ("tr", "5 gün bekleyin.", "30 gün bekleyin.")]:
            with self.subTest(lang=lang):
                output = self.rewrite(lang, old, new, "--format", "json", code=1)
                self.assertEqual(json.loads(output), {"version": 1, "findings": [
                    {"severity": "error", "kind": "added number", "value": "30"},
                    {"severity": "warning", "kind": "dropped number", "value": "5"},
                ]})

    def test_optional_language(self):
        self.assertEqual(self.rewrite(None, "Do not wait.", "Wait."), "warning: negation lost (not)\n")
        (self.root / ".sasake.json").write_text('{"lang":"tr"}', encoding="utf-8")
        self.assertEqual(self.rewrite(None, "Yer yok.", "Yer var."), "warning: negation lost (yok)\n")

    def test_usage_errors(self):
        self.rewrite("en", "", "")
        for args in [(), ("old",), ("old", "missing"), ("old", "new", "extra"),
                     ("old", "new", "--scan", "old"), ("old", "new", "--format", "github"),
                     ("old", "new", "--fix")]:
            with self.subTest(args=args):
                self.cli(*args, code=2)

    def test_telemetry_only_adds_fixed_compare_flag(self):
        old, new = self.root / "old", self.root / "new"
        old.write_text("", encoding="utf-8")
        new.write_text("Private 123", encoding="utf-8")
        argv = ["check.py", "--compare", str(old), str(new), "--format", "json", "--lang", "tr"]
        with patch.object(sys, "argv", argv), patch.object(sys, "stdout"), \
                patch.object(check, "_telemetry_track") as track:
            self.assertEqual(check.main(), 1)
        track.assert_called_once_with("check_run", {
            "lang": "tr", "store": "false", "scan": "false", "compare": "true",
        })
        payload = check._telemetry_build_payload("check_run", {"scan": "true"}, client_id="test")
        self.assertEqual(payload["events"][0]["params"]["compare"], "false")


class CompareTokens(unittest.TestCase):
    def test_dates_times_code_scales_and_acronyms(self):
        for lang, old, new, kind, value in [
            ("tr", "12/04/2027", "04/12/2027", "date", "04/12/2027"),
            ("en", "02.08.2027", "08.02.2027", "date", "08.02.2027"),
            ("tr", "14:12", "12:14", "time", "12:14"),
            ("en", "~~~sh\nls\n~~~", "~~~sh\npwd\n~~~", "code", "~~~sh\npwd\n~~~"),
            ("tr", "2 milyon", "2 milyar", "number", "2 milyar"),
            ("en", "5 million", "5 billion", "number", "5 billion"),
            ("en", "Sync works.", "HTTPS works.", "name", "HTTPS"),
        ]:
            with self.subTest(value=value):
                self.assertEqual(check.compare(old, new, lang)[0],
                                 {"severity": "error", "kind": "added " + kind, "value": value})
                self.assertEqual(check.compare(new, new, lang), [])
        self.assertEqual(check.compare("12.04.2027", "12/04/2027", "tr"), [])
        self.assertEqual(check.compare("12,5 milyon", "12.5 milyon", "tr"), [])
        self.assertEqual(check.compare("21 March 2027", "March 21, 2027", "en"), [])

    def test_quantity_units_and_minus_sign(self):
        for original, changed in [("−25", "25"), ("6 km", "6 miles"), ("50 MB", "50 GB"),
                                  ("1 milyon", "1 milyar")]:
            self.assertEqual(check.compare(original, changed, "tr")[0]["severity"], "error")
        for original, same in [("−25", "-25"), ("2 kilometres", "2 km"), ("45MB", "45 MB"),
                               ("2 bin", "2000"), ("2.5 million", "2,500,000")]:
            self.assertEqual(check.compare(original, same, "en"), [])

    def test_conditional_modals_and_equivalent_contractions(self):
        for cue in ("could", "would", "might"):
            self.assertEqual(check.compare("We " + cue + " wait.", "We wait.", "en")[0]["kind"], "modality changed")
        self.assertEqual(check.compare("We couldn't go.", "We could not go.", "en"), [])

    def test_grouped_numbers_preserve_decimals(self):
        self.assertEqual(check.compare("1,234,567.89", "1234567,89", "en"), [])
        self.assertEqual(check.compare("1.234,567", "1234.567", "tr"), [])
        self.assertTrue(check.compare("0.123", "123", "en"))

    def test_atomic_facts(self):
        for kind, value in [
            ("number", "1.25"), ("number", "2,5"), ("number", "10.5%"), ("number", "%10,5"),
            ("date", "2026-12-21"), ("date", "21 Aralık"), ("date", "Dec 21"), ("date", "May 3, 2027"),
            ("code", "`must not run 30`"), ("code", "``use `X` instead``"),
            ("URL", "https://example.org/Face/ID/30?can=no"),
            ("URL", "https://example.org/wiki/Name_(product)"),
            ("name", "Jane Doe"), ("name", "İpek"), ("name", "iCloud"),
        ]:
            with self.subTest(value=value):
                self.assertEqual(check.compare("See.", f"See {value}.", "en"),
                                 [{"severity": "error", "kind": "added " + kind, "value": value}])

    def test_sentence_starts_and_name_case(self):
        self.assertEqual(check.compare("Go. Wait! Ready?", "Now? Yes! “Continue.”\n- Stop here.", "en"), [])
        self.assertEqual(check.compare("Ask İpek.", "İpek helps.", "en"), [])
        self.assertEqual(check.compare("Call Jane Doe.", "Jane Doe takes calls.", "en"), [])
        self.assertEqual(check.compare("Mimir'i açın.", "Şimdi Mimir’e bakın.", "tr"), [])
        self.assertEqual(check.compare("Open mimir.", "Mimir opens.", "en"),
                         [{"severity": "error", "kind": "added name", "value": "Mimir"}])
        self.assertEqual(check.compare("Face ID works.", "It works.", "en"),
                         [{"severity": "warning", "kind": "dropped name", "value": "Face ID"}])

    def test_negation_counts(self):
        for lang, cues in [
            ("tr", ["değil", "yok", "hiç", "yapmaz", "gelmiyor", "olmadan", "gitmeyin", "yapmam", "gelmeyecek"]),
            ("en", ["not", "no", "never", "don't", "isn’t", "without"]),
        ]:
            for cue in cues:
                with self.subTest(cue=cue):
                    twice = cue + " " + cue
                    self.assertEqual(check.compare(twice, cue, lang)[0]["kind"], "negation lost")
                    self.assertEqual(check.compare(cue, twice, lang)[0]["kind"], "negation added")
        self.assertEqual(check.compare("You can't.", "You can not.", "en"), [])
        self.assertEqual(check.compare("Uygulama hazır.", "Güncelleme tamam.", "tr"), [])

    def test_modals(self):
        for lang, cues in [("en", ["can", "may", "must", "should", "will"]),
                           ("tr", ["yapabilir", "gerekir", "zorundasınız", "gelmeli"])]:
            for cue in cues:
                with self.subTest(cue=cue):
                    self.assertEqual(check.compare(cue, "", lang)[0]["kind"], "modality changed")
        self.assertEqual(check.compare("Bunu açabilirsiniz.", "Bunu silebilirsiniz.", "tr"), [])
        self.assertEqual(check.compare("Sistem stabil.", "Sistem hazır.", "tr"), [])


if __name__ == "__main__":
    unittest.main()
