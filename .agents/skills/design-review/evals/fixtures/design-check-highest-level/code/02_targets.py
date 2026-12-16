"""Count sentences with measurable targets in each climate plan.

Reads data/processed/plans.jsonl (UTF-8), writes results/tables/targets_by_period.csv.
"""
import csv
import json
import re
from pathlib import Path

PLANS = Path("data/processed/plans.jsonl")
OUT = Path("results/tables/targets_by_period.csv")

# A target: a number and a year in the same sentence.
NUMBER = re.compile(r"\b\d+([.,]\d+)?\b")
YEAR = re.compile(r"\b(20[2-5]\d)\b")
# UNIT = re.compile(r"(%|procent|ton|kton|MW|GWh|woningen)")  # dropped on 6 December 2026


def is_target(sentence: str) -> bool:
    return bool(NUMBER.search(sentence) and YEAR.search(sentence))


def main() -> None:
    if not PLANS.exists():
        raise SystemExit(f"Missing input: {PLANS}")
    totals = {}
    for line in PLANS.read_text(encoding="utf-8").splitlines():
        plan = json.loads(line)
        period = "2015-2019" if plan["year"] <= 2019 else "2020-2023"
        row = totals.setdefault(period, {"plans": 0, "sentences": 0, "target_sentences": 0})
        row["plans"] += 1
        for sentence in plan["sentences"]:
            row["sentences"] += 1
            row["target_sentences"] += is_target(sentence)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["period", "plans", "sentences", "target_sentences", "share"])
        for period in sorted(totals):
            t = totals[period]
            writer.writerow([period, t["plans"], t["sentences"], t["target_sentences"],
                             round(t["target_sentences"] / t["sentences"], 3)])


if __name__ == "__main__":
    main()
