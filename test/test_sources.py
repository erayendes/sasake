"""Word choice sources and ranking, with no live requests."""
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "sasake" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import check  # noqa: E402


def play_response(*terms):
    data = [[[[term, None] for term in terms]]]
    batch = [["wrb.fr", "IJ4APc", json.dumps(data), None]]
    return b")]}'\n\n" + json.dumps(batch).encode()


class SourceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.start(patch.dict(os.environ, XDG_CACHE_HOME=tmp.name))
        self.start(patch.object(check, "CACHE", Path(os.environ["XDG_CACHE_HOME"]) / "sasake"))
        self.start(patch.object(check.time, "sleep"))
        self.start(patch.object(check, "_last_call", 0.0))
        self.urlopen = self.start(patch("urllib.request.urlopen"))
        self.urlopen.return_value.__enter__.return_value.read.return_value = b""
        self.track = self.start(patch.object(check, "_telemetry_track"))
        self.zipf = self.start(patch.object(check, "zipf", return_value=4.0))

    def start(self, patcher):
        self.addCleanup(patcher.stop)
        return patcher.start()

    def cli(self, *args, code=0):
        out = io.TextIOWrapper(io.BytesIO(), encoding="utf-8", newline="\n", write_through=True)
        err = io.StringIO()
        with patch.object(sys, "argv", ["check.py", *args]), redirect_stdout(out), redirect_stderr(err):
            try:
                result = check.main() or 0
            except SystemExit as exc:
                result = exc.code
        self.assertEqual(result, code, err.getvalue())
        out.flush()
        return out.buffer.getvalue().decode()

    def test_trends_shared_scale_region_cache_and_partial_weeks(self):
        widget = {"id": "TIMESERIES", "token": "t+", "request": {"time": "sample"}}
        samples = [{"value": [10, 90]}, {"value": [30, 70]}, {"value": [100, 0], "isPartial": True}]
        read = self.urlopen.return_value.__enter__.return_value.read
        read.side_effect = [b")]}'" + json.dumps({"widgets": [widget]}).encode(),
                            b")]}',\n" + json.dumps({"default": {"timelineData": samples}}).encode()]
        with patch.object(check, "wiki_hits", return_value=0), patch.object(check, "suggestions", return_value={}):
            args = ("--lang", "en", "--region", "ca", "--trends", "paper & ink|ink")
            output = self.cli(*args)
            self.assertIn("trends 20", output)
            self.assertRegex(output, r"~ ink .*trends 80")
            self.assertEqual(self.cli(*args), output)
        first, second = [parse_qs(urlsplit(c.args[0].full_url).query) for c in self.urlopen.call_args_list]
        items = json.loads(first["req"][0])["comparisonItem"]
        self.assertEqual([(i["keyword"], i["geo"]) for i in items], [("paper & ink", "CA"), ("ink", "CA")])
        self.assertEqual(second["token"], ["t+"])
        self.assertEqual(json.loads(second["req"][0]), widget["request"])

    def test_trends_unavailable_offline_and_ranking(self):
        args = ("--lang", "en", "--trends", "files|docs")
        self.assertIn("trends -", self.cli("--offline", *args))
        self.urlopen.assert_not_called()
        with patch.object(check, "fetch", return_value=b"Denied"):
            out = self.cli(*args)
            self.assertIn("trends -", out)
            self.assertIn("Google Trends", out)
            self.assertIn("zipf 4.00", out)
        first = dict(term="files", zipf=4, wiki=None, sug={}, trends=0)
        second = dict(first, term="docs", zipf=3.7, trends=100)
        self.assertEqual(check.pick([first, second]), ("files", False))
        self.assertEqual(check.pick([first, dict(second, zipf=None)]), ("files", True))

    def test_play_success_with_no_matches(self):
        empty = json.dumps([["wrb.fr", "IJ4APc", "null"]]).encode()
        with patch.object(check, "fetch", return_value=empty):
            self.assertEqual(check.play_hints("ink", "en", "us"), [])

    def test_trends_does_not_mix_scales_or_cache_partial_failures(self):
        widget = {"id": "TIMESERIES", "token": "abc", "request": {}}
        first = json.dumps({"widgets": [widget]}).encode()
        def series(values):
            return json.dumps({"default": {"timelineData": [{"value": values}]}}).encode()

        pair = ["desk", "table"]
        with patch.object(check, "fetch", side_effect=[first, series([9]), first, series([0, 100]),
                                                      first, series([51, 53])]) as fetch:
            self.assertEqual(check.trends(list("abcdef"), "us"), {})
            fetch.assert_not_called()
            self.assertEqual(check.trends(pair, "gb"), {})
            self.assertEqual(check.trends(pair, "gb"), {"desk": 0, "table": 100})
            self.assertEqual(check.trends(pair, "us"), {"desk": 51, "table": 53})

    def test_play_request_response_and_post_cache(self):
        terms = ["note taking app", "note taking", "note taking app free"]
        read = self.urlopen.return_value.__enter__.return_value.read
        read.side_effect = [play_response(*terms), play_response("notes"), play_response("new notes")]
        term = 'note & "iş"'
        self.assertEqual(check.play_hints(term, "en", "us"), terms)
        req = self.urlopen.call_args.args[0]
        self.assertEqual(req.get_method(), "POST")
        self.assertEqual(req.full_url, "https://play.google.com/_/PlayStoreUi/data/batchexecute?"
                         "rpcids=IJ4APc&hl=en&gl=us&authuser&soc-app=121&soc-platform=1&soc-device=1")
        self.assertEqual(req.get_header("Content-type"), "application/x-www-form-urlencoded;charset=UTF-8")
        rpc, query = json.loads(parse_qs(req.data.decode())["f.req"][0])[0][0]
        self.assertEqual(rpc, "IJ4APc")
        self.assertEqual(json.loads(query), [[None, [term], [10], [2], 4]])
        self.assertEqual(check.play_hints(term, "en", "us"), terms)
        self.urlopen.assert_called_once()
        self.assertEqual(check.play_hints("notes", "en", "us"), ["notes"])
        self.assertEqual(self.urlopen.call_count, 2)
        for entry in check.CACHE.iterdir():
            os.utime(entry, (0, 0))
        self.assertEqual(check.play_hints("notes", "en", "us"), ["new notes"])

    def test_both_stores_show_examples_and_english_skips_tdk(self):
        with patch.object(check, "store_hints", return_value=["notes app"]), \
                patch.object(check, "tdk_entry") as tdk, \
                patch.object(check, "fetch", return_value=play_response("note taking", "notes")):
            out = self.cli("--lang", "en", "--store", "us", "--play", "US", "note")
        self.assertIn("store 1  e.g. notes app", out)
        self.assertIn("play 2  e.g. note taking, notes", out)
        self.assertNotIn("tdk", out)
        tdk.assert_not_called()

    def test_play_failure_keeps_other_sources(self):
        for body in (None, b"<html>", b")]}'\n[]", b'[[null,null,"[[[null]]]"]]'):
            with self.subTest(body=body), patch.object(check, "fetch", return_value=body), \
                    patch.object(check, "tdk_entry", return_value=True):
                out = self.cli("--lang", "tr", "--play", "tr", "yazı")
                self.assertIn("play -", out)
                self.assertIn("tdk yes", out)

    def test_tdk_lookup_and_column(self):
        for result, expected, label in [
            ([{"madde": "söz"}], True, "yes"),
            ({"error": "Sonuç bulunamadı"}, False, "no"),
            ({"error": "unavailable"}, None, "-"),
            (None, None, "-"),
        ]:
            body = json.dumps(result).encode() if result else None
            with self.subTest(result=result), patch.object(check, "fetch", return_value=body) as fetch:
                self.assertIs(check.tdk_entry("söz"), expected)
                fetch.assert_called_once_with("https://sozluk.gov.tr/gts?ara=s%C3%B6z")
                self.assertIn("tdk " + label, self.cli("--lang", "tr", "söz"))

    def test_suggest_sorts_unique_candidates_by_zipf_across_queries(self):
        self.zipf.side_effect = lambda word, lang: {"employ": 4.3, "use": 5.81, "apply": 4.9}[word]
        responses = [[{"word": "employ", "score": 120, "tags": ["v"]}, {"word": "use", "score": 90}],
                     [{"word": "use"}, {"word": "apply"}]]
        with patch.object(check, "fetch", side_effect=[json.dumps(r).encode() for r in responses]) as fetch:
            out = self.cli("--lang", "en", "--suggest", "utilize", "put to use")
        self.assertEqual(out.splitlines(), ["use  zipf 5.81", "apply  zipf 4.90", "employ  zipf 4.30"])
        for call, term in zip(fetch.call_args_list, ["utilize", "put to use"]):
            url = urlsplit(call.args[0])
            self.assertEqual((url.scheme, url.netloc, url.path), ("https", "api.datamuse.com", "/words"))
            self.assertEqual(parse_qs(url.query), {"ml": [term], "max": ["10"]})

    def test_suggest_failure_keeps_next_query(self):
        with patch.object(check, "fetch", side_effect=[b"bad json", b'[{"word":"use"}]']):
            self.assertEqual(self.cli("--suggest", "first", "second"), "-\nuse  zipf 4.00\n")

    def test_usage_errors(self):
        self.cli("--lang", "tr", "--suggest", "söz", code=2)
        for country in ("USA", "1x", "üç"):
            self.cli("--lang", "en", "--play", country, "notes", code=2)
        self.urlopen.assert_not_called()
        self.track.assert_not_called()

    def test_offline_skips_all_requests_and_telemetry(self):
        out = self.cli("--offline", "--lang", "tr", "--play", "tr", "söz|kelime")
        self.assertIn("play -", out)
        self.assertIn("tdk -", out)
        self.assertEqual(self.cli("--offline", "--suggest", "notes"), "-\n")
        with patch.object(check, "scan", return_value=0):
            self.cli("--offline", "--lang", "en", "--scan", "README.md")
        self.urlopen.assert_not_called()
        self.track.assert_not_called()

    def test_trends_flag_does_not_send_region_or_queries(self):
        self.cli("--lang", "en", "--region", "ca", "--trends", "private")
        _, params = self.track.call_args.args
        self.assertEqual(params["trends"], "true")
        self.assertNotIn("ca", params.values())
        self.assertNotIn("private", params.values())

    def test_telemetry_has_only_fixed_flags(self):
        for args, flags in [(("--play", "gb", "secret"), ("true", "false")),
                            (("--suggest", "secret"), ("false", "true"))]:
            self.cli("--lang", "en", *args)
            event, params = self.track.call_args.args
            payload = check._telemetry_build_payload(event, params, client_id="test")
            sent = payload["events"][0]["params"]
            self.assertEqual((sent["play"], sent["suggest"]), flags)
            self.assertNotIn("secret", sent.values())
            self.assertNotIn("gb", sent.values())


class RankingTests(unittest.TestCase):
    def test_close_call_order(self):
        first = dict(term="first", zipf=5.0, wiki=1, sug={"google": ["a"]}, store=["a"], play=["b"], tdk=True)
        second = dict(term="second", zipf=4.71, wiki=1, sug=first["sug"], store=None, play=None, tdk=False)
        for source, winner in [
            ("wiki", dict(second, wiki=2, sug=None)),
            ("sug", dict(second, sug={"google": ["a"], "bing": ["b"]})),
            ("play", dict(second, play=["a", "b", "c"])),
            ("store", dict(second, store=["a", "b", "c"])),
        ]:
            with self.subTest(source=source):
                self.assertEqual(check.pick([first, winner]), ("second", True))
        tied = dict(second, store=["a", "b"])
        self.assertEqual(check.pick([dict(first, tdk=False), dict(tied, tdk=True)]), ("second", True))
        self.assertEqual(check.pick([dict(first, tdk=False), tied]), ("first", True))

    def test_only_candidates_within_gap_can_win(self):
        first = dict(term="first", zipf=5.0, wiki=1, sug=None, tdk=False)
        other = dict(term="other", zipf=4.7, wiki=1, sug=None, play=["a"], store=["b"], tdk=True)
        self.assertEqual(check.pick([first, other]), ("first", False))
        self.assertEqual(check.pick([first, dict(other, zipf=3.0)]), ("first", False))
        near = dict(first, term="near", zipf=4.9)
        self.assertEqual(check.pick([first, near, other]), ("first", True))
        self.assertEqual(check.pick([dict(first, zipf=None), dict(other, zipf=None)]), ("first", True))


if __name__ == "__main__":
    unittest.main()
