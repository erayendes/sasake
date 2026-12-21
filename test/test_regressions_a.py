"""Reproducing tests for bugs found in sasake (do not fix product code here)."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

os.environ.setdefault("SASAKE_TELEMETRY", "0")
ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT / "skills/sasake/scripts/check.py"
sys.path.insert(0, str(CHECK.parent))
import check  # noqa: E402


def _lsp_frame(method, params=None, **extra):
    data = json.dumps({"jsonrpc": "2.0", "method": method, "params": params, **extra},
                      ensure_ascii=False).encode("utf-8")
    return f"Content-Length: {len(data)}\r\n\r\n".encode("ascii") + data


def _read_lsp_frames(raw: bytes):
    out = []
    pos = 0
    while pos < len(raw):
        end = raw.find(b"\r\n\r\n", pos)
        if end == -1:
            break
        headers = raw[pos:end].decode("ascii")
        length = int(headers.split(":", 1)[1].strip())
        start = end + 4
        out.append(json.loads(raw[start:start + length].decode("utf-8")))
        pos = start + length
    return out


class LionFindingsTests(unittest.TestCase):
    def test_zipf_unsupported_language_does_not_crash(self):
        # Reproduce a missing word list without depending on a populated uv cache.
        frequency = Mock(side_effect=LookupError("no word list"))
        with patch.dict(sys.modules, wordfreq=Mock(zipf_frequency=frequency)):
            table = check.word_table(["hello|world"], "th", ROOT, {}, offline=True)
        self.assertEqual(frequency.call_count, 2)
        self.assertEqual(table.count("zipf    -"), 2)
        self.assertNotIn("CJK", table)

    def test_long_line_scan_does_not_hang_on_decorative_bold_regex(self):
        # en.py "decorative bold" has O(N^2) backtracking on long lines without "**".
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "long.md"
            path.write_text(("word " * 20000) + "\n", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(CHECK), "--lang", "en", "--scan", str(path), "--format", "json"],
                cwd=tmp,
                capture_output=True,
                text=True,
                timeout=3,
                env={**os.environ, "SASAKE_TELEMETRY": "0"},
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout), {"version": 1, "findings": []})

    def test_fix_preserves_urls_containing_three_dots(self):
        # --fix replaces "..." with "…" inside Markdown link URLs, breaking the link target.
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "README.md"
            original = "See [the guide](https://example.com/a...b) for details.\n"
            path.write_text(original, encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(CHECK), "--lang", "en", "--scan", str(path), "--fix"],
                cwd=tmp,
                capture_output=True,
                text=True,
                env={**os.environ, "SASAKE_TELEMETRY": "0"},
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(path.read_text(encoding="utf-8"), original)

    def test_lsp_store_field_with_crlf_does_not_count_carriage_return(self):
        # store_groups() strips only "\n", so a 30-char name.txt with CRLF over LSP
        # gets flagged as 31/30.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            (root / ".git").mkdir()
            name_file = root / "fastlane" / "metadata" / "en-US" / "name.txt"
            name_file.parent.mkdir(parents=True)
            text = ("A" * 30) + "\r\n"
            stream = b"".join([
                _lsp_frame("initialize", {}, id=0),
                _lsp_frame("initialized", {}),
                _lsp_frame("textDocument/didOpen", {
                    "textDocument": {"uri": name_file.as_uri(), "languageId": "plaintext", "version": 1, "text": text}
                }),
                _lsp_frame("shutdown", id=1),
                _lsp_frame("exit"),
            ])
            result = subprocess.run(
                [sys.executable, str(CHECK), "--lsp"],
                cwd=root,
                input=stream,
                capture_output=True,
                timeout=10,
                env={**os.environ, "SASAKE_TELEMETRY": "0"},
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            msgs = _read_lsp_frames(result.stdout)
            diags = [m for m in msgs if m.get("method") == "textDocument/publishDiagnostics"]
            self.assertTrue(diags)
            self.assertEqual(diags[0]["params"]["diagnostics"], [])


if __name__ == "__main__":
    unittest.main()
