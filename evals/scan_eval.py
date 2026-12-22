"""Measure scan recall and precision by language and split, and false alarms on clean text.

Exit 1 if the share of all adversarial cases with any mark exceeds the file's limit.
"""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "skills" / "sasake" / "scripts"))
import check  # noqa: E402


def load(path):
    data = check.read_json(path)
    if not isinstance(data, dict) or data.get("version") != 1 or not isinstance(data.get("cases"), list):
        raise ValueError(f"{path}: expected version 1 and a list of cases")
    ids, splits = set(), {}
    for case in data["cases"]:
        if not isinstance(case, dict) or not isinstance(case.get("id"), str) or not case["id"].strip():
            raise ValueError(f"{path}: every case needs an id")
        if case["id"] in ids:
            raise ValueError(f"{path}: duplicate id {case['id']}")
        ids.add(case["id"])
        if "limit" not in data:
            if case.get("split") not in ("test", "tune") or not isinstance(case.get("input"), str):
                raise ValueError(f"{path}: invalid split or input in {case['id']}")
            key = case["lang"], " ".join(case["input"].split())
            if splits.setdefault(key, case["split"]) != case["split"]:
                raise ValueError(f"{path}: test input also appears in tune ({case['id']})")
            for field in ("expected", "keep"):
                if not isinstance(case.get(field), list) or not all(isinstance(x, str) and x.strip() for x in case[field]):
                    raise ValueError(f"{path}: expected a {field} list in {case['id']}")
        if case["lang"] not in ("en", "tr") or case["kind"] not in check.KIND_PROFILES:
            raise ValueError(f"{path}: invalid language or kind in {case['id']}")
    return data


def labels(case, text):
    """Use the scan threshold before collapsing duplicate labels and stock phrases."""
    groups = check.scan_groups(check._paragraphs(text), case["lang"], case["kind"], check.SHAPES)
    return {label for _, marks in groups for label in marks}


def scores(cases):
    """Count each (case, label) once, even across several paragraphs."""
    counts = defaultdict(Counter)
    for case in cases:
        if case["split"] not in ("tune", "test"):
            raise ValueError(f"invalid split in {case['id']}")
        expected = set(case["expected"])
        found = labels(case, case["input"])
        found = {"stock phrase" if label.startswith("stock phrase:") and label not in expected else label
                 for label in found}
        counts[case["lang"], case["split"]].update(
            cases=1, expected=len(expected), found=len(found), matched=len(expected & found))
    rows = []
    for (lang, split), count in sorted(counts.items()):
        rows.append({
            "lang": lang, "split": split, **count,
            "recall": count["matched"] / count["expected"] if count["expected"] else None,
            "precision": count["matched"] / count["found"] if count["found"] else None,
        })
    return rows


def adversarial_metrics(data):
    cases, limit = data["cases"], data["limit"]
    if not cases or not 0 <= limit <= 1:
        raise ValueError("adversarial.json needs cases and a limit between 0 and 1")
    totals = Counter()
    alarms = defaultdict(list)
    for case in cases:
        lang = case["lang"]
        totals[lang] += 1
        if labels(case, case["text"]):
            alarms[lang].append(case["id"])
    by_lang = {
        lang: {"cases": n, "false_alarms": len(alarms[lang]), "ids": alarms[lang],
               "false_alarm_rate": len(alarms[lang]) / n}
        for lang, n in sorted(totals.items())
    }
    flagged = sum(len(ids) for ids in alarms.values())
    return {"limit": limit, "cases": len(cases), "false_alarms": flagged,
            "false_alarm_rate": flagged / len(cases), "by_lang": by_lang}


def percent(value):
    return "n/a" if value is None else f"{value:.2%}"


def print_report(report):
    for row in report["scores"]:
        print(f"{row['lang']} {row['split']} ({row['cases']} cases)  "
              f"recall {percent(row['recall'])} ({row['matched']}/{row['expected']})  "
              f"precision {percent(row['precision'])} ({row['matched']}/{row['found']})")
    adv = report["adversarial"]
    for lang, row in adv["by_lang"].items():
        print(f"{lang} adversarial  false-alarm rate {percent(row['false_alarm_rate'])} "
              f"({row['false_alarms']}/{row['cases']})", *row["ids"])
    print(f"all adversarial  false-alarm rate {percent(adv['false_alarm_rate'])} "
          f"({adv['false_alarms']}/{adv['cases']})  limit {percent(adv['limit'])}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evals", type=Path, default=HERE / "evals.json", help="labeled cases (default: evals.json)")
    parser.add_argument("--adversarial", type=Path, default=HERE / "adversarial.json",
                        help="clean cases and false-alarm limit (default: adversarial.json)")
    parser.add_argument("--json", action="store_true", help="print the report as JSON")
    args = parser.parse_args()
    try:
        rows = scores(load(args.evals)["cases"])
        adv = adversarial_metrics(load(args.adversarial))
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))
    report = {"version": 1, "scores": rows, "adversarial": adv}
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print_report(report)
    return 1 if adv["false_alarm_rate"] > adv["limit"] else 0


if __name__ == "__main__":
    sys.exit(main())
