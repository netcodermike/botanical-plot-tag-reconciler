"""Audit two plot inventories by plant tag."""
import argparse
from collections import defaultdict
import json
from pathlib import Path


def text_field(record, field, label):
    value = record.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} needs a nonblank {field}")
    value = value.strip()
    if any(not char.isprintable() for char in value):
        raise ValueError(f"{label} contains a nonprinting character in {field}")
    return value


def index_snapshot(rows, name):
    if not isinstance(rows, list):
        raise ValueError(f"{name} must be a list of plants")
    index = defaultdict(list)
    for line, record in enumerate(rows, 1):
        label = f"{name} row {line}"
        if not isinstance(record, dict):
            raise ValueError(f"{label} must be an object")
        tag = text_field(record, "tag", label).upper()
        fields = {key: text_field(record, key, label) for key in ("plot", "plant", "status")}
        index[tag].append({"row": line, **fields})
    return index


def reconcile(payload):
    if not isinstance(payload, dict):
        raise ValueError("Expected an object containing previous and current snapshots")
    previous = index_snapshot(payload.get("previous"), "previous")
    current = index_snapshot(payload.get("current"), "current")
    report = {"duplicates": [], "moves": [], "record_changes": [], "added": [], "missing": [], "unchanged": 0}
    for tag in sorted(previous.keys() | current.keys()):
        before = previous.get(tag, [])
        after = current.get(tag, [])
        if len(before) > 1 or len(after) > 1:
            report["duplicates"].append({"tag": tag, "previous_rows": before, "current_rows": after})
            continue
        if not before:
            report["added"].append({"tag": tag, "plot": after[0]["plot"]})
            continue
        if not after:
            report["missing"].append({"tag": tag, "plot": before[0]["plot"]})
            continue
        prior, latest = before[0], after[0]
        moved = prior["plot"] != latest["plot"]
        if moved:
            report["moves"].append({"tag": tag, "from": prior["plot"], "to": latest["plot"]})
        changes = {key: [prior[key], latest[key]] for key in ("plant", "status") if prior[key] != latest[key]}
        if changes:
            report["record_changes"].append({"tag": tag, "fields": changes})
        report["unchanged"] += not moved and not changes
    return report


def render(report):
    lines = [f"{report['unchanged']} unchanged | {len(report['added'])} added | {len(report['missing'])} missing"]
    for entry in report["duplicates"]:
        old, new = len(entry["previous_rows"]), len(entry["current_rows"])
        lines.append(f"DUPLICATE  {entry['tag']} | {old} previous / {new} current rows")
    for entry in report["moves"]:
        lines.append(f"MOVED      {entry['tag']} | {entry['from']} -> {entry['to']}")
    for entry in report["record_changes"]:
        for name, (old, new) in entry["fields"].items():
            lines.append(f"CHANGED    {entry['tag']} | {name} {old} -> {new}")
    for key, label in (("added", "ADDED"), ("missing", "MISSING")):
        for entry in report[key]:
            lines.append(f"{label:10} {entry['tag']} | {entry['plot']}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--json", action="store_true", help="write the full report as JSON")
    args = parser.parse_args()
    try:
        report = reconcile(json.loads(args.file.read_text(encoding="utf-8")))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2, ensure_ascii=False) if args.json else render(report))


if __name__ == "__main__":
    main()
