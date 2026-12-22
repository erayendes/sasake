"""Findings from the model reviews of 1.0.0."""
import json, os, subprocess, sys, tempfile, time, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT / "skills" / "sasake" / "scripts" / "check.py"
sys.path.insert(0, str(CHECK.parent))
import check  # noqa: E402

ENV = {**os.environ, "SASAKE_TELEMETRY": "0", "PYTHONDONTWRITEBYTECODE": "1"}


def kinds(old, new, lang="en"):
    return [(f["severity"], f["kind"]) for f in check.compare(old, new, lang)]


def found(text, lang, kind, field=None):
    return [label for label, _ in check.find(text, lang, check.DEFAULT_RULES, kind, field)]


class Compare(unittest.TestCase):
    def test_moved_numbers(self):
        swap = [("error", "swapped numbers")]
        for old, new in [
            ("Pay 10 now and 50 later. Pay 20 now and 60 later.", "Pay 50 now and 10 later. Pay 20 now and 60 later."),
            ("From 1.5 to 2.", "From 2 to 1.50."),
            ("Basic costs 10. Pro costs 50.", "Basic costs 50. Pro costs 10."),
            ("Open from 9:00 to 18:00.", "Open from 18:00 to 9:00."),
        ]:
            with self.subTest(new=new):
                self.assertEqual(kinds(old, new), swap)
        # One other word changed too: likely a swap, but the sentence may be reworded, so only a warning.
        self.assertEqual(kinds("Pay 10 now and 50 later.", "Pay 50 today and 10 later."), [("warning", "swapped numbers")])

    def test_a_swap_next_to_a_similar_sentence(self):
        self.assertEqual(kinds("From 1 to 2. From 4 to 6.", "From 2 until 1. From 4 to 6."), [("warning", "swapped numbers")])
        self.assertEqual(kinds("Use `v1` for 10 users. Use `v2` for 50 users.", "Use `v1` for 50 users. Use `v2` for 10 users."),
                         [("error", "swapped numbers")])
        self.assertEqual(kinds("Open 9 a.m. to 5 p.m.", "Open 17:00 to 09:00."), [("error", "swapped numbers")])

    def test_a_changed_number_is_not_a_swap(self):
        self.assertEqual(kinds("Pay 10. Save 20.", "Pay 20. Save 20."), [("warning", "dropped number")])
        self.assertEqual(kinds("Basic has 5 projects. Pro has 10 projects.", "Basic has 10 projects. Pro has 20 projects."),
                         [("error", "added number"), ("warning", "dropped number")])

    def test_a_third_change_does_not_hide_a_swap(self):
        found = kinds("Basic costs 5. Pro costs 10. Trial lasts 7 days.", "Basic costs 10. Pro costs 5. Trial lasts 5 days.")
        self.assertEqual(found, [("warning", "dropped number"), ("error", "swapped numbers")])
        found = kinds("Plan A: 10 users. Plan B: 20 users. Plan C: 5 users.", "Plan A: 20 users. Plan B: 10 users. Plan C: 6 users.")
        self.assertIn(("error", "swapped numbers"), found)

    def test_turkish_clock_spelling_changes_nothing_else(self):
        for old, new in [("Saat 9.00 ile 18.00 arası açık.", "Saat 09:00 ile 18:00 arası açık."), ("9 kişi, saat 9.00", "9 kişi, saat 09:00"),
                         ("Fiyat 14.30 TL, saat 14:30.", "Fiyat 14,30 TL, saat 14:30."), ("5 bın", "5 bin"),
                         ("Fiyat 14.30 TL, toplantı 14.30'da.", "Fiyat 14.30 TL, toplantı 14:30'da."), ("Limit 5 bin mi?", "Limit 5.000 mi?"),
                         ("Hafta içi 14:30, cumartesi 14.30.", "Hafta içi 14.30, cumartesi 14.30.")]:
            with self.subTest(old=old):
                self.assertEqual(kinds(old, new, "tr"), [])
        self.assertIn(("error", "added number"), kinds("Saat 09:00.", "Saat 9.00. Ücret ₺9.00.", "tr"))
        for new in ("Saat 09:00. Biletler 9.00 liradan başlıyor.", "Saat 9.00. Biletler 9.00 liradan başlıyor.", "Saat 09:00. Oran 9.00."):
            with self.subTest(new=new):
                self.assertIn(("error", "added number"), kinds("Saat 09:00.", new, "tr"))
        self.assertIn(("error", "added code"), kinds("`--time=14.30`", "`--time=14:30`", "tr"))
        self.assertIn(("error", "added time"), kinds("Open at 9.00", "Open at 09:00", "en"))

    def test_turkish_capitals_and_times(self):
        for old, new in [("5 BİN KULLANICI", "5 BİN KULLANICI"), ("5 MİLYON", "5 milyon"), ("Saat 14:30 açılır.", "Saat 14.30 açılır.")]:
            with self.subTest(old=old):
                self.assertEqual(kinds(old, new, "tr"), [])
        self.assertIn(("error", "added number"), kinds("Saat 14:30 açılır.", "Saat 14.40 açılır.", "tr"))

    def test_units_before_a_question_mark_and_in_capitals(self):
        for old, new in [("Is it 5 km?", "Is it 5 miles?"), ("Does it weigh 10 kg?", "Does it weigh 10 g?")]:
            with self.subTest(old=old):
                self.assertIn(("error", "added number"), kinds(old, new))
        for old, new in [("Max 5 GB.", "Max 5 GB?"), ("Max 5 KG.", "Max 5 kg."), ("Max 5 Kg.", "Max 5 kg."), ("Run 5 Km.", "Run 5 km."), ("10 MILES", "10 miles"), ("Max 5 MB.", "Max 5 mb.")]:
            with self.subTest(old=old):
                self.assertEqual(kinds(old, new), [])

    def test_numbers_that_did_not_move(self):
        for old, new in [
            ("Pay 10 now and 50 later. Pay 20 now and 60 later.", "Pay 20 now and 60 later. Pay 10 now and 50 later."),
            ("Pay 10 now and 50 later.", "Pay 50 later and 10 now."),
            ("From 1.5 to 2.", "From 1.50 to 2."),
            ("It costs 10. It costs 50.", "It costs 50. It costs 10."),
        ]:
            with self.subTest(new=new):
                self.assertEqual(kinds(old, new), [])

    def test_times(self):
        for old, new in [("Open at 9:00.", "Open at 09:00."), ("Open at 9:00 pm.", "Open at 21:00."),
                         ("Open at 9 am.", "Open at 9:00 a.m."), ("Open at 12:30 am.", "Open at 00:30.")]:
            with self.subTest(old=old, new=new):
                self.assertEqual(kinds(old, new), [])
        for old, new in [("Open at 9:00 am.", "Open at 9:00 pm."), ("Open at 9 am.", "Open at 9 pm.")]:
            with self.subTest(old=old, new=new):
                self.assertIn(("error", "added time"), kinds(old, new))

    def test_units(self):
        for old, new in [("Run 5 miles.", "Run 5 mi."), ("Allow 10 kg.", "Allow 10 kilograms."), ("Add 5 ml.", "Add 5 mL."),
                         ("Walk 3 km.", "Walk 3 kilometres.")]:
            with self.subTest(old=old):
                self.assertEqual(kinds(old, new), [])
        for old, new in [("Allow 10 kg.", "Allow 10 g."), ("Allow 5 cm.", "Allow 5 mm."), ("Up to 5 MB.", "Up to 5 GB.")]:
            with self.subTest(old=old):
                self.assertIn(("error", "added number"), kinds(old, new))
        self.assertEqual(kinds("Sayı 5 mi?", "Sayı 5 mi acaba?", "tr"), [])


class Fix(unittest.TestCase):
    def test_a_tag_that_is_only_an_example_stops_nothing(self):
        def fix(text):
            return check.call_tool("fix_text", {"text": text})
        text = "Use `grep '<script' index.html`.\nRun `git diff main...HEAD`."
        self.assertEqual(fix(text), text)
        self.assertEqual(fix('A 5" screen. Go  there. Say "a  b".'), 'A 5" screen. Go there. Say "a  b".')
        for kept in ("Go to [Changes][x].\n\n[x]:\n  ../compare/v1...v2\n", 'Type `"` in the "Search" box. Run `git diff main...HEAD`.', "[Changes][diff]\n\n[diff]:  /compare/v1...v2",
                     'Do not put `"` in a file name.\n\nShe said "hello".\nRun `git diff main...HEAD`.', "Press ` twice.\n\nRun `git diff main...HEAD`.",
                     "[diff]( /compare/v1...v2 )", "[diff](</compare/a  b...v2>)"):
            with self.subTest(kept=kept):
                self.assertEqual(fix(kept), kept)
        for before in ("    grep '<!--' index.html\n\n", "Open:\n\n    <pre>\n\n", "Press <kbd>`</kbd>. Use `ls`. ", "Press ` twice.\n\n", "```html\n<pre>\n```\n\n", "```html\n<code>\n```\n\nUse <code>x</code> here. ", "<!--\n<pre>\n-->\n",
                       'The "<pre>" element. ', "```\n<pre>\n```\n"):
            for after in ("", "\n\n<pre>a  b</pre>", "\n\nClose it with `</pre>`.", "\n\n    </pre>", "\n\n<!-- a  b -->"):
                with self.subTest(before=before, after=after):
                    self.assertEqual(fix(before + "Wait  now..." + after), before + "Wait now…" + after)

    def test_html_code_is_kept(self):
        def fix(text):
            return check.call_tool("fix_text", {"text": text})
        for text in ["<code>1...5</code>", "<pre>NAME  COUNT\nmail  3</pre>", '<pre class="x"><code>a  b</code></pre>',
                     "<kbd>a  b</kbd>", "<pre>a  b\n\nc  d", "<code><code>x</code> 1...9</code>", "<code>`  a  b</code>",
                     "<pre>\n    a  b\nc  d\n    </pre>", "<td>\n    <pre>\na  b\n    </pre>\n</td>", '<pre\n  class="x">a  b</pre>']:
            with self.subTest(text=text):
                self.assertEqual(fix(text), text)
        self.assertEqual(fix("Wait...  <code>1...5</code> then  go."), "Wait…  <code>1...5</code> then go.")
        for before in ("The `<pre>` tag. ", "~~~html\n<pre>\n~~~\n\n", "<!-- <pre> -->\n\n", "    <pre>\n\n", "<code/> ", "<code>`</code> "):
            with self.subTest(before=before):
                self.assertEqual(fix(before + "Wait  now..."), before + "Wait now…")


class Language(unittest.TestCase):
    def scan(self, *args, config=None):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / ".git").mkdir()
            (Path(tmp) / "README.md").write_text("Utilize this.", encoding="utf-8")
            if config:
                (Path(tmp) / ".sasake.json").write_text(json.dumps(config), encoding="utf-8")
            return subprocess.run([sys.executable, str(CHECK), *args, "--strict", "--scan", "README.md"], cwd=tmp, env=ENV,
                                  capture_output=True, encoding="utf-8", timeout=30)

    def test_case_and_region_use_the_base_language(self):
        for lang in ("EN", "en-US", "en_GB"):
            with self.subTest(lang=lang):
                self.assertEqual(self.scan("--lang", lang).returncode, 1)
        self.assertEqual(self.scan(config={"lang": "en-US"}).returncode, 1)

    def test_a_language_name_is_a_usage_error(self):
        for lang in ("english", "en-invalid-garbage!!!"):
            with self.subTest(lang=lang):
                result = self.scan("--lang", lang)
                self.assertEqual(result.returncode, 2)
                self.assertIn("language code", result.stderr)

    def test_editor_and_mcp(self):
        self.assertTrue(check.lsp_diagnostics("file:///p/README.md", "Utilize this.", {"lang": "en-US"}))
        self.assertIn("utilize", mcp("scan_text", text="Utilize this.", lang="en-US"))
        self.assertIn('"findings": []', mcp("scan_text", text="Olá.", lang="pt-BR"))


def mcp(name, **arguments):
    reply = check.mcp_response({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                                "params": {"name": name, "arguments": arguments}})
    return reply["result"]["content"][0]["text"] if "result" in reply else json.dumps(reply)


class Rules(unittest.TestCase):
    def test_turkish_nouns_are_not_questions(self):
        for text in ("Alarmı kapat.", "Platformu seçin.", "Formu doldurun.", "Bu yılın platformudur.", "Hipotermi belirtilerini öğrenin.", "Hangi platformu?", "Hangi platformu seçtiniz?",
                     "Uygulama neden bildirim göndermiyor?", "Dosyayı indirmiyor mu?", "Mesajı göndermiş mi?", "Daha önce indirmiş miydiniz?"):
            with self.subTest(text=text):
                self.assertNotIn("question particle attached", found(text, "tr", "ui"))
        for text in ("Yarın gelirmi?", "Yarın gelirmi acaba?", "Yarın gelirmi bilmiyorum.", "Kaydetmek istermisiniz?"):
            with self.subTest(text=text):
                self.assertIn("question particle attached", found(text, "tr", "ui"))

    def test_plain_ui_labels(self):
        for text in ("Period", "Check the blue button labeled Save.", "Two items in red are out of stock.",
                     "Group by: Period", "Choose from 3 items in red or blue."):
            with self.subTest(text=text):
                self.assertEqual(found(text, "en", "ui"), [])
        self.assertIn("tidy closer", found("It just works. Period.", "en", "ui"))
        for text in ("Fields marked in red are required.", "Items in red are required.", "Fix the fields in red.",
                     "Check the fields in red and try again.", "Check the fields in red or contact support.", "Check the fields in red and yellow.", "Fix the items in red and purple.", "Check all boxes in red or orange.", "Fix the fields in red and submit the form."):
            with self.subTest(text=text):
                self.assertIn("color or position only", found(text, "en", "ui"))

    def test_store_fields(self):
        self.assertIn("wasted keyword", found("app,notes", "en", "store", "keywords"))
        self.assertEqual(found("Fast, free, offline", "en", "store", "description"), [])
        for text in ("Step #1: Pick a photo.", "Fixes issue #1.", "Adım #1: Fotoğraf seçin.", "Rule #1: back up your photos.",
                     "Player #1 starts the round.", "Question #1 of 10", "#1: Pick a photo.", "# 1 week before launch",
                     "Fixes #3, #2, and #1.", "Fixes #10 and #1.", "Select photo #1 and tap Save.", "### 1. Title"):
            with self.subTest(text=text):
                self.assertNotIn("store ranking claim", found(text, "en", "store", "description"))
        for text in ("The #1 planner", "#1 in productivity", "We're #1!", "Rated #1 by teams", "Türkiye'nin #1 uygulaması", "Plan more. #1 planner.", "We reached #1 in Germany.",
                     "🏆 #1 budgeting app in 30 countries", "• #1 in Finance", "★ #1 Photo Editor ★", "Currently #1 in Europe",
                     "Finans kategorisinde #1 uygulama.", "Notely: #1 Notes App", "Dünyada #1 uygulama", "App Store #1 planner",
                     "Today #1 in Finance", "Bugün #1 finans uygulaması"):
            with self.subTest(text=text):
                self.assertIn("store ranking claim", found(text, "en", "store", "description"))
        self.assertIn("wasted keyword", found("ÜCRETSİZ,not", "tr", "store", "keywords"))

    def test_long_sentence_is_strong_from_one_and_a_half_times_the_limit(self):
        levels = [dict(check.find("a, b, c, " + "word " * (n - 3), "en")).get(check.LONG_SENTENCE) for n in (20, 21, 29, 30)]
        self.assertEqual(levels, [None, "cap", "cap", "ban"])

    def test_store_labels_are_explained(self):
        for label in ("over limit: name 31/30", "repeated keyword: mail", "keyword already in name or subtitle: mail"):
            with self.subTest(label=label):
                self.assertNotIn("not found", check.explain_pattern(label))


class Glossary(unittest.TestCase):
    def terms(self, text):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "terms.csv"
            path.write_text(text, encoding="utf-8")
            return (check.load_glossary(path, "en"),
                    check.word_table(["use|utilize"], "en", Path(tmp), {"glossary": "terms.csv"}, offline=True))

    def test_a_forbidden_winner_is_shown_in_any_row_order(self):
        for rows in ("utilize,false\nuse,true", "use,true\nutilize,false"):
            with self.subTest(rows=rows):
                self.assertIn('forbids "use"', self.terms("en,forbidden\n" + rows)[1])

    def test_an_id_column_is_not_indonesian(self):
        for text in ("term,lang,id\nuse,en,42", "term,id,avoid\nuse,42,", "ID,term,avoid\n1,use,", "no,term,avoid\n1,use,"):
            with self.subTest(text=text):
                self.assertEqual([row[0] for row in self.terms(text)[0]], ["use"])


class Editor(unittest.TestCase):
    def ignored(self, uri, text):
        """The lines where the ignore quick fix is offered for the first mark."""
        span = check.lsp_diagnostics(uri, text)[0]["range"]
        actions = check.code_actions({"textDocument": {"uri": uri}, "range": span}, {uri: text}, {})
        return [a["edit"]["changes"][uri][0]["range"]["start"]["line"] for a in actions if a["title"].startswith("Ignore")]

    def test_ignore_goes_above_the_flagged_line(self):
        uri = "file:///project/README.md"
        for text, line in [("My files sync.\nUtilize this game-changer.", 1), ("Utilize this game-changer.", 0)]:
            self.assertEqual(self.ignored(uri, text), [line])
        # A document-wide rhythm mark goes away with any ignored line. It must not decide the place.
        text = "We save files.\nUtilize this game-changer.\nThey store books.\nYou read them.\nCats eat fish.\nBirds fly home."
        self.assertEqual(self.ignored(uri, text), [1])
        start = time.monotonic()
        self.ignored(uri, "\n".join(["Plain words go here now."] * 300 + ["Utilize this game-changer."]))
        self.assertLess(time.monotonic() - start, 2)
        # One ignore line cannot clear marks on two lines, so no fix is offered.
        for after in ("", "\n- Utilize this.", "\n# Utilize this"):
            self.assertEqual(self.ignored(uri, "Utilize this.\nIt is a game-changer." + after), [])


class Speed(unittest.TestCase):
    """Each case took many times longer when the work grew with the square of the length."""

    def test_long_input(self):
        def seconds(call):
            start = time.monotonic()
            call()
            return time.monotonic() - start
        words = "word " * 2000
        for name, call in {
            "many code spans": lambda: list(check.mechanical_edits("<code>a  b</code> go  now.\n" * 8000)),
            "open tags": lambda: list(check.mechanical_edits("<code x " * 30000)),
            "backtick runs": lambda: list(check.mechanical_edits(" ".join("`" * (i + 1) for i in range(700)))),
            "same sentence": lambda: check.compare("Pay 10 now. " * 2000, "Pay 11 now. " * 2000, "en"),
            "long sentence": lambda: check.compare(f"1 start {words}2", f"2 end {words}1", "en"),
        }.items():
            with self.subTest(name=name):
                self.assertLess(seconds(call), 2)


class StoreText(unittest.TestCase):
    def test_mcp_field_limits(self):
        self.assertIn("over limit: description 4001/4000",
                      mcp("scan_text", text="x" * 4001, lang="en", kind="store", field="description"))
        self.assertIn("over limit: keywords 102/100", mcp("scan_text", text="ç" * 51, lang="tr", kind="store", field="keywords"))
        self.assertIn("over limit: release_notes 501/500",
                      mcp("scan_text", text="x" * 501, lang="en", kind="store", field="release_notes", platform="google"))
        self.assertIn("repeated keyword: ısı", mcp("scan_text", text="ISI,ısı", lang="tr", field="keywords"))
        self.assertIn("over limit: title 31/30", mcp("scan_text", text="x" * 31, lang="en", kind="store", field="title"))
        self.assertIn('"findings": []', mcp("scan_text", text="x" * 4001, lang="en", kind="store"))
        self.assertIn("-32602", mcp("scan_text", text="x", lang="en", field="headline"))


if __name__ == "__main__":
    unittest.main()
