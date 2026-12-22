"""Findings from the GPT-6.3 Astra review of 1.0.0."""
import json, os, subprocess, sys, tempfile, unittest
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
    def test_html_code_is_kept(self):
        def fix(text):
            return check.call_tool("fix_text", {"text": text})
        for text in ["<code>1...5</code>", "<pre>NAME  COUNT\nmail  3</pre>", '<pre class="x"><code>a  b</code></pre>',
                     "<kbd>a  b</kbd>", "<pre>a  b\n\nc  d"]:
            with self.subTest(text=text):
                self.assertEqual(fix(text), text)
        self.assertEqual(fix("Wait...  <code>1...5</code> then  go."), "Wait…  <code>1...5</code> then go.")
        self.assertEqual(fix("The `<pre>` tag keeps  spaces."), "The `<pre>` tag keeps spaces.")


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
        result = self.scan("--lang", "english")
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
        for text in ("Alarmı kapat.", "Platformu seçin.", "Formu doldurun.", "Bu yılın platformudur.", "Hangi platformu?"):
            with self.subTest(text=text):
                self.assertNotIn("question particle attached", found(text, "tr", "ui"))
        for text in ("Yarın gelirmi?", "Kaydetmek istermisiniz?"):
            with self.subTest(text=text):
                self.assertIn("question particle attached", found(text, "tr", "ui"))

    def test_plain_ui_labels(self):
        for text in ("Period", "Check the blue button labeled Save.", "Two items in red are out of stock."):
            with self.subTest(text=text):
                self.assertEqual(found(text, "en", "ui"), [])
        self.assertIn("tidy closer", found("It just works. Period.", "en", "ui"))
        for text in ("Fields marked in red are required.", "Items in red are required.", "Fix the fields in red."):
            with self.subTest(text=text):
                self.assertIn("color or position only", found(text, "en", "ui"))

    def test_store_fields(self):
        self.assertIn("wasted keyword", found("app,notes", "en", "store", "keywords"))
        self.assertEqual(found("Fast, free, offline", "en", "store", "description"), [])
        for text in ("Step #1: Pick a photo.", "Fixes issue #1.", "Adım #1: Fotoğraf seçin."):
            with self.subTest(text=text):
                self.assertNotIn("store ranking claim", found(text, "en", "store", "description"))
        self.assertIn("store ranking claim", found("The #1 planner", "en", "store", "description"))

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
        for text in ("term,lang,id\nuse,en,42", "term,id,avoid\nuse,42,"):
            with self.subTest(text=text):
                self.assertEqual([row[0] for row in self.terms(text)[0]], ["use"])


class Editor(unittest.TestCase):
    def test_ignore_goes_above_the_flagged_line(self):
        uri = "file:///project/README.md"
        for text, line in [("My files sync.\nUtilize this game-changer.", 1), ("Utilize this game-changer.", 0)]:
            span = check.lsp_diagnostics(uri, text)[0]["range"]
            actions = check.code_actions({"textDocument": {"uri": uri}, "range": span}, {uri: text}, {})
            edits = [a["edit"]["changes"][uri][0] for a in actions if a["title"].startswith("Ignore")]
            self.assertEqual([e["range"]["start"]["line"] for e in edits], [line])
        # One ignore line cannot clear marks on two lines, so no fix is offered.
        text = "Utilize this.\nIt is a game-changer."
        span = check.lsp_diagnostics(uri, text)[0]["range"]
        actions = check.code_actions({"textDocument": {"uri": uri}, "range": span}, {uri: text}, {})
        self.assertEqual([a for a in actions if a["title"].startswith("Ignore")], [])


class StoreText(unittest.TestCase):
    def test_mcp_field_limits(self):
        self.assertIn("over limit: description 4001/4000",
                      mcp("scan_text", text="x" * 4001, lang="en", kind="store", field="description"))
        self.assertIn("over limit: keywords 102/100", mcp("scan_text", text="ç" * 51, lang="tr", kind="store", field="keywords"))
        self.assertIn("over limit: release_notes 501/500",
                      mcp("scan_text", text="x" * 501, lang="en", kind="store", field="release_notes", platform="google"))
        self.assertIn("over limit: title 31/30", mcp("scan_text", text="x" * 31, lang="en", kind="store", field="title"))
        self.assertIn('"findings": []', mcp("scan_text", text="x" * 4001, lang="en", kind="store"))
        self.assertIn("-32602", mcp("scan_text", text="x", lang="en", field="headline"))


if __name__ == "__main__":
    unittest.main()
