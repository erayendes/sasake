"""Load Python packs from the installed skill and data-only rules from a project."""

import json
import re
from dataclasses import dataclass, field
from importlib import import_module
from pathlib import Path


# Only import modules shipped inside this package. Project files are always JSON.
BUILTINS = {
    path.stem: import_module(f".{path.stem}", __name__)
    for path in sorted(Path(__file__).parent.glob("*.py"))
    if not path.stem.startswith("_")
}


# Soft limits in words of prose. references/structure.md explains each one; 0 turns a check off.
LIMITS = {
    "readme": {"words": 900, "section": 300},
    "docs": {"words": 0, "section": 300},
    "changelog": {"entry": 40},
}


def text_limits(source, data):
    if not isinstance(data, dict):
        raise ValueError(f"{source}: limits must be an object")
    limits = {kind: dict(values) for kind, values in LIMITS.items()}
    for kind, values in data.items():
        if kind not in LIMITS or not isinstance(values, dict):
            raise ValueError(f"{source}: limits takes an object for each of {', '.join(LIMITS)}")
        for name, value in values.items():
            if name not in LIMITS[kind] or type(value) is not int or value < 0:
                raise ValueError(f"{source}: limits.{kind} takes whole numbers for {', '.join(LIMITS[kind])}")
            limits[kind][name] = value
    return limits


@dataclass
class Rules:
    # Group unrestricted shapes by language to preserve the order of 0.x findings.
    shapes: dict = field(default_factory=lambda: {"any": []})
    phrases: dict = field(default_factory=dict)
    scoped: dict = field(default_factory=dict)
    hints: dict = field(default_factory=dict)
    limits: dict = field(default_factory=lambda: LIMITS)

    def add(self, name, pack):
        if pack.KINDS is None:
            self.shapes.setdefault(pack.LANG, []).extend(pack.SHAPES)
            self.phrases.setdefault(pack.LANG, []).extend(pack.PHRASES)
        else:
            self.scoped[name] = pack

    def for_text(self, lang, kind, field_name=None):
        languages = ("any", lang) if lang != "any" else ("any",)
        shapes = [rule for language in languages for rule in self.shapes.get(language, ())]
        phrases = [rule for language in languages for rule in self.phrases.get(language, ())]
        for name, pack in self.scoped.items():
            if pack.LANG in languages and kind in pack.KINDS:
                scoped = pack.SHAPES
                if name == "store":
                    scoped = [rule for rule in scoped if field_name in pack.FIELDS.get(rule[1], (field_name,))]
                shapes.extend(scoped)
                phrases.extend(pack.PHRASES)
        return shapes, phrases


def project_pack(source, data):
    examples = {}
    if isinstance(data, dict):
        examples = data.get("examples", {})
        data = data.get("rules")
    if not isinstance(data, list):
        raise ValueError(f"{source}: expected a JSON list of rules")
    rules = Rules()
    for i, rule in enumerate(data, 1):
        where = f"{source}: rule {i}"
        if not isinstance(rule, dict):
            raise ValueError(f"{where} must be an object")
        for key in ("name", "regex", "lang", "kind"):
            if not isinstance(rule.get(key), str) or not rule[key].strip():
                raise ValueError(f"{where}: {key} must be a nonempty string")
        if rule["kind"] not in ("ban", "cap"):
            raise ValueError(f"{where}: kind must be ban or cap")
        if not isinstance(rule.get("fix", ""), str):
            raise ValueError(f"{where}: fix must be a string")
        try:
            re.compile(rule["regex"], re.I)
        except (re.error, OverflowError, RecursionError) as error:
            raise ValueError(f"{where}: invalid regex: {error}") from error
        rules.shapes.setdefault(rule["lang"], []).append((rule["regex"], rule["name"], rule["kind"]))
        if rule.get("fix"):
            rules.hints[rule["lang"], rule["name"]] = rule["fix"]
    if not isinstance(examples, dict):
        raise ValueError(f"{source}: examples must be an object")
    for label, cases in examples.items():
        if not isinstance(cases, dict) or not all(
            isinstance(cases.get(key), list) and all(isinstance(s, str) for s in cases[key])
            for key in ("hit", "miss")
        ):
            raise ValueError(f"{source}: expected hit and miss sentence lists for {label}")
    return rules, examples


def load(root, config, rules_file=None):
    entries = config.get("packs", [])
    if not isinstance(entries, list) or not all(isinstance(item, str) for item in entries):
        raise ValueError(f"{root / '.sasake.json'}: packs must be a list of names or JSON paths")
    enabled = {name for name, pack in BUILTINS.items() if pack.DEFAULT}
    files = {}
    for entry in entries:
        name = entry[1:] if entry.startswith(("+", "-")) else entry
        if name.endswith(".json"):
            if entry.startswith("-"):
                files.pop(name, None)
            else:
                files[name] = root / name
        elif name not in BUILTINS:
            raise ValueError(f"{root / '.sasake.json'}: unknown pack {name!r}")
        elif entry.startswith("-"):
            enabled.discard(name)
        else:
            enabled.add(name)

    selected = Rules(limits=text_limits(root / ".sasake.json", config.get("limits", {})))
    for name, pack in BUILTINS.items():
        if name in enabled:
            selected.add(name, pack)

    projects = {}
    if "rules" in config:
        data = config["rules"]
        if isinstance(data, str):
            files[data] = root / data
        else:
            projects["rules"] = project_pack(root / ".sasake.json", data)
    if rules_file is not None:
        # --rules is relative to the invocation, even when the project has a
        # different file of the same name next to .sasake.json.
        path = Path(rules_file).resolve()
        name = str(path) if rules_file in files and files[rules_file].resolve() != path else rules_file
        files[name] = path
    for name, path in files.items():
        try:
            data = json.loads(path.read_text(encoding="utf-8-sig"))
        except (ValueError, RecursionError) as error:
            raise ValueError(f"{path}: {error}") from error
        projects[name] = project_pack(path, data)
    for rules, _ in projects.values():
        for lang, entries in rules.shapes.items():
            selected.shapes.setdefault(lang, []).extend(entries)
        selected.hints.update(rules.hints)
    return selected, projects
