"""Drive the language server through the same byte stream as an editor."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT / "skills/sasake/scripts/check.py"


def frame(method, params=None, **extra):
    data = json.dumps({"jsonrpc": "2.0", "method": method, "params": params, **extra},
                      ensure_ascii=False).encode()
    return f"Content-Length: {len(data)}\r\nContent-Type: application/vscode-jsonrpc; charset=utf-8\r\n\r\n".encode() + data


def document(event, uri, text=None):
    params = {"textDocument": {"uri": uri}}
    if event == "didOpen":
        params["textDocument"].update(text=text, languageId="markdown", version=1)
    elif event == "didChange":
        params["textDocument"]["version"] = 2
        params["contentChanges"] = [{"text": text}]
    elif text is not None:
        params["text"] = text
    return frame("textDocument/" + event, params)


class LanguageServer(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=".")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        (self.root / ".git").mkdir()

    def exchange(self, *messages):
        data = (frame("initialize", {}, id=0) + frame("initialized", {}) + b"".join(messages)
                + frame("shutdown", id=2) + frame("exit"))
        run = subprocess.run([sys.executable, CHECK, "--lsp"], cwd=self.root, input=data, capture_output=True,
                             timeout=15, env={**os.environ, "SASAKE_TELEMETRY": "0"})
        self.assertEqual(run.returncode, 0, run.stderr)
        replies = []
        remaining = run.stdout
        while remaining:
            header, sep, body = remaining.partition(b"\r\n\r\n")
            self.assertTrue(sep)
            self.assertRegex(header, rb"^Content-Length: [0-9]+$")
            length = int(header.split(b":")[1])
            self.assertGreaterEqual(len(body), length)
            replies.append(json.loads(body[:length]))
            self.assertEqual(replies[-1]["jsonrpc"], "2.0")
            remaining = body[length:]
        self.assertEqual(replies[0], {"jsonrpc": "2.0", "id": 0, "result": {
            "capabilities": {"textDocumentSync": 1},
            "serverInfo": {"name": "sasake", "version": json.loads((ROOT / "package.json").read_text())["version"]},
        }})
        self.assertEqual(replies[-1], {"jsonrpc": "2.0", "id": 2, "result": None})
        return replies[1:-1]

    def test_full_sync_and_shutdown(self):
        uri = (self.root / "read me.md").as_uri()
        line = "📂 Not only maps"
        opened, changed, closed, unknown = self.exchange(
            document("didOpen", uri, "# Guide\r\n\r\n" + line + "\r\nbut notes too."),
            document("didChange", uri, "Open the folder."),
            document("didClose", uri),
            frame("unknown", id="other"),
        )
        self.assertEqual(opened["method"], "textDocument/publishDiagnostics")
        self.assertEqual(opened["params"], {"uri": uri, "diagnostics": [{
            "range": {"start": {"line": 2, "character": 0}, "end": {"line": 2, "character": len(line) + 1}},
            "severity": 2, "source": "sasake", "message": "contrast",
        }]})
        for reply in (changed, closed):
            self.assertEqual(reply["method"], opened["method"])
            self.assertEqual(reply["params"], {"uri": uri, "diagnostics": []})
        self.assertEqual(unknown["id"], "other")
        self.assertEqual(unknown["error"]["code"], -32601)

    def test_project_language_kinds_skip_and_save(self):
        (self.root / ".sasake.json").write_text('{"lang":"en"}')
        project = self.root / "Türkçe içerik"
        project.mkdir()
        (project / ".sasake.json").write_text('{"lang":"tr","skip":["docs/generated*.md"],"packs":["-any"]}')
        uri = (project / "docs/guide.md").as_uri()
        skipped = (project / "docs/generated1.md").as_uri()
        opened, saved, ignored, caps = self.exchange(
            document("didOpen", uri, "Biliyorumki—burada.\n\n[Buraya tıklayın](url)"),
            document("didSave", uri),
            document("didOpen", skipped, "Biliyorumki"),
            document("didOpen", (self.root / "guide.md").as_uri(), "It was sent just now."),
        )
        self.assertEqual([d["message"] for d in opened["params"]["diagnostics"]],
                         ["ki written attached", "meaningless link text"])
        self.assertEqual(saved, opened)
        self.assertEqual(ignored["params"], {"uri": skipped, "diagnostics": []})
        notice, = caps["params"]["diagnostics"]
        self.assertEqual((notice["severity"], notice["message"]), (3, "passive voice; filler word"))

    def test_json_uses_actual_token_lines_for_repeated_and_escaped_values(self):
        uri = (self.root / "file.xcstrings").as_uri()
        reply, = self.exchange(document("didOpen", uri, '[\n"Error",\n"Error",\n"\\u0045rror"\n]'))
        self.assertEqual([d["range"]["start"]["line"] for d in reply["params"]["diagnostics"]], [1, 2, 3])

    def test_store_field_and_sentence_share_a_diagnostic(self):
        uri = (self.root / "store/name.txt").as_uri()
        reply, = self.exchange(document("didOpen", uri, "Free " + "x" * 26))
        diagnostic, = reply["params"]["diagnostics"]
        self.assertEqual(diagnostic["message"], "over limit: name 31/30; price in name or subtitle")
