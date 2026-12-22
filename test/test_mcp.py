"""Exercise the stdio server with no network or installed Python packages."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "sasake" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import check  # noqa: E402


def request(identifier, method, params=None):
    message = {"jsonrpc": "2.0", "method": method}
    if identifier is not None:
        message["id"] = identifier
    if params is not None:
        message["params"] = params
    return message


def call(identifier, name, **args):
    return request(identifier, "tools/call", {"name": name, "arguments": args})


class MCPTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / ".git").mkdir()

    def run_check(self, *args, data=""):
        result = subprocess.run([sys.executable, str(SCRIPTS / "check.py"), *args],
                                input=data, capture_output=True, encoding="utf-8", timeout=20,
                                env={**os.environ, "SASAKE_TELEMETRY": "0"}, cwd=self.root)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def exchange(self, *messages):
        data = "".join((msg if isinstance(msg, str) else json.dumps(msg)) + "\n" for msg in messages)
        replies = [json.loads(line) for line in self.run_check("--mcp", data=data).splitlines()]
        self.assertEqual([reply["id"] for reply in replies],
                         [msg["id"] if isinstance(msg, dict) else None for msg in messages
                          if not isinstance(msg, dict) or "id" in msg])
        for reply in replies:
            self.assertEqual(reply["jsonrpc"], "2.0")
        return replies

    def test_protocol_and_tools(self):
        sample = "Sadece bir uygulama değil, aynı zamanda bir rehber."
        replies = self.exchange(
            request(0, "initialize", {"protocolVersion": "2025-03-26"}),
            request(None, "notifications/initialized"),
            request("list", "tools/list"),
            call(2, "check_words", lang="en", sets=["use|utilize"], store="us", play="us", offline=True),
            call(3, "scan_text", text=sample, lang="tr", kind="docs"),
            call(4, "compare_texts", old="Save files.", new="Save 12 files.", lang="en"),
            call(5, "explain_pattern", label="contrast"),
            call(6, "explain_pattern", label="contrst"),
        )
        init = replies[0]["result"]
        self.assertEqual(init["protocolVersion"], "2025-03-26")
        self.assertEqual(init["capabilities"], {"tools": {}})
        self.assertEqual(init["serverInfo"]["name"], "sasake")
        self.assertTrue(init["serverInfo"]["version"])
        tools = replies[1]["result"]["tools"]
        self.assertCountEqual([tool["name"] for tool in tools],
                              ["check_words", "scan_text", "compare_texts", "explain_pattern", "fix_text"])
        for tool in tools:
            schema = tool["inputSchema"]
            self.assertEqual(schema["type"], "object")
            self.assertTrue(set(schema["required"]) <= schema["properties"].keys())

        table, scan, compare, row, unknown = [r["result"]["content"][0]["text"] for r in replies[2:]]
        self.assertEqual(table, self.run_check("--offline", "--lang", "en", "--store", "us",
                                               "--play", "us", "use|utilize"))
        self.assertEqual(json.loads(scan), {"version": 1, "findings": [
            {"path": "<text>", "line": 1, "label": "contrast", "severity": "warning", "text": sample}]})
        self.assertEqual(json.loads(compare), {"version": 1, "findings": [
            {"severity": "error", "kind": "added number", "value": "12"}]})
        self.assertIn("Contrast reveal", row)
        self.assertIn("| Ban | Say Y with its reason |", row)
        self.assertIn("not found", unknown)
        self.assertIn("contrast", unknown)

    def test_builtin_shape_labels_resolve_to_reference_rows(self):
        for shapes in check.SHAPES.values():
            for _, label, _ in shapes:
                with self.subTest(label=label):
                    self.assertIn("| Pattern |", check.explain_pattern(label))

    def test_fix_text_and_optional_trends(self):
        fixed, table = self.exchange(
            call(1, "fix_text", text="Go  now... `skip  me...`\n> Stay  here..."),
            call(2, "check_words", lang="en", sets=["read|write"], offline=True, trends=True, region="gb"))
        self.assertEqual(fixed["result"]["content"][0]["text"], "Go now… `skip  me...`\n> Stay  here...")
        self.assertIn("trends -", table["result"]["content"][0]["text"])

    def test_server_offline_cannot_be_overridden(self):
        with patch.object(check, "fetch") as fetch, patch.object(check, "_telemetry_track") as track:
            reply = check.mcp_response(call(7, "check_words", lang="en", sets=["ink"], offline=False,
                                            trends=True), offline=True)
            self.assertIn("trends -", reply["result"]["content"][0]["text"])
            fetch.assert_not_called()
            track.assert_not_called()

    def test_every_builtin_label_is_explained(self):
        labels = {name for pack in check.packs.BUILTINS.values() for name in pack.EXAMPLES}
        labels |= {check.LONG_SENTENCE, "same rhythm (cv 0.12)", "stock phrase: in order to (try: to)"}
        missing = [label for label in sorted(labels) if "not found" in check.explain_pattern(label).lower()]
        self.assertEqual(missing, [])

    def test_explain_scoped_and_project_rules(self):
        settings = {"rules": [{"name": "internal term", "regex": "placeholder", "lang": "en",
                               "kind": "ban", "fix": "Use the name from the menu."}]}
        (self.root / ".sasake.json").write_text(json.dumps(settings))
        replies = self.exchange(*(call(i, "explain_pattern", label=label) for i, label in enumerate(
            ["error without cause", "stock phrase: utilize (try: use)", "internal term"])))
        messages = [r["result"]["content"][0]["text"] for r in replies]
        self.assertIn("ui", messages[0])
        self.assertIn("use", messages[1])
        self.assertIn("Use the name from the menu.", messages[2])

    def test_versions(self):
        versions = ["2024-11-05", "2025-06-18", "unknown"]
        replies = self.exchange(*(request(i, "initialize", {"protocolVersion": version})
                                  for i, version in enumerate(versions)))
        self.assertEqual([r["result"]["protocolVersion"] for r in replies],
                         ["2024-11-05", "2025-06-18", "2025-06-18"])

    def test_project_settings_apply_to_inline_inputs(self):
        settings = {"glossary": "terms.csv", "store": "tr",
                    "rules": [{"name": "project term", "regex": "widget", "lang": "en", "kind": "ban"}]}
        (self.root / ".sasake.json").write_text(json.dumps(settings), encoding="utf-8")
        (self.root / "terms.csv").write_text("term,lang\nsite,tr\n", encoding="utf-8")
        words, scan = self.exchange(
            call(1, "check_words", sets=["SİTE|platform"], lang="tr", offline=True),
            call(2, "scan_text", text="Open the widget.", lang="en"))
        table = words["result"]["content"][0]["text"]
        self.assertIn("store -", table)
        self.assertIn('! glossary: this project uses "site" (terms.csv)', table)
        findings = json.loads(scan["result"]["content"][0]["text"])["findings"]
        self.assertEqual([f["label"] for f in findings], ["project term"])

    def test_errors_and_recovery(self):
        replies = self.exchange(
            "{", request(1, "no/method"), request(2, "tools/call", []),
            call(3, "scan_text", text="missing language"),
            call(4, "check_words", lang="en", sets="one|two", offline=True),
            call(5, "check_words", lang="en", sets=["a"], offline="false"),
            call(6, "unknown"), call(7, "scan_text", text="a", lang="en", kind="bad"),
            call(8, "check_words", lang="en", sets=["a"], offline=True, store="xx"),
            request(9, "ping"))
        self.assertEqual([r["error"]["code"] for r in replies[:-2]], [-32700, -32601] + [-32602] * 6)
        self.assertTrue(replies[-2]["result"]["isError"])
        self.assertEqual(replies[-1]["result"], {})

    def test_telemetry_only_names_known_tools_and_respects_offline(self):
        with patch.object(check, "_telemetry_track") as track:
            check.mcp_response(call(1, "unknown"))
            check.mcp_response(call(2, "check_words", sets=["secret"], lang="en", offline=True))
            check.mcp_response(call(3, "scan_text", lang="en", text="private"))
            track.assert_called_once_with("mcp_call", {"tool": "scan_text"})


if __name__ == "__main__":
    unittest.main()
