#!/usr/bin/env python3
"""Ask two model families to rewrite the test cases, with and without the sasake skill.

    python3 evals/run_models.py --dry-run --limit 2
    python3 evals/run_models.py --models claude:sonnet,codex:gpt-6.2-sol

For every `test` case in evals/evals.json and every model, it asks for one rewrite with
skills/sasake/SKILL.md and references/sentences.md in the prompt and one without. Each
output is scanned (marks left), compared with the input (facts added or lost, using the
case's `keep` list) and scored for readability. Raw outputs go to evals/out/<date>/.

Each run costs model calls. Run it by hand, never in CI. Standard library only.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SKILL_DIR = ROOT / "skills" / "sasake"
DEFAULT_MODELS = "claude:sonnet,codex:gpt-6.2-sol"
FAMILIES = ("claude", "codex")
CONDITIONS = ("with", "without")
LANG_NAMES = {"en": "English", "tr": "Turkish"}
KIND_NAMES = {"readme": "README", "changelog": "changelog", "store": "app store listing",
              "ui": "app interface", "docs": "documentation"}


def load_cases(path: Path, limit: int | None) -> list[dict]:
    import scan_eval
    data = scan_eval.load(path)
    cases = [case for case in data["cases"] if case.get("split") == "test"]
    return cases[:limit] if limit else cases


def parse_models(spec: str) -> list[tuple[str, str]]:
    models = []
    for item in filter(None, (part.strip() for part in spec.split(","))):
        family, sep, model = item.partition(":")
        if not sep or family not in FAMILIES or not model:
            raise SystemExit(f"run_models.py: bad model '{item}', use family:model with family in {', '.join(FAMILIES)}")
        models.append((family, model))
    if not models:
        raise SystemExit("run_models.py: --models is empty")
    return models


def skill_text() -> str:
    skill = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    sentences = (SKILL_DIR / "references" / "sentences.md").read_text(encoding="utf-8")
    return ("Follow these writing instructions. You cannot run commands or tools here, so skip the steps "
            "that run scripts, ask another reader or write a commit, and apply the writing rules yourself.\n\n"
            f"<skill name=\"sasake\">\n{skill.strip()}\n</skill>\n\n"
            f"<reference name=\"references/sentences.md\">\n{sentences.strip()}\n</reference>\n\n")


def build_prompt(case: dict, with_skill: bool, skill: str) -> str:
    """The task text is the same in both conditions; only the skill block differs."""
    lang = LANG_NAMES.get(case["lang"], case["lang"])
    kind = KIND_NAMES.get(case["kind"], case["kind"])
    task = (f"Rewrite the {lang} {kind} text below as plain user-facing text in {lang}. "
            "Keep every fact: numbers, names, links, conditions and limits. Do not add facts. "
            "Return only the rewritten text, with no preface, notes, quotes or code fences.")
    if case["lang"] == "tr":
        task += " Address the reader with 'siz' or write without a person; never use 'sen'."
    return (skill if with_skill else "") + task + f"\n\n<text>\n{case['input']}\n</text>\n"


def command(family: str, model: str) -> list[str]:
    if family == "claude":
        # --safe-mode keeps installed plugins (sasake among them), hooks and CLAUDE.md out of
        # both conditions; --tools "" leaves the model nothing to run.
        return ["claude", "-p", "--output-format", "json", "--model", model, "--tools", "",
                "--no-session-persistence", "--safe-mode"]
    return ["codex", "exec", "--json", "--skip-git-repo-check", "--sandbox", "read-only", "-m", model, "-"]


def environment(family: str, args) -> dict:
    env = dict(os.environ)
    if family == "claude" and args.claude_config_dir:
        env["CLAUDE_CONFIG_DIR"] = str(Path(args.claude_config_dir).expanduser())
    if family == "codex" and args.codex_home:
        env["CODEX_HOME"] = str(Path(args.codex_home).expanduser())
    return env


def parse_claude(stdout: str) -> str:
    data = json.loads(stdout)
    if data.get("is_error") or data.get("subtype", "success") != "success":
        raise RuntimeError(str(data.get("result") or data.get("subtype") or "claude returned an error"))
    return str(data.get("result", ""))


def parse_codex(stdout: str) -> str:
    """Take the last agent message from `codex exec --json` events (old and new event shapes)."""
    text, error = None, None
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        item = event.get("item") or {}
        msg = event.get("msg") or {}
        if event.get("type") == "item.completed" and item.get("type") in ("agent_message", "assistant_message"):
            text = item.get("text", text)
        elif msg.get("type") == "agent_message":
            text = msg.get("message", text)
        elif event.get("type") in ("error", "turn.failed") or msg.get("type") == "error":
            error = event.get("message") or msg.get("message") or (event.get("error") or {}).get("message") or line
    if text is None:
        raise RuntimeError(str(error or "codex returned no agent message"))
    return text


def clean(text: str) -> str:
    """Drop a code fence or <text> wrapper that a model may add around its answer."""
    text = text.strip()
    if m := re.fullmatch(r"```[\w-]*\n(.*?)\n```", text, re.S):
        text = m.group(1).strip()
    if m := re.fullmatch(r"<text>\s*(.*?)\s*</text>", text, re.S):
        text = m.group(1).strip()
    return text


def call(family: str, model: str, prompt: str, args) -> tuple[str, str]:
    """Return (raw stdout, cleaned answer). Runs in an empty folder so the repository is not in reach."""
    with tempfile.TemporaryDirectory(prefix="sasake-eval-") as cwd:
        proc = subprocess.run(command(family, model), input=prompt, capture_output=True, text=True,
                              cwd=cwd, env=environment(family, args), timeout=args.timeout)
    if proc.returncode != 0:
        raise RuntimeError(f"exit {proc.returncode}: {(proc.stderr or proc.stdout).strip()[-500:]}")
    answer = parse_claude(proc.stdout) if family == "claude" else parse_codex(proc.stdout)
    output = clean(answer)
    if not output:
        raise RuntimeError("empty rewrite")
    return proc.stdout, output


# ---- scoring ----

def load_check():
    os.environ.setdefault("SASAKE_TELEMETRY", "0")
    sys.path.insert(0, str(SKILL_DIR / "scripts"))
    import check  # noqa: E402
    return check


def scan_labels(check, text: str, lang: str, kind: str) -> list[str]:
    """The labels --scan reports for this kind: paragraph rule (one ban or two marks) plus file-wide signs."""
    labels = []
    for _, group in check.scan_groups(check._paragraphs(text), lang, kind, check.SHAPES):
        labels.extend("stock phrase" if label.startswith("stock phrase") else label for label in group)
    return labels


def readability(check, text: str, lang: str) -> float | None:
    """Use exactly the same prose boundaries and syllable counts as the CLI."""
    try:
        return check.readability(check._paragraphs(text), lang)
    except ValueError:
        return None


def keep_lost(keep: list[str], output: str) -> list[str]:
    """Facts from `keep` that the output no longer contains. Suffixes may follow (iCloud'a, 30 günde)."""
    lost = []
    for fact in keep:
        pattern = r"(?<!\w)" + re.escape(fact) + (r"(?!\d)" if fact[-1:].isdigit() else "")
        if not re.search(pattern, output, re.I):
            lost.append(fact)
    return lost


def score(check, case: dict, output: str) -> dict:
    findings = check.compare(case["input"], output, case["lang"])
    lost = keep_lost(case.get("keep", []), output)
    before = readability(check, case["input"], case["lang"])
    after = readability(check, output, case["lang"])
    return {
        "marks": scan_labels(check, output, case["lang"], case["kind"]),
        "input_marks": scan_labels(check, case["input"], case["lang"], case["kind"]),
        "compare": findings,
        "keep_lost": lost,
        "errors": sum(f["severity"] == "error" for f in findings) + len(lost),
        "warnings": sum(f["severity"] == "warning" for f in findings),
        "readability_before": before,
        "readability_after": after,
        "readability_change": None if before is None or after is None else after - before,
    }


# ---- report ----

def _mean(values: list[float]) -> float | None:
    return sum(values) / len(values) if values else None


def paired_metrics(results: list[dict], cases: list[dict]) -> list[str]:
    """Use only complete pairs. Scan coverage belongs to inputs, not rewrites."""
    rows = ["", "| Input language | Recall | Precision |",
            "|---|---:|---:|"]
    expected = {case["id"]: set(case["expected"]) for case in cases}
    inputs = {}
    pairs = {}
    for row in results:
        if not row["ok"]:
            continue
        key = row["model"], row["lang"], row["case"]
        pair = pairs.setdefault(key, {})
        if row["condition"] in pair:
            raise ValueError(f"duplicate result for {key} in {row['condition']}")
        pair[row["condition"]] = row
        inputs.setdefault(row["case"], set(row["input_marks"]))

    def rate(count, total):
        return f"{count / total:.1%}" if total else "n/a"

    for lang in sorted({case["lang"] for case in cases}):
        ids = [case["id"] for case in cases if case["lang"] == lang and case["id"] in inputs]
        hits = sum(len(expected[i] & inputs[i]) for i in ids)
        recall = rate(hits, sum(len(expected[i]) for i in ids))
        precision = rate(hits, sum(len(inputs[i]) for i in ids))
        rows.append(f"| {lang} | {recall} | {precision} |")

    rows.extend(["", "| Model | Skill | Lang | Pairs | Texts with meaning errors | Damage |",
                 "|---|---|---|---:|---:|---:|"])
    groups = {}
    for (model, lang, _), pair in pairs.items():
        if all(condition in pair for condition in CONDITIONS):
            groups.setdefault((model, lang), []).append(pair)
    for (model, lang), complete in sorted(groups.items()):
        for condition in CONDITIONS:
            group = [pair[condition] for pair in complete]
            errors = sum(bool(r["errors"]) for r in group)
            damage = sum(bool(r["errors"] or set(r["marks"]) - set(r["input_marks"])) for r in group)
            rows.append(f"| {model} | {condition} | {lang} | {len(group)} | {rate(errors, len(group))} "
                        f"| {rate(damage, len(group))} |")
    if not groups:
        rows.append("")
        rows.append("No model returned both rewrites for any case.")
    return rows


def table(results: list[dict], models: list[tuple[str, str]], cases: list[dict]) -> str:
    rows = ["| Model | Skill | Lang | Texts | Failed | Marks per text | Meaning errors | Meaning warnings | Readability change |",
            "|---|---|---|---:|---:|---:|---:|---:|---:|"]
    langs = sorted({case["lang"] for case in cases})
    for lang in langs:
        inputs = [r for r in results if r["lang"] == lang and r["ok"]]
        seen, marks = set(), []
        for r in inputs:
            if r["case"] not in seen:
                seen.add(r["case"])
                marks.append(len(r["input_marks"]))
        if marks:
            rows.append(f"| input | n/a | {lang} | {len(marks)} | 0 | {_mean(marks):.2f} | 0 | 0 | 0.0 |")
    for family, model in models:
        for condition in CONDITIONS:
            for lang in langs:
                group = [r for r in results if r["model"] == f"{family}:{model}"
                         and r["condition"] == condition and r["lang"] == lang]
                if not group:
                    continue
                ok = [r for r in group if r["ok"]]
                failed = len(group) - len(ok)
                if not ok:
                    rows.append(f"| {family}:{model} | {condition} | {lang} | 0 | {failed} | n/a | n/a | n/a | n/a |")
                    continue
                changes = [r["readability_change"] for r in ok if r["readability_change"] is not None]
                change = _mean(changes)
                rows.append(f"| {family}:{model} | {condition} | {lang} | {len(ok)} | {failed} "
                            f"| {_mean([len(r['marks']) for r in ok]):.2f} "
                            f"| {sum(r['errors'] for r in ok)} | {sum(r['warnings'] for r in ok)} "
                            f"| {'n/a' if change is None else f'{change:+.1f}'} |")
    rows.extend(paired_metrics(results, cases))
    return "\n".join(rows)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Rewrite the test cases with and without the sasake skill (costs model calls).")
    p.add_argument("--models", default=DEFAULT_MODELS, help=f"family:model list (default {DEFAULT_MODELS})")
    p.add_argument("--limit", type=int, help="only the first N test cases")
    p.add_argument("--claude-config-dir", default=os.environ.get("CLAUDE_CONFIG_DIR"),
                   help="CLAUDE_CONFIG_DIR for the claude CLI (default: the current one)")
    p.add_argument("--codex-home", default=os.environ.get("CODEX_HOME"),
                   help="CODEX_HOME for the codex CLI (default: the current one)")
    p.add_argument("--cases", type=Path, default=HERE / "evals.json", help="eval cases (default evals/evals.json)")
    p.add_argument("--out", type=Path, help="output folder (default evals/out/<date>)")
    p.add_argument("--timeout", type=int, default=300, help="seconds per call (default 300)")
    p.add_argument("--dry-run", action="store_true", help="print the planned calls and make none")
    p.add_argument("--rescore", type=Path, metavar="DIR",
                   help="score the outputs saved in DIR/results.json again, with no model calls")
    args = p.parse_args(argv)

    if args.rescore:
        meta = json.loads((args.rescore / "results.json").read_text(encoding="utf-8"))
        check = load_check()
        by_id = {case["id"]: case for case in load_cases(args.cases, None)}
        for row in meta["results"]:
            if row.get("ok"):
                row.update(score(check, by_id[row["case"]], row["output"]))
        models = parse_models(",".join(meta["models"]))
        report = table(meta["results"], models, [by_id[i] for i in meta["cases"]])
        (args.rescore / "results.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (args.rescore / "table.md").write_text(report + "\n", encoding="utf-8")
        print(report)
        return 0

    models = parse_models(args.models)
    cases = load_cases(args.cases, args.limit)
    skill = skill_text()
    plan = [(family, model, case, condition) for family, model in models for case in cases for condition in CONDITIONS]

    if args.dry_run:
        for family, model, case, condition in plan:
            env = ""
            if family == "claude" and args.claude_config_dir:
                env = f"CLAUDE_CONFIG_DIR={shlex.quote(str(args.claude_config_dir))} "
            elif family == "codex" and args.codex_home:
                env = f"CODEX_HOME={shlex.quote(str(args.codex_home))} "
            prompt = build_prompt(case, condition == "with", skill)
            print(f"{case['id']} {family}:{model} {condition} skill: {env}{shlex.join(command(family, model))}"
                  f" < prompt ({len(prompt)} chars)")
        print(f"{len(plan)} calls planned for {len(cases)} test cases and {len(models)} models. Dry run: no calls made.")
        return 0

    if os.environ.get("CI"):
        print("run_models.py: refusing to run in CI; it costs model calls. Run it by hand.", file=sys.stderr)
        return 2

    check = load_check()
    out = args.out or HERE / "out" / datetime.date.today().isoformat()
    out.mkdir(parents=True, exist_ok=True)
    results = []
    for n, (family, model, case, condition) in enumerate(plan, 1):
        label = f"{family}:{model}"
        folder = out / re.sub(r"[^\w.-]+", "_", label) / condition
        folder.mkdir(parents=True, exist_ok=True)
        print(f"[{n}/{len(plan)}] {case['id']} {label} {condition} skill", file=sys.stderr)
        row = {"case": case["id"], "lang": case["lang"], "kind": case["kind"], "model": label,
               "condition": condition, "ok": False}
        try:
            raw, answer = call(family, model, build_prompt(case, condition == "with", skill), args)
        except (RuntimeError, ValueError, OSError, subprocess.TimeoutExpired) as exc:
            row["error"] = str(exc)
            print(f"  failed: {exc}", file=sys.stderr)
            (folder / f"{case['id']}.error.txt").write_text(str(exc) + "\n", encoding="utf-8")
        else:
            (folder / f"{case['id']}.raw").write_text(raw, encoding="utf-8")
            (folder / f"{case['id']}.txt").write_text(answer + "\n", encoding="utf-8")
            row.update(ok=True, output=answer, **score(check, case, answer))
        results.append(row)

    report = table(results, models, cases)
    meta = {"date": datetime.date.today().isoformat(), "models": [f"{f}:{m}" for f, m in models],
            "cases": [case["id"] for case in cases], "results": results}
    (out / "results.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "table.md").write_text(report + "\n", encoding="utf-8")
    print(report)
    print(f"\nRaw outputs and results.json: {out}")
    return 1 if any(not r["ok"] for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
