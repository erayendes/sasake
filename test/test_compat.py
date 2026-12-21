"""Smoke-test the 0.9.0 public options and Node hook entry points."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT / "skills/sasake/scripts/check.py"
HOOK = ROOT / "hooks/sasake.js"
ENV = {**os.environ, "SASAKE_TELEMETRY": "0", "GITHUB_TOKEN": "", "GITHUB_EVENT_PATH": ""}


class Compatibility(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=".")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        (self.root / ".git").mkdir()
        (self.root / "README.md").write_text("Open  widget...", encoding="utf-8")

    def cli(self, *args, code=0, data=""):
        result = subprocess.run([sys.executable, CHECK, *args], cwd=self.root, input=data, env=ENV,
                                capture_output=True, encoding="utf-8", timeout=15)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        self.assertNotIn(" is now --", result.stderr)
        return result.stdout

    def test_scan_options(self):
        rule = {"lang": "any", "name": "term", "kind": "ban", "regex": "widget"}
        (self.root / "rules.json").write_text(json.dumps([rule]), encoding="utf-8")
        result = self.cli("--scan", "README.md", "--kind", "docs", "--format", "json", "--lang", "en",
                          "--rules", "rules.json", "--strict", "--fix", code=1)
        self.assertEqual(json.loads(result)["findings"][0]["label"], "term")
        self.assertEqual((self.root / "README.md").read_text(encoding="utf-8"), "Open widget…")

    def test_word_options_and_tools(self):
        self.assertIn("--scan", self.cli("-h"))
        self.assertIn("--scan", self.cli("--help"))
        result = self.cli("--lang", "en", "--offline", "--store", "us", "--storefront", "143441",
                          "--play", "us", "--region", "us", "--volume", "--engines", "google,bing", "use|utilize")
        self.assertIn("store -  play -", result)
        self.assertEqual(self.cli("--suggest", "utilize", "--offline").strip(), "-")
        self.assertIn("Readability", self.cli("--readability", "README.md"))
        self.assertEqual(json.loads(self.cli("--compare", "README.md", "README.md", "--format", "json"))["findings"], [])
        ping = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "ping"})
        self.assertEqual(json.loads(self.cli("--mcp", data=ping + "\n"))["result"], {})

    def test_node_hooks(self):
        # Use an empty range to exercise ci without creating commits or sending PR comments.
        ci = subprocess.run(["node", HOOK, "ci", "HEAD", "HEAD"], cwd=ROOT, env=ENV,
                            capture_output=True, encoding="utf-8", timeout=20)
        self.assertEqual(ci.returncode, 0, ci.stdout + ci.stderr)
        self.assertIn("0 commit(s)", ci.stdout)
        scan = subprocess.run(["node", HOOK, "scan", "README.md"], cwd=self.root, env=ENV,
                              capture_output=True, encoding="utf-8", timeout=20)
        self.assertEqual(scan.returncode, 0, scan.stderr)
        self.assertIn('Add "lang"', scan.stderr)

    def test_installer_flags(self):
        for args in (["--only", "cursor"], ["--all"]):
            result = subprocess.run(["node", ROOT / "cli/sasake.js", "install", "--dry-run", *args],
                                    cwd=self.root, env=ENV, capture_output=True, encoding="utf-8", check=True)
            self.assertIn("would install", result.stdout)
            self.assertIn("Cursor", result.stdout)
