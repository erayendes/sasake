"""Project terms and optional paid volume. No live data sources."""
import base64
import io
import json
import os
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "sasake" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import check  # noqa: E402


class WordTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=".")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        (self.root / ".git").mkdir()
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(self.root)
        self.start(patch.object(check, "CACHE", self.root / "cache"))
        self.start(patch.object(check, "_telemetry_track"))
        self.start(patch.object(check, "zipf", side_effect=lambda term, lang: 6 if term == "platform" else 4))
        self.start(patch.object(check, "wiki_hits", return_value=None))
        self.start(patch.object(check, "suggestions", return_value={}))
        self.urlopen = self.start(patch("urllib.request.urlopen"))
        self.start(patch.dict(os.environ))
        os.environ.pop("DATAFORSEO_LOGIN", None)
        os.environ.pop("DATAFORSEO_PASSWORD", None)

    def start(self, patcher):
        self.addCleanup(patcher.stop)
        return patcher.start()

    def cli(self, *args, code=0):
        out = io.TextIOWrapper(io.BytesIO(), encoding="utf-8", write_through=True)
        err = io.StringIO()
        with patch.object(sys, "argv", ["check.py", *args]), redirect_stdout(out), redirect_stderr(err):
            try:
                status = check.main() or 0
            except SystemExit as exc:
                status = exc.code
        self.assertEqual(status, code, err.getvalue())
        return err.getvalue() if code else out.buffer.getvalue().decode()

    def glossary(self, name, content=None):
        (self.root / ".sasake.json").write_text(json.dumps({"lang": "tr", "glossary": name}), encoding="utf-8")
        if content is not None:
            (self.root / name).write_text(content, encoding="utf-8")

    def test_json_conflict_warns_once_without_changing_winner(self):
        self.glossary("sasake-glossary.json", json.dumps({"terms": [
            {"term": "site", "lang": "tr", "avoid": ["platform"]}]}))
        (self.root / "docs").mkdir()
        os.chdir(self.root / "docs")
        out = self.cli("--offline", "platform|site")
        self.assertTrue(out.startswith("* platform"), out)
        self.assertEqual(out.count("! glossary:"), 1)
        self.assertIn('! glossary: this project uses "site" (sasake-glossary.json)\n', out)
        self.assertNotIn("! glossary", self.cli("--offline", "--lang", "en", "platform|site"))
        self.urlopen.assert_not_called()

    def test_csv_avoid_only_and_optional_columns(self):
        self.glossary("terms.csv", "term,lang,avoid\nsite,tr,ağ; platform\n")
        self.assertIn('uses "site" (terms.csv)', self.cli("--offline", "platform|sayfa"))
        self.assertNotIn("! glossary", self.cli("--offline", "sayfa|ağ"))
        self.glossary("terms.csv", "term\nsite\n")
        self.assertIn('uses "site"', self.cli("--offline", "site|sayfa"))

    def test_tbx_language_and_namespace(self):
        self.glossary("terms.tbx", """<martif xmlns="urn:example"><text><body><termEntry>
            <langSet xml:lang="en"><tig><term>platform</term></tig></langSet>
            <langSet xml:lang="tr-TR"><tig><term>site</term></tig></langSet>
            </termEntry></body></text></martif>""")
        out = self.cli("--offline", "site|platform")
        self.assertIn('uses "site" (terms.tbx)', out)
        self.assertNotIn('uses "platform"', out)

    def test_missing_or_invalid_glossary_is_a_usage_error(self):
        for name, content in [("missing.json", None), ("bad.json", "{}"),
                              ("bad.csv", "word\nsite\n"), ("bad.tbx", "<bad>")]:
            with self.subTest(name=name):
                self.glossary(name, content)
                self.assertIn(name, self.cli("--offline", "site", code=2))
        self.urlopen.assert_not_called()

    def test_volume_requires_flag_both_keys_and_online_mode(self):
        args = ("--lang", "en", "platform|site")
        self.assertNotIn("volume", self.cli("--volume", *args))
        os.environ["DATAFORSEO_LOGIN"] = "test"
        self.assertNotIn("volume", self.cli("--volume", *args))
        os.environ["DATAFORSEO_PASSWORD"] = "pass"
        self.assertNotIn("volume", self.cli(*args))
        self.assertNotIn("volume", self.cli("--volume", "--offline", *args))
        self.urlopen.assert_not_called()

    def test_volume_request_cache_and_winner(self):
        os.environ.update(DATAFORSEO_LOGIN="test", DATAFORSEO_PASSWORD="pass")
        rows = [{"keyword": "site", "search_volume": 700}, {"keyword": "platform", "search_volume": 0}]
        self.urlopen.return_value.__enter__.return_value.read.return_value = json.dumps(
            {"tasks": [{"result": rows}]}).encode()
        args = ("--volume", "--lang", "en", "platform|site", "website|site")
        out = self.cli(*args)
        self.assertRegex(out, r"^\* platform .*volume 0\n")
        self.assertIn("volume 700", out)
        self.assertIn("volume -", out)
        self.assertEqual(out, self.cli(*args))
        self.urlopen.assert_called_once()
        req = self.urlopen.call_args.args[0]
        self.assertEqual(req.get_method(), "POST")
        self.assertEqual(req.full_url, "https://api.dataforseo.com/v3/keywords_data/google_ads/search_volume/live")
        self.assertEqual(req.get_header("Authorization"), "Basic " + base64.b64encode(b"test:pass").decode())
        self.assertEqual(req.get_header("Content-type"), "application/json")
        self.assertEqual(json.loads(req.data), [{"language_code": "en", "keywords": ["platform", "site", "website"]}])


if __name__ == "__main__":
    unittest.main()
