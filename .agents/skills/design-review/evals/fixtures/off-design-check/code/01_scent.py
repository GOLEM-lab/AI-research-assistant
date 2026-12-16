"""Share of rose descriptions with a scent word, per decade.

Reads data/raw/catalogues/descriptions.csv (UTF-8), writes results/tables/scent_by_decade.csv.
"""
import csv
import re
from pathlib import Path

SOURCE = Path("data/raw/catalogues/descriptions.csv")
OUT = Path("results/tables/scent_by_decade.csv")

# The five scent words of 26 November 2026 (notes/decisions.md), as whole words.
SCENT = re.compile(r"\b(scent|scented|fragrant|fragrance|perfume)\b", re.IGNORECASE)


def main() -> None:
    if not SOURCE.exists():
        raise SystemExit(f"Missing input: {SOURCE}")
    with SOURCE.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    decades = {}
    for row in rows:
        if not row["catalogue_year"].isdigit():
            continue
        decade = int(row["catalogue_year"]) // 10 * 10
        counts = decades.setdefault(decade, [0, 0])
        counts[0] += 1
        counts[1] += bool(SCENT.search(row["description"]))
    if not decades:
        raise SystemExit("No descriptions counted")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["decade", "descriptions", "with_scent_word", "share"])
        for decade in sorted(decades):
            total, hits = decades[decade]
            writer.writerow([f"{decade}-{decade + 9}", total, hits, round(hits / total, 3)])
    print(f"{OUT}: {len(decades)} decades")


if __name__ == "__main__":
    main()
