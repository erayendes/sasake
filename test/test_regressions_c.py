"""Black-box regressions for sasake 1.0.0. No network or installed skill required."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


CHECK = Path(__file__).resolve().parents[1] / "skills/sasake/scripts/check.py"
MARK = "No setup, no waiting."
DEEP = "[" * 10000 + '"Hi"' + "]" * 10000


def frame(method, **fields):
    body = json.dumps({"jsonrpc": "2.0", "method": method, **fields}).encode()
    return b"Content-Length: %d\r\n\r\n" % len(body) + body


class Findings(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=Path(__file__).parent)
        self.addCleanup(tmp.cleanup)
        self.cwd = Path(tmp.name)
        (self.cwd / ".git").mkdir()

    def write(self, name, text):
        path = self.cwd / name
        path.write_bytes(text.encode("utf-8"))
        return path

    def cli(self, *args, data=b"", timeout=10, python_args=()):
        return subprocess.run(
            [sys.executable, *python_args, CHECK, *args], cwd=self.cwd,
            env={**os.environ, "SASAKE_TELEMETRY": "0"}, capture_output=True,
            input=data, timeout=timeout,
        )

    def unchanged(self, text):
        file = self.write("x.md", text)
        result = self.cli("--lang", "en", "--scan", "x.md", "--fix")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(file.read_bytes(), text.encode())

    def test_url(self):
        self.unchanged("See [map](https://example.org/a...b).")

    def test_indented_code(self):
        self.unchanged('    value = "a  b..."')

    def test_quote(self):
        self.unchanged("He said “Wait...  here”.")

    def clean(self, text):
        self.write("x.md", text)
        result = self.cli("--lang", "en", "--scan", "x.md", "--strict")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_table(self):
        self.clean(f"Item | Note\n--- | ---\n1 | {MARK}")

    def test_backticks(self):
        self.clean(f"Use `` {MARK} `` today.")

    def test_code_scan(self):
        self.clean("    " + MARK)

    def test_json_lines(self):
        self.write("x.json", json.dumps([MARK, MARK], indent=2))
        result = self.cli("--lang", "en", "--scan", "x.json", "--format", "json")
        self.assertEqual(result.returncode, 0, result.stderr)
        findings = json.loads(result.stdout)["findings"]
        self.assertEqual([f["line"] for f in findings], [2, 3])

    def test_deep_json(self):
        self.write("x.json", DEEP)
        result = self.cli("--lang", "en", "--scan", "x.json")
        # Either finish the clean scan or report a controlled input error.
        self.assertIn(result.returncode, (0, 2), result.stderr)
        self.assertNotIn(b"Traceback", result.stderr)

    def added(self, old, new):
        self.write("old", old)
        self.write("new", new)
        result = self.cli("--compare", "old", "new")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(b"error: added", result.stdout)

    def test_relative_link(self):
        self.added("Read the guide.", "Read [the guide](guide.md).")

    def test_initial_name(self):
        # A first word counts as a name once it appears as one elsewhere (see test_compare).
        self.added("Alice signed in. Ask Alice.", "Bob signed in. Ask Bob.")

    def test_lsp_length(self):
        result = self.cli("--lsp", data=b"Content-Length: 18446744073709551616\r\n\r\n{}")
        self.assertNotIn(b"Traceback", result.stderr)

    def test_lsp_deep(self):
        doc = {"uri": (self.cwd / "x.md").as_uri(), "languageId": "markdown", "version": 1, "text": DEEP}
        data = (frame("initialize", id=0, params={}) + frame("initialized", params={})
                + frame("textDocument/didOpen", params={"textDocument": doc})
                + frame("shutdown", id=1) + frame("exit"))
        result = self.cli("--lsp", data=data)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout.rsplit(b"\r\n\r\n", 1)[-1])["id"], 1)

    def test_mcp_long(self):
        scan = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {
            "name": "scan_text", "arguments": {"text": "Open the door. " * 14000, "lang": "en"},
        }}
        ping = {"jsonrpc": "2.0", "id": 2, "method": "ping"}
        data = b"".join(json.dumps(msg).encode() + b"\n" for msg in (scan, ping))
        try:
            result = self.cli("--mcp", data=data, timeout=5)
        except subprocess.TimeoutExpired:
            self.fail("A 210 kB paragraph blocked scan_text and the following ping for 5 s")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([json.loads(line)["id"] for line in result.stdout.splitlines()], [1, 2])

    def test_missing_wordfreq(self):
        # -S isolates the base interpreter even on machines with wordfreq installed.
        result = self.cli("--offline", "--lang", "en", "use", python_args=("-S",))
        self.assertNotIn(b"CJK", result.stdout + result.stderr)
