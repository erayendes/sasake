"""Exercise check.py through the command line without network access."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


CHECK = Path(__file__).resolve().parents[1] / "skills" / "sasake" / "scripts" / "check.py"
CONTRAST = "Sadece bir uygulama değil, aynı zamanda bir rehber."
RULE = {"name": "project term", "regex": r"\bwidget\b", "lang": "any", "kind": "ban", "fix": "Try panel."}


class CheckCLI(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / ".git").mkdir()

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_bytes(text.encode("utf-8"))
        return path

    def cli(self, *args, code=0, cwd=None):
        result = subprocess.run(
            [sys.executable, str(CHECK), *args], cwd=cwd or self.root,
            env={**os.environ, "SASAKE_TELEMETRY": "0"},
            capture_output=True, encoding="utf-8",
        )
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result

    def test_ignore_is_scoped_and_fenced_examples_do_not_suppress(self):
        marker = "<!-- sasake-ignore-next-line -->\n"
        path = self.write("guide.md", marker + "Skip—this  one...\n~~~\n" + marker + "~~~\nCheck—this  line...")
        out = self.cli("--lang", "en", "--scan", path, "--fix", "--format", "json")
        self.assertEqual([f["line"] for f in json.loads(out.stdout)["findings"]], [6])
        self.assertIn("Skip—this  one...", path.read_text(encoding="utf-8"))
        self.assertTrue(path.read_text(encoding="utf-8").endswith("Check—this line…"))

    def test_skip_patterns_and_utf8_rules_like_project_config(self):
        self.write(".sasake.json", json.dumps({"lang": "en", "skip": ["/docs\\tmp/**"], "rules": "house.json"}))
        self.write("house.json", "\ufeff" + json.dumps([RULE]))
        self.write("docs/tmp/skip.md", "Widget.")
        self.write("docs/a.md", "Widget.")
        out = self.cli("--scan", "docs/tmp/skip.md", "docs/a.md", "--format", "json")
        self.assertEqual([f["path"] for f in json.loads(out.stdout)["findings"]], ["docs/a.md"])

    def test_rule_test_rejects_vacuous_cases(self):
        for samples in ({}, {"project term": {"hit": ["widget"], "miss": []}}):
            self.write("house.json", json.dumps({"rules": [RULE], "examples": samples}))
            self.assertIn("project term", self.cli("--test-rule", "house.json", code=2).stderr)
            self.write(".sasake.json", '{"packs":["house.json"]}')
            self.assertIn("project term", self.cli("--test-rule", code=2).stderr)

    def test_fix_preserves_bom_and_front_matter(self):
        header = "\ufeff---\ntitle: Wait  now...\n---\n"
        path = self.write("draft.md", header + "Try  again...")
        self.cli("--lang", "en", "--scan", path, "--fix")
        self.assertEqual(path.read_text(encoding="utf-8"), header + "Try again…")

    def test_paste_marks_survive_scan_and_fix_in_markdown_and_json(self):
        lines = [
            'See “:contentReference[oaicite:2]{index=2}”.',
            '<a href="https://example.org/?utm_source=chatgpt.com">Help</a>',
            "Bize [Company Email] üzerinden yazın.",
            '"Kay\u200bdet"',
            "[Map](https://example.org/a\u200bb)",
            "\ufeffAnother paragraph.",
        ]
        labels = ["citation code", "ChatGPT tracking", "unfilled placeholder"] + ["invisible character"] * 3
        for name, raw, numbers in [
            ("page.md", "\ufeff# Guide\n\n" + "\n\n".join(lines), range(3, 15, 2)),
            ("ui.json", "\ufeff" + json.dumps({"[Your Name]": lines}, indent=2), range(3, 9)),
        ]:
            with self.subTest(name=name):
                path = self.write(name, raw)
                out = self.cli("--lang", "de", "--scan", name, "--fix", "--strict", "--format", "json", code=1)
                self.assertEqual(json.loads(out.stdout)["findings"], [
                    {"path": name, "line": n, "label": label, "severity": "warning", "text": text}
                    for n, label, text in zip(numbers, labels, lines)
                ])
                self.assertEqual(path.read_bytes(), raw.encode())

    def test_code_bom_and_disabled_any_pack(self):
        text = "[Your Name] :contentReference[oaicite:2]{index=2} https://example.org/?utm_source=chatgpt.com a\u200bb"
        self.write("examples.md", f"\ufeff# Guide\n\n`{text}`\n\n~~~\n{text}\n~~~\n\n    {text}\n")
        self.write("examples.json", json.dumps([f"```\n{text}\n```", "~~~txt\n[Adınız]\n~~~"]))
        self.cli("--lang", "en", "--scan", "examples.md", "examples.json", "--strict")
        self.write(".sasake.json", '{"packs":["-any"]}')
        self.write("draft.md", text)
        self.cli("--lang", "en", "--scan", "draft.md", "--strict")

    def test_json_contract(self):
        self.write("guide.md", "# Help\n\nOpen the menu.\n\nJust\nclick—here.\n\n- Not only maps.\n")
        self.write("short.md", "Read this. " * 6)
        result = self.cli("--lang", "en", "--format", "json", "--scan", "guide.md", "short.md")
        data = json.loads(result.stdout)
        rhythm = "same rhythm (sentence length CV 0.00)"
        self.assertEqual(data, {"version": 1, "findings": [
            {"path": "guide.md", "line": 5, "label": "dash", "text": "Just click—here.", "severity": "warning"},
            {"path": "guide.md", "line": 5, "label": "filler word", "text": "Just click—here.", "severity": "notice"},
            {"path": "guide.md", "line": 8, "label": "contrast", "text": "- Not only maps.", "severity": "warning"},
            {"path": "short.md", "line": None, "label": rhythm, "text": rhythm, "severity": "warning"},
        ]})
        self.assertIs(type(data["version"]), int)
        for finding in data["findings"]:
            if finding["line"] is not None:
                self.assertIs(type(finding["line"]), int)
            for key in ("path", "label", "text", "severity"):
                self.assertIsInstance(finding[key], str)

    def test_changes_requires_compare(self):
        self.write("draft.md", "Save.")
        for args in [(), ("--scan", "draft.md"), ("--readability", "draft.md"),
                     ("--offline", "save"), ("--test-rule", "en"), ("--mcp",), ("--lsp",)]:
            with self.subTest(args=args):
                error = self.cli("--lang", "en", "--changes", *args, code=2).stderr
                self.assertIn("--changes requires --compare OLD NEW", error)

    def test_changes_use_project_rules_and_new_file_lines(self):
        self.write(".sasake.json", json.dumps({"lang": "tr", "rules": [RULE]}))
        self.write("old.md", "Dosyayı açın. Widget seçin.")
        self.write("docs/new.md", "# Başlık\n\nDosyayı açın.\nPaneli seçin.")
        out = self.cli("--changes", "--compare", "old.md", "docs/new.md")
        self.assertIn("docs/new.md:4\n  old: Widget seçin.\n  new: Paneli seçin.\n  why: project term\n",
                      out.stdout)

    def test_github_annotations(self):
        self.write("a.md", "\nJust click—here.")
        self.write("b.md", "Read this. " * 6)
        result = self.cli("--lang", "en", "--scan", "a.md", "b.md", "--format", "github", "--strict", code=1)
        rhythm = "same rhythm (sentence length CV 0.00)"
        self.assertEqual(result.stdout.splitlines(), [
            "::warning file=a.md,line=2,title=sasake dash::Just click—here.",
            "::notice file=a.md,line=2,title=sasake filler word::Just click—here.",
            f"::warning file=b.md,title=sasake {rhythm}::{rhythm}",
        ])

    def test_json_source_lines_and_github_escaping(self):
        self.write("a,b.json", '{\n  "skip—key": [\n    "A—B",\n    "A—B",\n    "10%—off\\nnow"\n  ]\n}')
        args = ("--lang", "en", "--scan", "a,b.json", "--format")
        findings = json.loads(self.cli(*args, "json").stdout)["findings"]
        self.assertEqual([f["line"] for f in findings], [3, 4, 5])
        self.assertEqual(self.cli(*args, "github").stdout.splitlines()[-1],
                         "::warning file=a%2Cb.json,line=5,title=sasake dash::10%25—off%0Anow")

    def test_text_and_exit_codes(self):
        clean = "Ayarlardan bildirimleri açabilirsiniz."
        self.write("t.md", f"{CONTRAST}\n\n{clean}\n")
        args = ("--lang", "tr", "--scan", "t.md")
        result = self.cli(*args)
        self.assertEqual(result.stdout.splitlines()[0], f"t.md:1: contrast: {CONTRAST}")
        self.assertNotIn("açabilirsiniz", result.stdout)
        self.assertEqual(self.cli(*args, "--strict", code=1).stdout, result.stdout)
        self.write("t.md", clean)
        self.assertEqual(json.loads(self.cli(*args, "--strict", "--format", "json").stdout),
                         {"version": 1, "findings": []})
        self.assertIn("--lang", self.cli("--scan", "t.md", code=2).stderr)

    def test_fix_protects_code_tables_indentation_and_hard_breaks(self):
        before = '  Wait...then  go...  \r\n“Save” —  now. `code...here  now` Go   home...\r\n'
        after = '  Wait…then go…  \r\n“Save” —  now. `code...here  now` Go home…\r\n'
        protected = (
            "````python\nA...b  c\n```\nMore...code  here\n````\n"
            "~~~\nA...b  c\n~~~\n"
            "+ ~~~js\n  const  s = 'stay...';\n  ~~~\n"
            "``a `b  c`...\nd  e...``\n"
            "| Word  one... | Word  two... |\nName  here... | Value  here...\n"
            "Keep....\n"
        )
        path = self.write("guide.md", before + protected)
        args = ("--lang", "en", "--scan", "guide.md", "--fix", "--format", "json")
        result = self.cli(*args)
        self.assertEqual(path.read_bytes(), (after + protected).encode())
        self.assertIn("guide.md: fixed 3 ellipses, 2 runs of spaces", result.stderr)
        self.assertIn("dash", [f["label"] for f in json.loads(result.stdout)["findings"]])
        self.assertEqual(self.cli(*args).stderr, "")

    def test_fix_markdown_links_and_multiline_inline_code(self):
        source = "[Help](guide.md)  Find  this... `a | b\ncode  stays...` now  done...\n```a  b...``` Wait ...\n"
        path = self.write("help.md", source)
        self.cli("--lang", "en", "--scan", "help.md", "--fix")
        self.assertEqual(path.read_text(encoding="utf-8"),
                         "[Help](guide.md)  Find this… `a | b\ncode  stays...` now done…\n```a  b...``` Wait …\n")

    def test_fix_pairs_backticks_only_within_one_list_item(self):
        for markers in [("-", "-", "-"), ("1.", "2.", "3."), ("  *", "  *", "  *")]:
            with self.subTest(markers=markers):
                first, middle, last = markers
                source = f"{first} Press ` to open.\n{middle} Run `git diff main...HEAD`.\n{last} Press ` again.\n"
                path = self.write("guide.md", source + "- Wait  here. Use `a...b\n  c  d` now.")
                self.cli("--lang", "en", "--scan", path, "--fix")
                self.assertEqual(path.read_text(encoding="utf-8"), source + "- Wait here. Use `a...b\n  c  d` now.")

    def test_fix_quotes_in_code_do_not_start_prose_quotes(self):
        for block in ['    echo "a', '\techo "a', '```sh\necho "a\n```']:
            with self.subTest(block=block):
                start = f"Run:\n\n{block}\n\n"
                path = self.write("guide.md", start + 'Then git  diff "x  y" now.')
                self.cli("--lang", "en", "--scan", path, "--fix")
                self.assertEqual(path.read_text(encoding="utf-8"), start + 'Then git diff "x  y" now.')

    def test_fix_only_changes_prose_around_quotes_and_links(self):
        protected = '“Wait...\r\nstay  here” [diff](../v1...v2) and https://example.org/a...b'
        path = self.write("guide.md", protected + " then  go...")
        quote = self.write("quote.md", '"Wait...  here"')
        self.cli("--lang", "en", "--scan", "guide.md", "quote.md", "--fix")
        self.assertEqual(path.read_bytes(), (protected + " then go…").encode())
        self.assertEqual(quote.read_text(encoding="utf-8"), '"Wait...  here"')

    def test_fix_json_preserves_keys_escapes_and_layout(self):
        raw = ('{\r\n  "Wait...  now"  : [ "Wait...now", {"x  y..." : "Go   home..."} ],\r\n'
               '  "a" : "\\u0041  word... `keep  this...`", "b": "```\\nA  b...\\n```"\r\n}\r\n')
        path = self.write("strings.json", raw)
        bad = self.write("bad.json", '{"key  name...": "A  b..."')
        self.cli("--lang", "en", "--scan", "strings.json", "bad.json", "--fix")
        expected = raw.replace("Wait...now", "Wait…now").replace("Go   home...", "Go home…")
        expected = expected.replace("0041  word...", "0041 word…")
        self.assertEqual(path.read_bytes(), expected.encode())
        self.assertEqual(bad.read_text(encoding="utf-8"), '{"key  name...": "A  b..."')

    def test_rules_extend_builtins_and_deduplicate_labels(self):
        self.write("rules.json", json.dumps([RULE, {**RULE, "kind": "cap", "lang": "en"}]))
        path = self.write("p.md", "Widget—here.")
        args = ("--lang", "en", "--scan", "p.md", "--rules", "rules.json", "--fix")
        findings = json.loads(self.cli(*args, "--format", "json").stdout)["findings"]
        self.assertEqual([(f["label"], f["severity"]) for f in findings],
                         [("dash", "warning"), ("project term", "warning")])
        self.assertIn("Try panel.", self.cli(*args).stdout)
        self.assertEqual(path.read_text(encoding="utf-8"), "Widget—here.")

    def test_bad_rules_and_config_are_usage_errors(self):
        path = self.write("p.md", "Wait  here...")
        args = ("--lang", "tr", "--scan", "p.md", "--fix")
        for bad in ("{", "{}", "[{}]", json.dumps([{**RULE, "regex": "("}]), json.dumps([{**RULE, "kind": "x"}])):
            with self.subTest(bad=bad):
                self.write("bad.json", bad)
                result = self.cli(*args, "--rules", "bad.json", code=2)
                self.assertIn("bad.json", result.stderr)
                self.assertNotIn("Traceback", result.stderr)
        for bad in ("{", "[]", '{"skip":"*"}', '{"lang":1}', '{"rules":null}'):
            with self.subTest(bad=bad):
                self.write(".sasake.json", bad)
                self.assertIn(".sasake.json", self.cli(*args, code=2).stderr)
        self.assertEqual(path.read_text(encoding="utf-8"), "Wait  here...")

    def test_project_defaults_rules_and_root_relative_skip(self):
        self.write(".sasake.json", json.dumps({
            "lang": "tr", "store": "tr", "rules": "rules.json", "ignored": True,
            "skip": ["docs/**/generated*.md", "docs/*.txt"],
        }))
        self.write("rules.json", json.dumps([RULE]))
        self.write("docs/guide.md", CONTRAST)
        self.write("docs/sub/keep.txt", "Widget.")
        skipped = [self.write("docs/" + name, "Widget  here...") for name in
                   ("generated.md", "sub/deep/generated2.md", "file.txt")]
        args = ("--format", "json", "--fix", "--scan", "guide.md", "sub/keep.txt",
                "generated.md", "sub/deep/generated2.md", "file.txt")
        cwd = self.root / "docs"
        findings = json.loads(self.cli(*args, cwd=cwd).stdout)["findings"]
        self.assertEqual([f["label"] for f in findings], ["contrast", "project term"])
        override = json.loads(self.cli("--lang", "en", *args, cwd=cwd).stdout)
        self.assertEqual([f["label"] for f in override["findings"]], ["project term"])
        for path in skipped:
            self.assertEqual(path.read_text(encoding="utf-8"), "Widget  here...")

    def test_inline_rules_from_scanned_project(self):
        self.write("project/.sasake.json", json.dumps({"lang": "de", "rules": [{**RULE, "lang": "de"}]}))
        self.write("project/readme.md", "Widget.")
        result = self.cli("--scan", "project/readme.md", "--strict", code=1)
        self.assertIn("project/readme.md:1: project term: Widget.", result.stdout)

    def test_project_cap_requires_a_second_mark(self):
        self.write("rules.json", json.dumps([{**RULE, "kind": "cap"}]))
        self.write("guide.md", "Widget.\n\nJust open the widget.")
        result = self.cli("--lang", "en", "--scan", "guide.md", "--rules", "rules.json",
                          "--format", "json", "--strict", code=1)
        findings = json.loads(result.stdout)["findings"]
        self.assertEqual([(f["line"], f["label"], f["severity"]) for f in findings],
                         [(3, "project term", "notice"), (3, "filler word", "notice")])

    def test_explicit_store_overrides_default(self):
        self.write(".sasake.json", '{"lang":"en","store":"unknown"}')
        self.assertIn("unknown store country", self.cli("--offline", "menu", code=2).stderr)
        self.assertIn("menu", self.cli("--offline", "--store", "us", "menu").stdout)


if __name__ == "__main__":
    unittest.main()
