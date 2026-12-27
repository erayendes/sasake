"""Advice about a whole README, guide or changelog: length, a way to start and code detail."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "sasake" / "scripts"))
import check  # noqa: E402
import packs  # noqa: E402


def words(n):
    return ("The ferry left at noon. " * n).split()[:n]


def prose(n):
    return " ".join(words(n))


class Structure(unittest.TestCase):
    def marks(self, raw, kind="readme", limits=None):
        rules = packs.load(Path("."), {"limits": limits} if limits else {})[0]
        return {label.split(" (")[0]: (paragraph, level)
                for paragraph, labels in check.structure_groups(raw, check._paragraphs(raw, ".md"), kind, rules)
                for label, level in labels.items()}

    def test_long_readme_counts_prose_only(self):
        sections = "".join(f"## Install {i}\n{prose(200)}\n\n" for i in range(5))
        self.assertIn("long text", self.marks(sections))
        short = sections.replace(prose(200), prose(180))
        self.assertNotIn("long text", self.marks(short))
        self.assertNotIn("long text", self.marks(short + "```\n" + prose(500) + "\n```\n"))
        self.assertNotIn("long text", self.marks(sections, "docs"))

    def test_long_section_points_at_its_heading(self):
        raw = f"# Trip\n\nA short start.\n\n## Install\n\n{prose(150)}\n\n{prose(151)}\n"
        paragraph, level = self.marks(raw)["long section"]
        self.assertEqual((str(paragraph), paragraph.line, level), ("## Install", 5, "cap"))
        self.assertNotIn("long section", self.marks(raw.replace(prose(151), prose(150))))
        self.assertNotIn("long section", self.marks(raw, "ui"))

    def test_long_changelog_entry(self):
        raw = f"## 1.2.0\n\n- {prose(41)}\n- {prose(40)}\n"
        paragraph, level = self.marks(raw, "changelog")["long entry"]
        self.assertEqual((paragraph.line, level), (3, "cap"))
        self.assertEqual(self.marks(raw, "docs"), {})

    def test_project_limits_change_or_turn_off_a_check(self):
        raw = f"## Install\n\n{prose(120)}\n"
        self.assertEqual(self.marks(raw), {})
        self.assertEqual(set(self.marks(raw, limits={"readme": {"words": 100, "section": 100}})), {"long text", "long section"})
        long = f"## Install\n\n{prose(950)}\n"
        self.assertEqual(set(self.marks(long)), {"long text", "long section"})
        self.assertEqual(self.marks(long, limits={"readme": {"words": 0, "section": 0}}), {})

    def test_wrong_limits_are_an_error(self):
        for limits in ([], {"readme": 900}, {"poem": {"words": 9}}, {"readme": {"lines": 9}},
                       {"readme": {"words": -1}}, {"readme": {"words": True}}, {"changelog": {"words": 9}}):
            with self.subTest(limits=limits), self.assertRaises(ValueError):
                packs.load(Path("."), {"limits": limits})

    def test_no_quick_start(self):
        raw = f"# Trip\n\n{prose(160)}\n"
        self.assertEqual(self.marks(raw)["no quick start"], (None, "cap"))
        for start in ("## Install\n", "## Kurulum\n", "## Hızlı başlangıç\n", "```sh\nnpx trip\n```\n",
                      "Read the [installation guide](docs/a.md).\n", "    npx trip\n", "Run `npx trip`.\n"):
            with self.subTest(start=start):
                self.assertNotIn("no quick start", self.marks(raw + "\n" + start))
        self.assertNotIn("no quick start", self.marks(f"# Trip\n\n{prose(100)}\n"))
        self.assertNotIn("no quick start", self.marks(raw, "docs"))
        # A list of links or books has nothing to install.
        self.assertNotIn("no quick start", self.marks(f"# Books\n\n{prose(60)}\n\n- {prose(100)}\n"))

    def test_code_detail_in_release_notes_only(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "CHANGELOG.md")
            path.write_text("## 1.0\n\n- Refactor the sync code.\n", encoding="utf-8")
            labels = [label for _, group in check.file_groups(str(path), "en", "changelog", check.DEFAULT_RULES) for label in group]
            self.assertEqual(labels, ["code detail in release note"])
            self.assertEqual(list(check.file_groups(str(path), "en", "docs", check.DEFAULT_RULES)), [])

    def test_mcp_scan_and_explain(self):
        raw = f"# Trip\n\n{prose(160)}\n"
        found = json.loads(check.call_tool("scan_text", {"text": raw, "lang": "en", "kind": "readme"}))["findings"]
        self.assertIn(("no quick start", "notice", None), [(f["label"], f["severity"], f["line"]) for f in found])
        for label in ("no quick start", "long text (950 words, limit 900)", "long section (301 words, limit 300)",
                      "long entry (41 words, limit 40)", "code detail in release note"):
            self.assertIn("| Pattern |", check.explain_pattern(label), label)


if __name__ == "__main__":
    unittest.main()
