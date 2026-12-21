"""Failing tests for bugs found in the 1.0.0 full test pass. Each test describes the expected behaviour."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "sasake" / "scripts"
CHECK = SCRIPTS / "check.py"
sys.path.insert(0, str(SCRIPTS))
import check  # noqa: E402

CONTRAST_EN = "It is not just an app, it is a guide."
ENV = {**os.environ, "SASAKE_TELEMETRY": "0"}


def lsp_frame(method, params=None, **extra):
    data = json.dumps({"jsonrpc": "2.0", "method": method, "params": params, **extra}, ensure_ascii=False).encode()
    return f"Content-Length: {len(data)}\r\n\r\n".encode() + data


def lsp_replies(stdout: bytes) -> list:
    replies, rest = [], stdout
    while rest:
        header, sep, body = rest.partition(b"\r\n\r\n")
        if not sep:
            break
        length = int(header.split(b":")[1])
        replies.append(json.loads(body[:length]))
        rest = body[length:]
    return replies


class Project(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        (self.root / ".git").mkdir()

    def write(self, name, data):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data if isinstance(data, bytes) else data.encode("utf-8"))
        return path

    def cli(self, *args, data=None):
        return subprocess.run([sys.executable, str(CHECK), *args], cwd=self.root, env=ENV, input=data,
                              capture_output=True, encoding="utf-8", timeout=60)

    def labels(self, *paths, lang="en"):
        result = self.cli("--lang", lang, "--format", "json", "--scan", *paths)
        self.assertEqual(result.returncode, 0, result.stderr)
        return [f["label"] for f in json.loads(result.stdout)["findings"]]


class CrashOnDeepNesting(Project):
    """json.loads raises RecursionError, which is not a ValueError, on deeply nested brackets."""

    def test_scan_and_fix_do_not_crash_on_deeply_nested_brackets(self):
        self.write("deep.md", "[" * 100000 + "\n")
        for extra in ((), ("--fix",)):
            with self.subTest(extra=extra):
                result = self.cli("--lang", "en", "--scan", "deep.md", *extra)
                self.assertNotIn("Traceback", result.stderr)
                self.assertEqual(result.returncode, 0, result.stderr[-500:])

    def test_lsp_survives_a_deeply_nested_document(self):
        uri = (self.root / "deep.md").as_uri()
        data = (lsp_frame("initialize", {}, id=0) + lsp_frame("initialized", {})
                + lsp_frame("textDocument/didOpen", {"textDocument": {
                    "uri": uri, "languageId": "markdown", "version": 1, "text": "[" * 100000}})
                + lsp_frame("shutdown", id=2) + lsp_frame("exit"))
        run = subprocess.run([sys.executable, str(CHECK), "--lsp"], cwd=self.root, input=data,
                             capture_output=True, timeout=60, env=ENV)
        self.assertNotIn(b"Traceback", run.stderr)
        self.assertIn({"jsonrpc": "2.0", "id": 2, "result": None}, lsp_replies(run.stdout))
        self.assertEqual(run.returncode, 0)


class FixChangesMeaning(Project):
    def test_fix_keeps_three_dots_inside_urls(self):
        text = ("# Changelog\n\n## 1.0.0\n\n- Faster sync.\n\n"
                "See the [full diff](https://github.com/o/r/compare/v0.9.0...v1.0.0).\n\n"
                "[1.0.0]: https://github.com/o/r/compare/v0.9.0...v1.0.0\n")
        path = self.write("CHANGELOG.md", text)
        self.cli("--lang", "en", "--scan", "CHANGELOG.md", "--fix")
        self.assertEqual(path.read_text(encoding="utf-8"), text)

    def test_fix_keeps_indented_code_blocks(self):
        text = "Usage:\n\n    install     copy the skill\n    where       show the folder\n"
        path = self.write("README.md", text)
        self.cli("--lang", "en", "--scan", "README.md", "--fix")
        self.assertEqual(path.read_text(encoding="utf-8"), text)


class MissedMarksInLocalizationFiles(Project):
    def test_xcstrings_source_strings_stored_as_keys_are_scanned(self):
        catalog = {"sourceLanguage": "en", "strings": {CONTRAST_EN: {}}, "version": "1.0"}
        self.write("Localizable.xcstrings", json.dumps(catalog, indent=2))
        self.assertIn("contrast", self.labels("Localizable.xcstrings"))

    def test_strings_and_po_values_are_scanned(self):
        files = {
            "en.lproj/Localizable.strings": f'"tagline" = "{CONTRAST_EN}";\n',
            "locale/en.po": f'msgid "tagline"\nmsgstr "{CONTRAST_EN}"\n',
        }
        for name, text in files.items():
            with self.subTest(name=name):
                self.write(name, text)
                self.assertIn("contrast", self.labels(name))

    def test_json_with_utf8_bom_is_read_as_json(self):
        self.write("locales/en.json", "\ufeff" + json.dumps({"tagline": CONTRAST_EN}))
        self.assertIn("contrast", self.labels("locales/en.json"))


class FalseMarksOnPlainText(unittest.TestCase):
    def test_plain_conditional_is_not_a_contrast(self):
        for lang, text in [("en", "If the app is not open, it is safe to update."),
                           ("en", "If you do not see the file, it's in the Trash."),
                           ("tr", "Şifre doğru değil, tekrar deneyin.")]:
            with self.subTest(text=text):
                self.assertNotIn("contrast", [label for label, _ in check.find(text, lang)])


class CompareMisses(unittest.TestCase):
    def test_nothing_to_everything_is_a_negation_change(self):
        for old, new in [("Nothing leaves your device.", "Everything leaves your device."),
                         ("Nobody can see your notes.", "Everybody can see your notes."),
                         ("None of your photos are uploaded.", "All of your photos are uploaded.")]:
            with self.subTest(old=old):
                kinds = [f["kind"] for f in check.compare(old, new, "en")]
                self.assertTrue(any(k.startswith("negation") for k in kinds), kinds)

    def test_thousands_separator_is_not_a_new_number(self):
        findings = check.compare("Keep up to 1,000 notes.", "Keep up to 1000 notes.", "en")
        self.assertEqual([f for f in findings if f["severity"] == "error"], [])


class SkipGlobs(Project):
    def test_trailing_slash_glob_skips_the_folder_as_in_the_hooks(self):
        # hooks/sasake.js globRe turns "docs/" into "docs/**"; the scan must leave out the same files.
        self.write(".sasake.json", json.dumps({"skip": ["docs/"]}))
        self.write("docs/a.md", CONTRAST_EN + "\n")
        self.assertEqual(self.labels("docs/a.md"), [])


class LineNumbers(Project):
    def test_unicode_line_separator_does_not_shift_lines(self):
        # Editors, git and GitHub annotations count \n, \r\n and \r only.
        self.write("a.md", "Intro\u2028still intro.\n\n" + CONTRAST_EN + "\n")
        result = self.cli("--lang", "en", "--format", "json", "--scan", "a.md")
        lines = [f["line"] for f in json.loads(result.stdout)["findings"] if f["label"] == "contrast"]
        self.assertEqual(lines, [3])


class LspStoreLimits(Project):
    def test_crlf_does_not_count_toward_a_store_field_limit(self):
        path = self.root / "fastlane" / "metadata" / "en-US" / "name.txt"
        path.parent.mkdir(parents=True)
        messages = [d["message"] for d in check.lsp_diagnostics(path.as_uri(), "A" * 30 + "\r\n")]
        self.assertFalse(any("over limit" in m for m in messages), messages)


class ReadErrors(Project):
    def test_non_utf8_file_error_names_the_file(self):
        self.write("a.md", "Open the menu.\n")
        self.write("b.md", b"Caf\xe9 au lait.\n")
        result = self.cli("--lang", "en", "--scan", "a.md", "b.md")
        self.assertIn("b.md", result.stderr)


class MCPFindings(unittest.TestCase):
    def call(self, **args):
        request = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "scan_text", "arguments": args}}
        with patch.dict(os.environ, {"SASAKE_TELEMETRY": "0"}):
            response = check.mcp_response(request)
        return json.loads(response["result"]["content"][0]["text"])["findings"]

    def test_uppercase_lang_accepted_by_the_schema_runs_the_same_rules(self):
        lower = [f["label"] for f in self.call(text=CONTRAST_EN, lang="en")]
        upper = [f["label"] for f in self.call(text=CONTRAST_EN, lang="EN")]
        self.assertIn("contrast", lower)
        self.assertEqual(upper, lower)

    def test_batch_is_answered_for_protocol_2025_03_26(self):
        # MCP 2025-03-26, which the server accepts, says servers MUST support receiving JSON-RPC batches.
        lines = [
            {"jsonrpc": "2.0", "id": 0, "method": "initialize", "params": {"protocolVersion": "2025-03-26"}},
            [{"jsonrpc": "2.0", "id": 1, "method": "ping"}, {"jsonrpc": "2.0", "id": 2, "method": "ping"}],
        ]
        run = subprocess.run([sys.executable, str(CHECK), "--mcp"], input="".join(json.dumps(m) + "\n" for m in lines),
                             capture_output=True, encoding="utf-8", timeout=30, env=ENV)
        replies = [json.loads(line) for line in run.stdout.splitlines()]
        self.assertEqual(replies[0]["result"]["protocolVersion"], "2025-03-26")
        self.assertIsInstance(replies[1], list)
        self.assertEqual(sorted(r["id"] for r in replies[1]), [1, 2])


if __name__ == "__main__":
    unittest.main()
