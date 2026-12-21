"""Check the public scan schema against real CLI output and MCP tool results."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT / "skills/sasake/scripts/check.py"
SCHEMA = json.loads((ROOT / "schema/scan.json").read_text(encoding="utf-8"))
TYPES = {"object": dict, "array": list, "integer": int, "string": str, "null": type(None)}


def validate(value, schema, path="$"):
    types = schema["type"]
    if isinstance(types, str):
        types = [types]
    if type(value) not in [TYPES[t] for t in types]:
        raise AssertionError(f"{path}: expected {types}, got {value!r}")
    if "enum" in schema and value not in schema["enum"]:
        raise AssertionError(f"{path}: unexpected value {value!r}")
    if type(value) is int and "minimum" in schema and value < schema["minimum"]:
        raise AssertionError(f"{path}: below minimum")
    if isinstance(value, dict):
        if missing := set(schema.get("required", [])) - value.keys():
            raise AssertionError(f"{path}: missing {missing}")
        properties = schema.get("properties", {})
        for key, item in value.items():
            if key in properties:
                validate(item, properties[key], f"{path}.{key}")
            elif schema.get("additionalProperties") is False:
                raise AssertionError(f"{path}: unexpected key {key}")
    if isinstance(value, list):
        for index, item in enumerate(value):
            validate(item, schema["items"], f"{path}[{index}]")


class SchemaTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=".")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / ".git").mkdir()

    def invoke(self, *args, data=""):
        proc = subprocess.run([sys.executable, CHECK, *args], cwd=self.root, input=data, check=True,
                              capture_output=True, encoding="utf-8", env={**os.environ, "SASAKE_TELEMETRY": "0"})
        return json.loads(proc.stdout)

    def test_clean_and_marked_files(self):
        self.assertEqual(SCHEMA["$schema"], "https://json-schema.org/draft/2020-12/schema")
        for text in ("Open the map.", "Just click—here.", "Read this. " * 6):
            (self.root / "file.md").write_text(text, encoding="utf-8")
            output = self.invoke("--scan", "file.md", "--format", "json", "--lang", "en")
            self.assertEqual(bool(output["findings"]), text != "Open the map.")
            validate(output, SCHEMA)

    def test_mcp_scan_text(self):
        data = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                "params": {"name": "scan_text", "arguments": {"lang": "tr", "text": "Biliyorumki"}}}
        response = self.invoke("--mcp", data=json.dumps(data) + "\n")
        output = json.loads(response["result"]["content"][0]["text"])
        self.assertEqual(output["findings"][0]["path"], "<text>")
        validate(output, SCHEMA)
        item = output["findings"][0]
        for change in ({"severity": "error"}, {"line": False}, {"line": 0}, {"extra": "unexpected"}):
            with self.assertRaises(AssertionError):
                validate({**output, "findings": [{**item, **change}]}, SCHEMA)
        del item["text"]
        with self.assertRaises(AssertionError):
            validate(output, SCHEMA)
