"""Share of disruption notices with an apology, before and after the passenger charter.

Reads data/raw/notices/notices.csv (UTF-8), writes results/tables/apologies_by_period.csv.
"""
import csv
import re
from pathlib import Path

SOURCE = Path("data/raw/notices/notices.csv")
OUT = Path("results/tables/apologies_by_period.csv")

# The rule under Indicators in AGENTS.md (C4.2 in notes/decisions.md): four words, as whole words.
APOLOGY = re.compile(r"\b(sorry|apologise|apology|apologies)\b", re.IGNORECASE)


def main() -> None:
    if not SOURCE.exists():
        raise SystemExit(f"Missing input: {SOURCE}")
    periods = {"2015-2016": [0, 0], "2017-2018": [0, 0]}
    with SOURCE.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            counts = periods["2015-2016" if row["date"] < "2017" else "2017-2018"]
            counts[0] += 1
            counts[1] += bool(APOLOGY.search(row["text"]))
    if not all(total for total, _ in periods.values()):
        raise SystemExit("A period has no notices")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    # -> Table 1
    with OUT.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["period", "notices", "with_apology", "share"])
        for period, (total, hits) in periods.items():
            writer.writerow([period, total, hits, round(hits / total, 3)])
    print(f"{OUT}: {sum(total for total, _ in periods.values())} notices")


if __name__ == "__main__":
    main()
