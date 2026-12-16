"""Agreement between annotators, people or models, and samples for blind adjudication.

All labels are kept in one format, "long" JSONL: one line per item and annotator,
    {"id": "17", "annotator": "anna", "label": "HATE"}
with an optional "note". A model run counts as annotators "<name>#1", "<name>#2", ... and
"<name>" for the majority over its runs. One label per item per annotator; for several
labels per item, make one binary file per label.

Usage, from the project root:

    python code/tools/agreement.py sheet ITEMS.jsonl --out pilot_anna.csv
        a spreadsheet for annotating by hand: id, text, label, note (and options, for the
        blind file of 'sample', so that a person can judge it)
    python code/tools/agreement.py collect data/raw/annotations/pilot_anna.csv --annotator anna \
        --out data/processed/annotations/pilot_anna.jsonl
        the filled-in spreadsheet (kept unchanged in data/raw/annotations/) as long JSONL
    python code/tools/agreement.py from-run results/runs/RUN/ --name olmo \
        --out data/processed/annotations/olmo.jsonl
        the responses of code/tools/llm_call.py as long JSONL, with the majority over runs
        and how often the runs agree
    python code/tools/agreement.py counts FILE [FILE ...]
        labels per annotator; labels used fewer than 5 times
    python code/tools/agreement.py agree FILE [FILE ...] [--annotators a,b,c] [--out table.csv]
        per pair: items in common, percent agreement, Cohen's kappa; for all annotators
        chosen: Krippendorff's alpha (nominal), which allows missing labels
    python code/tools/agreement.py sample FILE [FILE ...] --a anna --b olmo --items ITEMS.jsonl
        --out blind.jsonl --key key.jsonl [--disagreements 150] [--random 50] [--seed 0]
        items for a judge: disagreements between a and b, spread evenly over the pairs of
        labels (the smallest groups first), each shown with the two labels in random order and
        without their source; plus a random sample shown without labels, to estimate accuracy.
        The key says which label came from whom.

Only the Python standard library is used. The method of the sample follows the evaluation
script of the ellf templates (github.com/explosion/ellf-templates, MIT), written anew; the
blind judge follows Ocampo, Caselli and Ceolin (2026).
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path


def stop(message: str) -> None:
    print(f"STOP: {message}")
    sys.exit(1)


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        stop(f"{path} does not exist.")
    rows = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as error:
                stop(f"{path}, line {n}: not valid JSON ({error.msg}).")
    return rows


def write_jsonl(path: Path, rows: list[dict]) -> None:
    if path.exists():
        stop(f"{path} exists already; choose another name.")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as out:
        for row in rows:
            out.write(json.dumps(row, ensure_ascii=False) + "\n")


def item_id(record: dict) -> str | None:
    value = record.get("id", (record.get("meta") or {}).get("id"))
    return None if value is None else str(value)


def load_labels(paths: list[Path]) -> tuple[dict, int, int]:
    """{annotator: {id: label}}, the number of empty labels, and of repeated (id, annotator)."""
    table: dict = defaultdict(dict)
    empty = repeated = 0
    for path in paths:
        for n, row in enumerate(read_jsonl(path), 1):
            if "id" not in row or "annotator" not in row:
                stop(f"{path}, line {n}: each line needs 'id', 'annotator' and 'label'.")
            label = row.get("label")
            if label is None or str(label).strip() == "":
                empty += 1
                continue
            key = str(row["id"])
            if key in table[row["annotator"]]:
                repeated += 1
            table[row["annotator"]][key] = str(label)
    return dict(table), empty, repeated


def cohen_kappa(a: dict, b: dict) -> tuple[int, float | None, float | None]:
    """Items in common, percent agreement and Cohen's kappa for two annotators."""
    shared = sorted(set(a) & set(b))
    n = len(shared)
    if n == 0:
        return 0, None, None
    observed = sum(a[i] == b[i] for i in shared) / n
    count_a = Counter(a[i] for i in shared)
    count_b = Counter(b[i] for i in shared)
    expected = sum(count_a[k] * count_b[k] for k in count_a) / (n * n)
    if expected == 1:
        return n, observed, None
    return n, observed, (observed - expected) / (1 - expected)


def krippendorff_alpha(table: dict, annotators: list[str]) -> tuple[int, float | None]:
    """Krippendorff's alpha for nominal labels; items with fewer than two labels are left out.
    Returns the number of items used and alpha (None if only one label value occurs)."""
    units = defaultdict(list)
    for annotator in annotators:
        for key, label in table.get(annotator, {}).items():
            units[key].append(label)
    coincidence: Counter = Counter()
    used = 0
    for values in units.values():
        m = len(values)
        if m < 2:
            continue
        used += 1
        for i, c in enumerate(values):
            for j, k in enumerate(values):
                if i != j:
                    coincidence[(c, k)] += 1 / (m - 1)
    totals: Counter = Counter()
    for (c, _), weight in coincidence.items():
        totals[c] += weight
    n = sum(totals.values())
    if n <= 1 or len(totals) < 2:
        return used, None
    disagree_observed = sum(w for (c, k), w in coincidence.items() if c != k)
    disagree_expected = sum(totals[c] * totals[k] for c in totals for k in totals if c != k)
    return used, 1 - (n - 1) * disagree_observed / disagree_expected


def fmt(value: float | None, digits: int = 3) -> str:
    return "undefined" if value is None else f"{value:.{digits}f}"


def cmd_sheet(args) -> None:
    items = read_jsonl(args.items)
    if args.out.exists():
        stop(f"{args.out} exists already; choose another name.")
    rows = []
    for record in items:
        key = item_id(record)
        if key is None or "text" not in record:
            stop(f"{args.items}: every item needs 'text' and an id ('id' or meta.id).")
        rows.append((key, record["text"], " | ".join(record.get("options") or [])))
    if args.shuffle:
        random.Random(args.seed).shuffle(rows)
    with_options = any(options for _, _, options in rows)
    with args.out.open("w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(["id", "text"] + (["options"] if with_options else []) + ["label", "note"])
        for key, text, options in rows:
            writer.writerow([key, text] + ([options] if with_options else []) + ["", ""])
    print(f"{len(rows)} items written to {args.out}. Fill in 'label' (and 'note' if needed).")


def cmd_collect(args) -> None:
    if not args.sheet.exists():
        stop(f"{args.sheet} does not exist.")
    with args.sheet.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if not reader.fieldnames or "id" not in reader.fieldnames or "label" not in reader.fieldnames:
            stop(f"{args.sheet} needs the columns 'id' and 'label'.")
        rows, blank = [], 0
        for row in reader:
            label = (row.get("label") or "").strip()
            blank += label == ""
            record = {"id": row["id"], "annotator": args.annotator, "label": label or None}
            if (row.get("note") or "").strip():
                record["note"] = row["note"].strip()
            rows.append(record)
    write_jsonl(args.out, rows)
    print(f"{len(rows)} rows from {args.sheet}, {blank} without a label, written to {args.out}")


def cmd_from_run(args) -> None:
    responses = read_jsonl(args.run / "responses.jsonl")
    by_item = defaultdict(dict)
    for record in responses:
        by_item[str(record["id"])][int(record["run"])] = record.get("label")
    runs = max((max(r) for r in by_item.values()), default=0)
    rows, pattern = [], Counter()
    for key in sorted(by_item, key=str):
        labels = by_item[key]
        for run in sorted(labels):
            rows.append({"id": key, "annotator": f"{args.name}#{run}", "label": labels[run]})
        found = [label for label in labels.values() if label is not None]
        counts = Counter(found)
        top = counts.most_common(1)
        majority = top[0][0] if top and top[0][1] > runs / 2 else None
        rows.append({"id": key, "annotator": args.name, "label": majority})
        if runs > 1:
            if len(found) < runs:
                pattern["a run gave no label"] += 1
            elif len(counts) == 1:
                pattern["all runs equal"] += 1
            elif top[0][1] > runs / 2:
                pattern["majority, not all equal"] += 1
            else:
                pattern["no majority"] += 1
    write_jsonl(args.out, rows)
    print(f"{len(by_item)} items, {runs} run(s), written to {args.out}")
    for name, count in pattern.most_common():
        print(f"  {name}: {count} ({100 * count / len(by_item):.1f}%)")


def cmd_counts(args) -> None:
    table, empty, repeated = load_labels(args.files)
    overall = Counter()
    for annotator in sorted(table):
        counts = Counter(table[annotator].values())
        overall.update(counts)
        shown = ", ".join(f"{label} {n}" for label, n in sorted(counts.items()))
        print(f"{annotator}: {len(table[annotator])} items; {shown}")
    print(f"All: {sum(overall.values())} labels; empty labels skipped: {empty}; "
          f"repeated (id, annotator), last kept: {repeated}")
    rare = [label for label, n in overall.items() if n < 5]
    if rare:
        print(f"NOTE  used fewer than 5 times: {', '.join(sorted(rare))}. Agreement and metrics "
              "for these labels rest on very few cases.")


def cmd_agree(args) -> None:
    table, empty, repeated = load_labels(args.files)
    annotators = args.annotators.split(",") if args.annotators else sorted(table)
    missing = [a for a in annotators if a not in table]
    if missing:
        stop(f"no labels for: {', '.join(missing)}. Known: {', '.join(sorted(table))}")
    if len(annotators) < 2:
        stop("agreement needs at least two annotators.")
    lines = [("annotator_a", "annotator_b", "items", "percent_agreement", "cohen_kappa")]
    for a, b in combinations(annotators, 2):
        n, observed, kappa = cohen_kappa(table[a], table[b])
        lines.append((a, b, str(n), fmt(None if observed is None else 100 * observed, 1), fmt(kappa)))
    used, alpha = krippendorff_alpha(table, annotators)
    for line in lines:
        print("  ".join(f"{cell:<18}" for cell in line))
    print(f"Krippendorff's alpha (nominal), {len(annotators)} annotators, {used} items with "
          f"two or more labels: {fmt(alpha)}")
    print(f"Empty labels skipped: {empty}; repeated (id, annotator), last kept: {repeated}")
    if args.out:
        if args.out.exists():
            stop(f"{args.out} exists already; choose another name.")
        with args.out.open("w", encoding="utf-8", newline="") as out:
            writer = csv.writer(out)
            writer.writerows(lines)
            writer.writerow(("all", "", str(used), "", f"krippendorff_alpha={fmt(alpha)}"))
        print(f"Saved to {args.out}")


def cmd_sample(args) -> None:
    table, _, _ = load_labels(args.files)
    for name in (args.a, args.b):
        if name not in table:
            stop(f"no labels for {name}. Known: {', '.join(sorted(table))}")
    texts = {item_id(r): r.get("text") for r in read_jsonl(args.items)}
    a, b = table[args.a], table[args.b]
    shared = sorted(set(a) & set(b), key=str)
    no_text = [key for key in shared if texts.get(key) is None]
    if no_text:
        stop(f"{len(no_text)} items have labels but no text in {args.items}, e.g. {no_text[0]}.")
    rng = random.Random(args.seed)
    groups = defaultdict(list)
    for key in shared:
        if a[key] != b[key]:
            groups[(a[key], b[key])].append(key)
    for keys in groups.values():
        rng.shuffle(keys)
    order = sorted(groups, key=lambda pair: (len(groups[pair]), pair))
    chosen, budget = [], args.disagreements
    while budget > 0 and any(groups[pair] for pair in order):
        for pair in order:
            if budget > 0 and groups[pair]:
                chosen.append(groups[pair].pop())
                budget -= 1
    rest = [key for key in shared if key not in set(chosen)]
    random_keys = rng.sample(rest, min(args.random, len(rest)))
    blind, key_rows = [], []
    for key in chosen:
        options = [a[key], b[key]]
        rng.shuffle(options)
        blind.append({"id": key, "text": texts[key], "options": options})
        key_rows.append({"id": key, "random": False, "shown": options,
                         "sources": {args.a: a[key], args.b: b[key]}})
    for key in random_keys:
        blind.append({"id": key, "text": texts[key], "options": []})
        key_rows.append({"id": key, "random": True, "shown": [],
                         "sources": {args.a: a[key], args.b: b[key]}})
    order_out = list(range(len(blind)))
    rng.shuffle(order_out)
    if str(args.out.resolve()).casefold() == str(args.key.resolve()).casefold():  # macOS, Windows
        stop("--out and --key must be different files: the key must stay away from the judge.")
    for path in (args.out, args.key):
        if path.exists():
            stop(f"{path} exists already; choose a new name.")
    write_jsonl(args.out, [blind[i] for i in order_out])
    write_jsonl(args.key, [key_rows[i] for i in order_out])
    total = sum(1 for key in shared if a[key] != b[key])
    print(f"{len(shared)} items labelled by both; {total} disagreements in {len(groups)} pairs "
          f"of labels; {len(chosen)} disagreements and {len(random_keys)} random items sampled.")
    print(f"For the judge: {args.out} (no sources). Keep {args.key} away from the judge.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Agreement and adjudication samples.")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("sheet")
    p.add_argument("items", type=Path)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--shuffle", action="store_true")
    p.add_argument("--seed", type=int, default=0)
    p.set_defaults(func=cmd_sheet)

    p = sub.add_parser("collect")
    p.add_argument("sheet", type=Path)
    p.add_argument("--annotator", required=True)
    p.add_argument("--out", type=Path, required=True)
    p.set_defaults(func=cmd_collect)

    p = sub.add_parser("from-run")
    p.add_argument("run", type=Path)
    p.add_argument("--name", required=True)
    p.add_argument("--out", type=Path, required=True)
    p.set_defaults(func=cmd_from_run)

    p = sub.add_parser("counts")
    p.add_argument("files", type=Path, nargs="+")
    p.set_defaults(func=cmd_counts)

    p = sub.add_parser("agree")
    p.add_argument("files", type=Path, nargs="+")
    p.add_argument("--annotators")
    p.add_argument("--out", type=Path)
    p.set_defaults(func=cmd_agree)

    p = sub.add_parser("sample")
    p.add_argument("files", type=Path, nargs="+")
    p.add_argument("--a", required=True)
    p.add_argument("--b", required=True)
    p.add_argument("--items", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--key", type=Path, required=True)
    p.add_argument("--disagreements", type=int, default=150)
    p.add_argument("--random", type=int, default=0)
    p.add_argument("--seed", type=int, default=0)
    p.set_defaults(func=cmd_sample)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
