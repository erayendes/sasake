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

    def test_added_invisible_is_only_a_warning_even_inside_a_fact(self):
        for lang, old, new, code in [
            ("en", "Save.", "Sa\u200bve.", "U+200B"),
            ("tr", "12 TL", "1\u200c2 TL", "U+200C"),
            ("de", "[Hilfe](https://example.org)", "[Hilfe](https://exa\ufeffmple.org)", "U+FEFF"),
            ("en", json.dumps({"label": "Save"}), json.dumps({"label": "Sa\u200bve"}), "U+200B"),
        ]:
            with self.subTest(new=new):
                data = json.loads(self.rewrite(lang, old, new, "--format", "json"))
                self.assertEqual(data, {"version": 1, "findings": [
                    {"severity": "warning", "kind": "added invisible character", "value": code}
                ]})
        self.assertEqual(self.rewrite("tr", "Aç", "A\u200bç"), "warning: added invisible character U+200B\n")

    def test_invisible_counts_and_exceptions(self):
        old = "a\u200bb"
        for new in (old, "ab", "a\u200bb.", "\ufeffab", "a\u00a0b", "a\u00adb", "👩‍💻",
                    "می\u200cروم", "ن\u200dه", "क्\u200dष", "שלום\u200e", "\u200fعربي"):
            with self.subTest(new=new):
                self.assertEqual(check.compare(old, new, "en"), [])
        self.assertEqual(check.compare("Use iPhone.", "Use i\u00adPhone.", "en"), [])
        self.assertEqual(check.compare("Try 5 MB.", "Try 5\u00a0MB.", "en"), [])
        self.assertEqual(check.compare("a", json.dumps({"x": r"a\u200b"}), "en"), [])
        found = check.compare(old, old + "\u200b\u200d", "en")
        self.assertCountEqual([(f["severity"], f["value"]) for f in found],
                              [("warning", "U+200B"), ("warning", "U+200D")])
        self.assertCountEqual([f["kind"] for f in check.compare("Wait.", "Wa\u200bit 10 days.", "en")],
                              ["added number", "added invisible character"])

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

    def test_changes_follow_findings_and_keep_exit_codes(self):
        old, new = "Wait.", "Wait 30 days."
        error = "error: added number 30\n"
        original = '{"version": 1, "findings": [{"severity": "error", "kind": "added number", "value": "30"}]}\n'
        self.assertEqual(self.rewrite("en", old, new, code=1), error)
        self.assertEqual(self.rewrite("en", old, new, "--format", "json", code=1), original)
        self.assertEqual(self.rewrite("en", old, new, "--changes", code=1),
                         error + "new:1\n  old: Wait.\n  new: Wait 30 days.\n  why: -\n")
        data = json.loads(self.rewrite("en", old, new, "--changes", "--format", "json", code=1))
        self.assertEqual(data, {**json.loads(original), "changes": [
            {"line": 1, "old": old, "new": new, "why": []},
        ]})

    def test_changes_show_each_rewrite_and_its_own_scan_labels(self):
        old = "The app is not just a timer, but a game changer. Utilize it to track time."
        new = "The app shows the time. Use it to track time."
        self.assertEqual(self.rewrite(None, old, new, "--changes"), (
            "warning: negation lost (not)\n"
            "new:1\n  old: The app is not just a timer, but a game changer.\n"
            "  new: The app shows the time.\n  why: contrast; stock phrase: game changer\n"
            "new:1\n  old: Utilize it to track time.\n"
            "  new: Use it to track time.\n  why: stock phrase: utilize (try: use)\n"
        ))

    def test_changes_only_explain_marks_that_disappeared(self):
        for lang, old, new, why in [
            ("en", "Just click—here.", "Just click here.", ["dash"]),
            ("en", "Open the file.", "Open the file—now.", []),
            ("en", "Save—now.", "Save a copy—now.", []),
            ("en", "Just open the menu.", "Open the menu.", []),
            ("tr", "Sadece bir uygulama değil, aynı zamanda bir rehber.", "İlk adımı gösterir.", ["contrast"]),
            ("tr", "İlk dosyayı seçin.", "İlk dosyayı açın.", []),
        ]:
            with self.subTest(old=old):
                data = json.loads(self.rewrite(lang, old, new, "--format", "json", "--changes"))
                self.assertEqual(data["changes"], [{"line": 1, "old": old, "new": new, "why": why}])

    def test_changes_skip_unchanged_and_moved_sentences_but_count_copies(self):
        for lang, old, new in [
            ("en", "", ""),
            ("en", "Read this. Save.", "Read this. Save."),
            ("en", "Wait. Save. Wait.", "Wait. Wait. Save."),
            ("tr", "İşi bitirin. Işığı kapatın.", "Işığı kapatın.\n\nİşi bitirin."),
        ]:
            with self.subTest(old=old):
                self.assertEqual(self.rewrite(lang, old, new, "--changes"), "")
                self.assertEqual(json.loads(self.rewrite(lang, old, new, "--changes", "--format", "json")),
                                 {"version": 1, "findings": [], "changes": []})
        data = json.loads(self.rewrite("en", "Save. Wait.", "Wait. Save.\nSave.", "--changes", "--format", "json"))
        self.assertEqual(data["changes"], [{"line": 2, "old": "", "new": "Save.", "why": []}])

    def test_changes_do_not_rewrite_identical_neighbors_of_an_insertion(self):
        before = "Wait. Wait. Wait."
        after = "Wait.\nSave.\nWait. Wait."
        data = json.loads(self.rewrite("en", before, after, "--changes", "--format", "json"))
        self.assertEqual(data["changes"], [{"line": 2, "old": "", "new": "Save.", "why": []}])

    def test_changes_keep_additions_and_removals_separate(self):
        old = "Open it. Click—here. Save."
        new = "Open it.\n\nSave.\nClose it."
        data = json.loads(self.rewrite("en", old, new, "--changes", "--format", "json"))
        self.assertEqual(data["changes"], [
            {"line": 3, "old": "Click—here.", "new": "", "why": ["dash"]},
            {"line": 4, "old": "", "new": "Close it.", "why": []},
        ])
        for old, new in [("Kaydet.", ""), ("", "Kaydet.")]:
            with self.subTest(old=old):
                data = json.loads(self.rewrite("tr", old, new, "--changes", "--format", "json"))
                self.assertEqual(data["changes"], [{"line": 1, "old": old, "new": new, "why": []}])

    def test_changes_group_splits_and_merges(self):
        one = "Open the file and save a copy."
        two = "Open the file. Save a copy."
        for old, new in [(one, two), (two, one)]:
            with self.subTest(old=old):
                for tail in ("", " Wait."):
                    data = json.loads(self.rewrite("en", old + tail, new + ("\nStop." if tail else ""),
                                                   "--changes", "--format", "json"))
                    expected = [{"line": 1, "old": old, "new": new, "why": []}]
                    if tail:
                        expected.append({"line": 2, "old": "Wait.", "new": "Stop.", "why": []})
                    self.assertEqual(data["changes"], expected)

    def test_changes_separate_an_addition_next_to_a_rewrite(self):
        data = json.loads(self.rewrite("tr", "İlk dosyayı açın.", "Bekleyin.\nİlk dosyayı seçin.",
                                       "--changes", "--format", "json"))
        self.assertEqual(data["changes"], [
            {"line": 1, "old": "", "new": "Bekleyin.", "why": []},
            {"line": 2, "old": "İlk dosyayı açın.", "new": "İlk dosyayı seçin.", "why": []},
        ])

    def test_changes_separate_removals_and_splits_in_the_same_edit(self):
        old = "Wait. Open the file and save a copy."
        new = "\nOpen the file.\nSave a copy."
        for before, after, expected in [
            (old, new, [(2, "Wait.", ""), (2, "Open the file and save a copy.", "Open the file. Save a copy.")]),
            (new, old, [(1, "", "Wait."), (1, "Open the file. Save a copy.", "Open the file and save a copy.")]),
        ]:
            with self.subTest(before=before):
                data = json.loads(self.rewrite("en", before, after, "--changes", "--format", "json"))
                self.assertEqual(data["changes"], [
                    {"line": line, "old": a, "new": b, "why": []} for line, a, b in expected
                ])

    def test_changes_separate_a_trailing_removal_from_a_rewrite(self):
        data = json.loads(self.rewrite("tr", "İşi başlatın. Bekleyin. Bitirin.", "İşi durdurun.\nBitirin.",
                                       "--changes", "--format", "json"))
        self.assertEqual(data["changes"], [
            {"line": 1, "old": "İşi başlatın.", "new": "İşi durdurun.", "why": []},
            {"line": 2, "old": "Bekleyin.", "new": "", "why": []},
        ])

    def test_changes_keep_moved_sentences_out_of_replacements(self):
        old = "Save. Open the file. Wait. Close it."
        new = "Read the file. Wait. Save.\nClose the file."
        data = json.loads(self.rewrite("en", old, new, "--changes", "--format", "json"))
        self.assertEqual(data["changes"], [
            {"line": 1, "old": "Open the file.", "new": "Read the file.", "why": []},
            {"line": 2, "old": "Close it.", "new": "Close the file.", "why": []},
        ])

    def test_changes_list_each_added_or_removed_sentence(self):
        for old, new, added in [("Wait.", "Wait.\nRead.\nSave.", True),
                                ("Wait.\nRead.\nSave.", "Wait.", False)]:
            with self.subTest(old=old):
                data = json.loads(self.rewrite("en", old, new, "--changes", "--format", "json"))
                self.assertEqual(data["changes"], [
                    {"line": line if added else 1, "old": "" if added else sentence,
                     "new": sentence if added else "", "why": []}
                    for line, sentence in enumerate(["Read.", "Save."], 2)
                ])

    def test_changes_keep_punctuation_and_new_source_lines(self):
        old = "The fee is 3.5%. Run `echo hi. done` now. Ready?"
        new = "\ufeffThe fee is 3.5%.\nTry `echo hi. done`\nlater.\nReady?"
        data = json.loads(self.rewrite("en", old, new, "--changes", "--format", "json"))
        self.assertEqual(data["changes"], [
            {"line": 2, "old": "Run `echo hi. done` now.", "new": "Try `echo hi. done` later.", "why": []},
        ])

    def test_changes_count_source_lines_before_decoding_json(self):
        old = json.dumps({"text": "Wait.\nRead."}, indent=2)
        new = json.dumps({"text": "Wait.\nSave."}, indent=2)
        data = json.loads(self.rewrite("en", old, new, "--changes", "--format", "json"))
        self.assertEqual(data["changes"], [{"line": 2, "old": "Read.", "new": "Save.", "why": []}])

    def test_changed_quotes_are_warnings_with_or_without_changes(self):
        for lang, lead, old, new in [
            ("en", "One user wrote: ", '"This saves me an hour every day."', '"This app helps me save time daily."'),
            ("tr", "Bir kullanıcı şöyle yazdı: ", "“Her gün bana bir saat kazandırıyor.”", "“Her gün zamandan kazanıyorum.”"),
        ]:
            with self.subTest(lang=lang):
                value = f"{old[1:-1]} -> {new[1:-1]}"
                self.assertEqual(self.rewrite(lang, lead + old, lead + new), f"warning: quote changed {value}\n")
                data = json.loads(self.rewrite(lang, lead + old, lead + new, "--format", "json", "--changes"))
                self.assertEqual(data, {"version": 1, "findings": [
                    {"severity": "warning", "kind": "quote changed", "value": value},
                ], "changes": [{"line": 1, "old": lead + old, "new": lead + new, "why": []}]})

    def test_adding_or_dropping_a_quote_is_only_a_warning(self):
        for lang, lead, words in [
            ("en", "She wrote: ", "This saves time every morning."),
            ("tr", "Şöyle yazdı: ", "İlk işim dosyayı açmak."),
        ]:
            with self.subTest(lang=lang):
                quoted = lead + "“" + words + "”"
                self.assertEqual(self.rewrite(lang, lead, quoted), f"warning: added quote {words}\n")
                self.assertEqual(self.rewrite(lang, quoted, lead), f"warning: dropped quote {words}\n")

    def test_meaning_changes_keep_the_json_contract_and_exit_codes(self):
        for lang, old, new, code, severity, kind in [
            ("en", "It loads in 50 ms.", "It loads in 50 seconds.", 1, "error", "unit changed"),
            ("tr", "Yaklaşık 40 saniye sürer.", "40 saniye sürer.", 0, "warning", "approximation dropped"),
        ]:
            with self.subTest(lang=lang):
                data = json.loads(self.rewrite(lang, old, new, "--format", "json", code=code))
                self.assertEqual(data["version"], 1)
                self.assertEqual(len(data["findings"]), 1)
                finding = data["findings"][0]
                self.assertEqual((finding["severity"], finding["kind"]), (severity, kind))
                self.assertIsInstance(finding["value"], str)
                self.assertIn("50" if lang == "en" else "40", finding["value"])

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


class CompareMeaning(unittest.TestCase):
    def test_quotes_ignore_delimiters_line_wraps_and_moves(self):
        for lang, a, b in [
            ("en", "It saves time every morning.", "I use it every day."),
            ("tr", "Işığı her akşam kapatıyorum.", "İşim artık erken bitiyor."),
        ]:
            old = f'"{a}" “{b}”'
            for new in [f'«{a}» „{b}“', f'“{b}”\n"{a}"', "> " + old, old.replace(" ", "\n", 1)]:
                with self.subTest(new=new):
                    self.assertEqual(check.compare(old, new, lang), [])
            self.assertEqual(check.compare(old, old + f' "{b}"', lang),
                             [{"severity": "warning", "kind": "added quote", "value": b}])

    def test_quote_spacing_does_not_turn_the_first_word_into_a_name(self):
        for lang, lead, words in [
            ("en", "She wrote: ", "It works on my phone every day."),
            ("tr", "Şöyle yazdı: ", "İşimi artık evden yapıyorum."),
        ]:
            with self.subTest(lang=lang):
                self.assertEqual(check.compare(f'{lead}"{words}"', f"{lead}« {words} »", lang), [])
                self.assertEqual(check.compare(lead, f"{lead}« {words} »", lang),
                                 [{"severity": "warning", "kind": "added quote", "value": words}])

    def test_quoted_labels_and_ordinary_text_are_not_quotes(self):
        for lang, old, new in [
            ("en", 'Click "Save".', 'Click "Submit".'),
            ("tr", "Önce “Aç” düğmesine basın.", "Önce “Kaydet” düğmesine basın."),
            ("en", 'Click "Get Started".', 'Click "Create Account".'),
            ("tr", "“Şimdi Başla” düğmesi.", "“Hemen Başlat” düğmesi."),
            ("en", 'Choose "Save a copy".', 'Choose "Save as draft".'),
            ("tr", "“İşlemi geri al” seçeneği.", "“İşlemi iptal et” seçeneği."),
            ("en", 'The "Save to my files" button.', 'The "Save to my folder" button.'),
            ("tr", "“Tüm dosyaları geri getir” düğmesi.", "“Seçili dosyaları geri getir” düğmesi."),
            ("en", 'The "Send my files now!" button.', 'The "Send my files today!" button.'),
            ("tr", "“İlk dosyanı şimdi yükle!” alanına dokun.", "“İlk dosyanı hemen yükle!” alanına dokun."),
            ("en", "A 5\" screen and a separate 7\" display.", "A 5\" screen with a second 7\" display."),
            ("tr", "İşi bitirince ışığı kapatın.", "İşiniz bitince ışığı kapatın."),
            ("en", json.dumps({"help": "Read the guide before you start."}),
             json.dumps({"help": "Read the guide before you continue."})),
        ]:
            with self.subTest(old=old):
                self.assertEqual(check.compare(old, new, lang), [])

    def test_a_new_name_in_quotes_is_still_an_error(self):
        for lang, old, new, name in [
            ("en", "Share your notes.", 'Share your notes with "Slack".', "Slack"),
            ("en", "Share your notes.", "Share your notes with “Google Drive”.", "Google Drive"),
            ("tr", "Notları paylaşın.", "Notları “Slack” ile paylaşın.", "Slack"),
        ]:
            with self.subTest(new=new):
                self.assertEqual(check.compare(old, new, lang),
                                 [{"severity": "error", "kind": "added name", "value": name}])

    def test_quotes_inside_code_do_not_count(self):
        for template in ['`say "{}"`', '``echo ` "{}"``', '```text\n"{}"\n```', '~~~\n“{}”\n~~~',
                         '    print("{}")', '<code>"{}"</code>']:
            with self.subTest(template=template):
                findings = check.compare(template.format("I use it every day."),
                                         template.format("I use it every week."), "en")
                self.assertFalse([f for f in findings if "quote" in f["kind"]])
        self.assertEqual(check.compare('Type `"`. "I use it every day."', 'Type `"`. "I use it every week."', "en"),
                         [{"severity": "warning", "kind": "quote changed",
                           "value": "I use it every day. -> I use it every week."}])

    def test_quotes_still_check_facts(self):
        for new, kind in [('It takes 10 days.', "added number"), ('It works with Face ID.', "added name")]:
            with self.subTest(new=new):
                findings = check.compare('She said: "It takes a few days."', f'She said: "{new}"', "en")
                self.assertEqual([(f["severity"], f["kind"]) for f in findings],
                                 [("error", kind), ("warning", "quote changed")])

    def test_changes_to_the_same_quantity(self):
        for lang, old, new, severity, kind in [
            ("en", "You can add at most 10 files.", "You can add at least 10 files.", "error", "limit reversed"),
            ("en", "You can add up to 10 files.", "You can add 10 files.", "warning", "limit dropped"),
            ("tr", "En fazla 10 dosya ekleyebilirsiniz.", "En az 10 dosya ekleyebilirsiniz.", "error", "limit reversed"),
            ("tr", "En çok 10 dosya ekleyebilirsiniz.", "10 dosya ekleyebilirsiniz.", "warning", "limit dropped"),
            ("en", "It loads in 50 ms.", "It loads in 50 seconds.", "error", "unit changed"),
            ("tr", "50 milisaniyede açılır.", "50 saniyede açılır.", "error", "unit changed"),
            ("en", "It takes about 40 seconds.", "It takes 40 seconds.", "warning", "approximation dropped"),
            ("tr", "Yaklaşık 40 saniye sürer.", "40 saniye sürer.", "warning", "approximation dropped"),
            ("en", "It takes 40 seconds.", "It takes roughly 40 seconds.", "warning", "approximation added"),
            ("tr", "40 saniye sürer.", "Yaklaşık 40 saniye sürer.", "warning", "approximation added"),
            ("tr", "40 saniye sürer.", "YAKLAŞIK 40 saniye sürer.", "warning", "approximation added"),
            ("tr", "EN AZ 10 dosya.", "EN FAZLA 10 dosya.", "error", "limit reversed"),
            ("en", "Wait at least 10 seconds. Save 10 files.", "Save 10 files. Wait up to 10 seconds.",
             "error", "limit reversed"),
            ("en", "Does it take 50 milliseconds?", "Does it take 50 seconds?", "error", "unit changed"),
            ("tr", "En az 10 kişi mi?", "En fazla 10 kişi mi?", "error", "limit reversed"),
        ]:
            with self.subTest(old=old, new=new):
                self.assertEqual([(f["severity"], f["kind"]) for f in check.compare(old, new, lang)], [(severity, kind)])

    def test_dropped_and_changed_conditions(self):
        for lang, old, new, kind in [
            ("en", "If you renew, your access continues.", "Your access continues.", "condition dropped"),
            ("en", "Access ends if the plan ends.", "Access ends unless the plan ends.", "condition changed"),
            ("en", "Access ends if you cancel.", "Access ends.", "condition dropped"),
            ("tr", "Planı yenilerseniz erişiminiz sürer.", "Erişiminiz sürer.", "condition dropped"),
            ("tr", "İzin verirseniz, işlem başlar.", "İşlem başlar.", "condition dropped"),
            ("tr", "Planı yenilerseniz erişiminiz sürer.", "Ücret öderseniz erişiminiz sürer.", "condition changed"),
        ]:
            with self.subTest(old=old, new=new):
                self.assertEqual([(f["severity"], f["kind"]) for f in check.compare(old, new, lang)], [("warning", kind)])

    def test_swapped_roles(self):
        for lang, old, new in [
            ("en", "Acme paid Orbit.", "Orbit paid Acme."),
            ("tr", "Acme, Orbit'e ödeme yaptı.", "Orbit, Acme'ye ödeme yaptı."),
            ("tr", "Ali İpek'e para ödedi.", "İpek Ali'ye para ödedi."),
            ("tr", "İpek Ali’yi aradı.", "Ali İpek’i aradı."),
        ]:
            with self.subTest(old=old):
                self.assertEqual([(f["severity"], f["kind"]) for f in check.compare(old, new, lang)],
                                 [("error", "swapped roles")])

    def test_negative_condition_keeps_the_existing_negation_warning(self):
        findings = check.compare("Planı yenilerseniz erişiminiz sürer.", "Planı yenilemezseniz erişiminiz sürer.", "tr")
        self.assertCountEqual([(f["severity"], f["kind"]) for f in findings],
                              [("warning", "condition changed"), ("warning", "negation added")])

    def test_added_praise(self):
        for lang, original, praise in [
            ("en", "Files sync every day.", "Customers love it."),
            ("tr", "Dosyalar her gün eşitlenir.", "Müşteriler buna bayılıyor."),
            ("tr", "Dosyalar her gün eşitlenir.", "Kullanıcılar bunu çok seviyor."),
        ]:
            with self.subTest(praise=praise):
                new = original + " " + praise
                self.assertEqual([(f["severity"], f["kind"]) for f in check.compare(original, new, lang)],
                                 [("warning", "added praise")])
                self.assertEqual(check.compare(new, praise + " " + original, lang), [])
                self.assertEqual(check.compare(new, original, lang), [])

    def test_equivalent_wording_and_ordinary_prose(self):
        for lang, old, new in [
            ("en", "It loads in 50 ms.", "It loads in 50 milliseconds."),
            ("tr", "50 ms içinde açılır.", "50 milisaniye içinde açılır."),
            ("tr", "50 ms içinde açılır.", "50 MİLİSANİYE içinde açılır."),
            ("en", "Wait 50 ms.", "Wait 50 MS."),
            ("en", "Add at most 10 files.", "Add up to 10 files."),
            ("tr", "En fazla 10 dosya ekleyin.", "En çok 10 dosya ekleyin."),
            ("en", "It takes about 40 seconds.", "It takes approximately 40 seconds."),
            ("en", "If you renew, your access continues.", "Your access continues if you renew."),
            ("tr", "Planı yenilerseniz erişiminiz sürer.", "Erişiminiz sürer, planı yenilerseniz."),
            ("en", "Acme paid Orbit.", "Orbit was paid by Acme."),
            ("tr", "İpek, Ali’yi aradı.", "Ali’yi İpek aradı."),
            ("en", "Acme met Orbit.", "Orbit met Acme."),
            ("en", "Files sync every day.", "Files sync every day. Customers choose the time."),
            ("tr", "Dosyalar her gün eşitlenir.", "Dosyalar her gün eşitlenir. Kullanıcılar saati seçer."),
            ("en", "Check if the light is on.", "Check."),
            ("en", "We asked if the app works.", "We asked."),
            ("en", "Read about 10 new features.", "Read 10 new features."),
            ("en", "Files sync.", "Files sync. Customers love it?"),
            ("tr", "Dosyalar eşitlenir.", "Dosyalar eşitlenir. Müşteriler buna bayılıyor?"),
            ("en", "Files sync. Customers love it.", "Files sync. Customers love it. Customers love it."),
            ("tr", "Bursa hızla büyüyor.", "Hızla büyüyor."),
            ("tr", "Elbise hazır.", "Hazır."),
        ]:
            with self.subTest(old=old, new=new):
                self.assertEqual(check.compare(old, new, lang), [])

    def test_only_unambiguous_sentences_are_compared(self):
        for lang, old, new in [
            ("en", "Save at most 10 files.", "Open at least 10 folders."),
            ("tr", "Yaklaşık 10 dosya var.", "10 klasör açıldı."),
            ("en", "It loads in 50 ms.", "It closes in 50 seconds."),
            ("tr", "En az 10 dosya açılır.", "En fazla 10 dosya açılır. En az 10 dosya açılır."),
            ("en", "Use 10 ms and 10 seconds.", "Use 10 seconds and 10 ms."),
            ("en", "Allow up to 10 files. Allow 10 files.", "Allow at least 10 files. Allow 10 files."),
            ("tr", "İzin verirseniz işlem başlar.", "İşlem biter."),
            ("en", "Access ends if you cancel. Access ends if you leave.", "Access ends."),
            ("tr", "50 saniyede açılır. 50 milisaniyede kapanır.", "50 milisaniyede kapanır. 50 saniyede açılır."),
            ("en", "Acme paid Orbit. Orbit paid Acme.", "Orbit paid Acme. Acme paid Orbit."),
            ("en", "Files sync every day.", "The team left. Customers love it."),
        ]:
            with self.subTest(old=old, new=new):
                self.assertEqual(check.compare(old, new, lang), [])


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

    def test_mixed_case_metric_units(self):
        for unit in ("Ml", "mL", "ML", "Kg", "Km", "Cm", "Mg", "Mm"):
            with self.subTest(unit=unit):
                self.assertEqual(check.compare(f"Add 5 {unit}.", f"Add 5 {unit.lower()}.", "en"), [])

    def test_first_person_contractions_are_not_names(self):
        for new in ("It is ready and I send it tomorrow.", "It is ready, I'll send it tomorrow.",
                    "It is ready and I'm sending it tomorrow.", "It is ready and I've sent it.",
                    "It is ready and I'd send it tomorrow."):
            for text in (new, new.replace("'", "’")):
                with self.subTest(text=text):
                    findings = check.compare("We send it tomorrow.", text, "en")
                    self.assertEqual([f for f in findings if f["kind"] != "modality changed"], [])
        self.assertEqual(check.compare("It is ready.", "It is ready and Ian sent it.", "en"),
                         [{"severity": "error", "kind": "added name", "value": "Ian"}])

    def test_contracted_will_keeps_the_same_modality(self):
        for short in ("I'll", "I’ll"):
            with self.subTest(short=short):
                self.assertEqual(check.compare("I will send it.", f"{short} send it.", "en"), [])
                self.assertEqual(check.compare(f"Now {short} send it.", "Now I will send it.", "en"), [])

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
