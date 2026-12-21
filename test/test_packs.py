"""Pack selection, project rules and the examples shipped with the skill."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT / "skills/sasake/scripts/check.py"
sys.path.insert(0, str(CHECK.parent))
import check  # noqa: E402
import packs  # noqa: E402


class PackTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=".")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        (self.root / ".git").mkdir()

    def write(self, path, value):
        (self.root / path).write_text(json.dumps(value), encoding="utf-8")

    def cli(self, *args, code=0):
        result = subprocess.run([sys.executable, CHECK, *args], cwd=self.root, capture_output=True,
                                encoding="utf-8", env={**os.environ, "SASAKE_TELEMETRY": "0"})
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout

    def scan(self, text, entries, kind="docs"):
        self.write(".sasake.json", {"lang": "en", "packs": entries})
        (self.root / "copy.md").write_text(text, encoding="utf-8")
        result = self.cli("--kind", kind, "--format", "json", "--scan", "copy.md")
        return [item["label"] for item in json.loads(result)["findings"]]

    def test_every_builtin_label_has_examples(self):
        for name, pack in packs.BUILTINS.items():
            with self.subTest(pack=name):
                self.assertIn(pack.LANG, ("any", "en", "tr"))
                self.assertIs(type(pack.DEFAULT), bool)
                self.assertTrue(pack.DESCRIPTION.strip())
                if pack.KINDS is not None:
                    self.assertIsInstance(pack.KINDS, tuple)
                    self.assertTrue(set(pack.KINDS) <= set(check.KINDS))
                labels = {label for _, label, _ in pack.SHAPES}
                if pack.PHRASES:
                    labels.add("stock phrase")
                self.assertEqual(labels, set(pack.EXAMPLES))
                for cases in pack.EXAMPLES.values():
                    self.assertTrue(cases["hit"])
                    self.assertTrue(cases["miss"])

    def test_defaults_follow_language_and_kind(self):
        self.assertIn("contrast", check.marks("Not only maps.", "en"))
        self.assertNotIn("contrast", check.marks("Not only maps.", "tr"))
        self.assertIn("ki written attached", check.marks("Biliyorumki", "tr"))
        self.assertEqual(check.marks("Biliyorumki—here.", "de"), ["dash"])
        self.assertEqual(self.scan("Error", [], "ui"), ["error without cause"])
        self.assertEqual(self.scan("Error", []), [])
        self.assertEqual(self.scan("Click here", [], "readme"), ["meaningless link text"])
        self.assertEqual(self.scan("#1 planner", [], "store"), ["store ranking claim"])
        self.assertEqual(self.scan("#1 planner", []), [])

    def test_pack_switches_apply_to_shapes_phrases_and_kinds(self):
        self.assertEqual(self.scan("Utilize this—now. Not only maps.", ["-en"]), ["dash"])
        self.assertEqual(self.scan("Error", ["-ui"], "ui"), [])
        self.assertEqual(self.scan("Click here", ["-docs", "+docs"], "ui"), ["meaningless link text"])
        self.assertEqual(self.scan("Best app", ["-store"], "store"), [])
        self.assertEqual(self.scan("Not only maps—pins.", ["-any", "-en", "en"]), ["contrast"])

    def test_disabled_pack_can_be_added_by_name(self):
        with patch.object(packs.BUILTINS["docs"], "DEFAULT", False):
            for names, expected in [([], []), (["docs"], [("meaningless link text", "ban")])]:
                rules, _ = packs.load(self.root, {"packs": names})
                self.assertEqual(check.find("Here", "en", rules, "ui"), expected)

    @unittest.skipUnless("inclusive" in packs.BUILTINS, "inclusive pack is supplied separately")
    def test_inclusive_is_opt_in(self):
        pack = packs.BUILTINS["inclusive"]
        self.assertFalse(pack.DEFAULT)
        label, cases = next(iter(pack.EXAMPLES.items()))
        for names, expected in [([], False), (["inclusive"], True)]:
            rules, _ = packs.load(self.root, {"packs": names})
            found = check.find(cases["hit"][0], "en" if pack.LANG == "any" else pack.LANG, rules)
            self.assertEqual(any(mark == label or mark.startswith(label + ":") for mark, _ in found), expected)

    def test_rule_cli_and_project_pack(self):
        self.assertRegex(self.cli("--test-rule"), r"^\d+ rules, \d+ examples, 0 failures\n$")
        self.assertRegex(self.cli("--test-rule", "tr:ki written attached"), r"^1 rules, \d+ examples, 0 failures")
        rule = {"lang": "en", "name": "project term", "regex": r"\bwidget\b", "kind": "ban"}
        data = {"rules": [rule], "examples": {"project term": {"hit": ["Widget"], "miss": ["Panel"]}}}
        self.write("house.json", data)
        self.assertEqual(self.cli("--test-rule", "house.json"), "1 rules, 2 examples, 0 failures\n")
        self.assertEqual(self.scan("Widget", ["house.json"]), ["project term"])
        self.assertEqual(self.cli("--test-rule", "house:project term"), "1 rules, 2 examples, 0 failures\n")
        data["examples"]["project term"]["hit"].append("Örnek")
        self.write("house.json", data)
        failure = 'FAIL house.json:project term hit "Örnek"\n'
        self.assertEqual(self.cli("--test-rule", "house.json", code=1), failure + "1 rules, 3 examples, 1 failures\n")
        self.assertIn(failure, self.cli("--test-rule", code=1))

    def test_bad_pack_is_a_usage_error(self):
        for entries in ("ui", [42], ["missing"], ["bad.json"]):
            self.write("bad.json", {"rules": [], "examples": {"term": {"hit": 1}}})
            self.write(".sasake.json", {"packs": entries})
            self.cli("--test-rule", code=2)
        self.write(".sasake.json", {})
        self.cli("--test-rule", "tr:missing", code=2)
