"""Check CSV tables against the conventions in .agents/skills/data-management/tables.md.

Usage, from the project root:

    python code/tools/table_check.py data/processed/books.csv [more files ...]
        [--id COLUMN] [--delimiter ";"] [--show-values]

It reads each file and changes nothing. Findings come in three kinds:

    PROBLEM  the table cannot be read or linked reliably: not UTF-8, no header on line 1, rows with the wrong
             number of fields, empty or repeated column names, repeated or empty row IDs
    CHECK    departs from the conventions: column names, no ID column, several ways of
             writing a gap in one column, dates not in ISO 8601, language codes not of three
             letters, ";" and "|" both used as separators, spaces at the start or end of
             values, values that differ only in case, spacing, punctuation, accents or word
             order, rows repeated in full
    NOTE     worth knowing: a byte-order mark, values with leading zeros (read the column as
             text), columns with no values, markers that pandas reads as missing

The exit code is 1 if a file has a PROBLEM, otherwise 0.

By default the output shows line numbers and the names of columns that follow the naming
convention, numbers the other columns ("column 3"), and never shows a value from the rows
below line 1, so that running it does not put the data into an agent's context. It takes line
1 to be the header. In a file without a header row, line 1 holds data, and a value there
written like a column name (lower case, words joined by "_") would be shown as one. If line 1
contains a number or a date, the file is taken to lack a header and every column is numbered;
other header-less files cannot be recognised, so run it on tables whose header you know. --show-values adds up to
three examples per finding: use it yourself, or only where data/README.md allows the agent's
service to see the data.

A comma inside a cell cannot be told apart from a comma in a name such as "Du Bois, W.E.B.",
so separators made of commas are not checked: see tables.md.

Only the Python standard library is used. Line numbers count the header as line 1; a quoted
value that runs over several lines is reported at its last line.
"""

from __future__ import annotations

import argparse
import csv
import io
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

# Read as missing by pandas.read_csv by default.
PANDAS_NA = {"", "#N/A", "#N/A N/A", "#NA", "-1.#IND", "-1.#QNAN", "-NaN", "-nan", "1.#IND",
             "1.#QNAN", "<NA>", "N/A", "NA", "NULL", "NaN", "None", "n/a", "nan", "null"}
# Markers in plain words, as tables.md suggests.
WORD_MARKERS = {"unknown", "not applicable", "missing"}
NAME = re.compile(r"^[a-z][a-z0-9]*(_[a-z0-9]+)*$")
ISO_PART = re.compile(r"^(\d{4})(?:-(\d{2})(?:-(\d{2}))?)?[?~]?$")
APPROX_YEAR = re.compile(r"^(\d{3}[xX]|\d{2}[xX]{2})[?~]?$")
LANGUAGE_CODE = re.compile(r"^[a-z]{3}$")
NUMBER = re.compile(r"^[-+]?\d[\d.,]*$")
MAX_LINES = 5


def marker(value: str) -> str | None:
    """The missing-value marker a cell holds, or None if it holds a value."""
    if value in PANDAS_NA:
        return value
    if value.strip().lower() in WORD_MARKERS:
        return value.strip().lower()
    return None


def is_iso_date(value: str) -> bool:
    for part in value.split("/") if value.count("/") == 1 else [value]:
        if APPROX_YEAR.match(part):
            continue
        match = ISO_PART.match(part)
        if not match:
            return False
        year, month, day = match.groups()
        try:
            date(int(year), int(month or 1), int(day or 1))
        except ValueError:
            return False
    return True


def fingerprint(value: str) -> str:
    """OpenRefine's fingerprint key: case, accents, punctuation, spacing and word order removed."""
    text = unicodedata.normalize("NFKD", value.strip().lower())
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = re.sub(r"[^\w\s]", " ", text)
    return " ".join(sorted(set(text.split())))


def date_column(name: str) -> bool:
    """A column held to ISO 8601: its name has the part "date" or "year", and not "text" or
    "printed", which mark the date as printed on the item (date_on_text)."""
    parts = name.lower().split("_")
    return ("date" in parts or "year" in parts) and not {"text", "printed"} & set(parts)


class Report:
    def __init__(self, show: bool):
        self.show = show
        self.lines: list[tuple[str, str]] = []
        self.rows: int | None = None
        self.columns: int | None = None
        self.numbered = False  # line 1 may hold data: show every column by its number

    def add(self, level: str, text: str, where: list[int] | None = None,
            values: list[str] | None = None) -> None:
        if where:
            shown = ", ".join(map(str, where[:MAX_LINES])) + (" ..." if len(where) > MAX_LINES else "")
            text += f" (line{'s' if len(where) > 1 else ''} {shown})"
        if self.show and values:
            text += ": " + "; ".join(repr(v[:60] + ("..." if len(v) > 60 else "")) for v in values[:3])
        self.lines.append((level, text))

    def count(self, level: str) -> int:
        return sum(1 for kind, _ in self.lines if kind == level)

    def label(self, index: int, name: str) -> str:
        """A column's name if it follows the convention (or values may be shown), else its number:
        in a file without a header row, the 'names' are data."""
        if name.strip() and (self.show or (NAME.match(name) and not self.numbered)):
            return name
        return f"column {index + 1}"


def read_text(path: Path, report: Report) -> str | None:
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        report.add("NOTE", "starts with a byte-order mark (UTF-8 with BOM, as Excel writes it); "
                           "read it with encoding='utf-8-sig'")
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError as error:
        report.add("PROBLEM", f"not UTF-8: the first byte that is not valid UTF-8 is at offset "
                              f"{error.start}. Convert the file once, by a script, and record its "
                              "original encoding in data/README.md")
        return None


def check_file(path: Path, args: argparse.Namespace) -> Report:
    report = Report(args.show_values)
    text = read_text(path, report)
    if text is None:
        return report
    delimiter = args.delimiter or ("\t" if path.suffix.lower() in (".tsv", ".tab") else ",")
    reader = csv.reader(io.StringIO(text, newline=""), delimiter=delimiter)
    try:
        header = next(reader)
    except StopIteration:
        report.add("PROBLEM", "the file is empty")
        return report
    if not any(name.strip() for name in header):
        more = any(any(cell.strip() for cell in row) for row in reader)
        report.add("PROBLEM", "line 1 is empty: the header row with the column names must be on "
                              "line 1" if more else "the file is empty")
        return report
    width = len(header)
    looks_like_data = [i + 1 for i, name in enumerate(header)
                       if name.strip() and (NUMBER.match(name.strip()) or is_iso_date(name.strip()))]
    if looks_like_data:
        report.numbered = True
        report.add("CHECK", f"line 1 may hold data rather than column names: column(s) "
                            f"{', '.join(map(str, looks_like_data))} hold a number or a date. Add a "
                            "header row" + ("" if report.show else "; until then every column is "
                                            "shown by its number"))

    blank = [i + 1 for i, name in enumerate(header) if not name.strip()]
    if blank:
        report.add("PROBLEM", f"column(s) {', '.join(map(str, blank))} have no name")
    counts = Counter(header)
    repeated = list(dict.fromkeys(report.label(i, name) if NAME.match(name) or report.show
                                  else f"columns {', '.join(str(j + 1) for j, other in enumerate(header) if other == name)}"
                                  for i, name in enumerate(header) if counts[name] > 1 and name.strip()))
    if repeated:
        report.add("PROBLEM", f"column names used more than once: {', '.join(repeated)}")
    badly_named = [report.label(i, name) for i, name in enumerate(header)
                   if name.strip() and not NAME.match(name)]
    if badly_named:
        report.add("CHECK", "column names not in lower case with words joined by '_': "
                            + ", ".join(repr(n) if not n.startswith("column ") else n
                                        for n in badly_named[:10])
                            + (" ..." if len(badly_named) > 10 else "")
                            + ("" if report.show else
                               ". If line 1 holds data rather than names, add a header row"))
    if "id" in header:
        report.add("CHECK", "a column is named 'id': name what it identifies, e.g. author_id")

    if args.id:
        if args.id not in header:
            report.add("PROBLEM", f"no column named '{args.id}' (given with --id)")
            id_index = None
        else:
            id_index = header.index(args.id)
    else:
        candidates = [i for i, name in enumerate(header) if name == "id" or name.endswith("_id")]
        id_index = candidates[0] if candidates else None
        if id_index is None:
            report.add("CHECK", "no ID column (a column whose name ends in _id); every row needs "
                                "a unique ID. Name the column with --id if it has another name")

    ragged: list[int] = []
    rows: list[tuple[int, list[str]]] = []
    for row in reader:
        if not row or (len(row) == 1 and not row[0].strip()):
            continue
        if len(row) != width:
            ragged.append(reader.line_num)
            continue
        rows.append((reader.line_num, row))
    if ragged:
        report.add("PROBLEM", f"{len(ragged)} row(s) have a different number of fields from the "
                              f"header ({width}); a separator or a quote is probably missing", ragged)
    report.rows = len(rows) + len(ragged)
    report.columns = width

    if id_index is not None:
        name = report.label(id_index, header[id_index])
        seen: dict[str, int] = {}
        empty, duplicates, values = [], [], []
        for line, row in rows:
            value = row[id_index].strip()
            if not value or marker(row[id_index]) is not None:
                empty.append(line)
            elif value in seen:
                duplicates.append(line)
                values.append(value)
            else:
                seen[value] = line
        if empty:
            report.add("PROBLEM", f"{name}: {len(empty)} row(s) without an ID", empty)
        if duplicates:
            report.add("PROBLEM", f"{name}: {len(duplicates)} row(s) repeat an ID used above",
                       duplicates, values)

    full = Counter(tuple(row) for _, row in rows)
    repeats = [line for line, row in rows if full[tuple(row)] > 1]
    if repeats:
        report.add("CHECK", f"{len(repeats)} rows are identical to another row", repeats)

    for index, name in enumerate(header):
        cells = [(line, row[index]) for line, row in rows]
        check_column(report.label(index, name), name, cells, report)
    return report


def check_column(name: str, header_name: str, cells: list[tuple[int, str]], report: Report) -> None:
    """name: how the column is shown in the report; header_name: its name in the file."""
    markers = Counter(m for _, value in cells if (m := marker(value)) is not None)
    values = [(line, value) for line, value in cells if marker(value) is None]
    if len(markers) > 1:
        shown = ", ".join(f"{'(empty)' if m == '' else repr(m)} {n}" for m, n in markers.most_common())
        report.add("CHECK", f"{name}: gaps written in {len(markers)} ways ({shown}); use one marker "
                            "for each kind of gap and define it in data/codebook.md")
    pandas_read = sorted(m for m in markers if m in PANDAS_NA and m != "")
    if pandas_read:
        report.add("NOTE", f"{name}: pandas reads {', '.join(repr(m) for m in pandas_read)} as "
                           "missing unless keep_default_na=False")
    if cells and not values:
        report.add("NOTE", f"{name}: no values, only gaps")
        return

    spaced = [(line, v) for line, v in values if v != v.strip()]
    if spaced:
        report.add("CHECK", f"{name}: {len(spaced)} value(s) with spaces at the start or end",
                   [line for line, _ in spaced], [v for _, v in spaced])

    if any(";" in v for _, v in values) and any("|" in v for _, v in values):
        both = [(line, v) for line, v in values if ";" in v or "|" in v]
        report.add("CHECK", f"{name}: both ';' and '|' appear as separators; use one",
                   [line for line, _ in both], [v for _, v in both])

    if date_column(header_name):
        wrong = [(line, v) for line, v in values if not is_iso_date(v.strip())]
        if wrong:
            report.add("CHECK", f"{name}: {len(wrong)} value(s) not in ISO 8601 (yyyy, yyyy-mm or "
                                "yyyy-mm-dd, with 201x, 18xx, a final ? or ~ for approximations)",
                       [line for line, _ in wrong], [v for _, v in wrong])

    if "language_code" in header_name.lower() or "lang_code" in header_name.lower():
        wrong = [(line, v) for line, v in values if not LANGUAGE_CODE.match(v.strip())]
        if wrong:
            report.add("CHECK", f"{name}: {len(wrong)} value(s) not a three-letter ISO 639-2 code "
                                "in lower case", [line for line, _ in wrong], [v for _, v in wrong])

    stripped = [v.strip() for _, v in values]
    if all(v.isdigit() for v in stripped):
        zeros = [(line, v) for line, v in values if len(v.strip()) > 1 and v.strip().startswith("0")]
        if zeros:
            report.add("NOTE", f"{name}: {len(zeros)} value(s) begin with 0; read this column as "
                               "text (dtype=str in pandas, col_types in readr), or the zeros are lost",
                       [line for line, _ in zeros], [v for _, v in zeros])
    if date_column(header_name) or all(NUMBER.match(v) for v in stripped):
        return  # numbers and dates: reordering their parts would make false variants

    groups: dict[str, set[str]] = defaultdict(set)
    first_line: dict[str, int] = {}
    for line, value in values:
        key = fingerprint(value)
        if key:
            groups[key].add(value)
            first_line.setdefault(value, line)
    variants = [sorted(group) for group in groups.values() if len(group) > 1]
    if variants:
        lines = sorted(first_line[v] for group in variants for v in group)
        report.add("CHECK", f"{name}: {len(variants)} group(s) of values that differ only in case, "
                            "spacing, punctuation, accents or word order; standardise them or keep "
                            "them on purpose (design-review D13)",
                   lines, [" = ".join(group) for group in variants])


def main() -> None:
    parser = argparse.ArgumentParser(description="Check CSV tables against tables.md.")
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--id", help="the column with the unique row ID, if it does not end in _id")
    parser.add_argument("--delimiter", help="the field separator (default: ',', or a tab for .tsv)")
    parser.add_argument("--show-values", action="store_true",
                        help="show up to three values per finding (puts data into the output)")
    args = parser.parse_args()
    if args.delimiter is not None and len(args.delimiter) != 1:
        print("STOP: --delimiter must be one character.")
        sys.exit(1)
    csv.field_size_limit(min(sys.maxsize, 2**31 - 1))

    problems = 0
    for path in args.files:
        if not path.is_file():
            print(f"{path}: not found")
            problems += 1
            continue
        report = check_file(path, args)
        size = (f"{report.rows:,} rows, {report.columns} columns"
                if report.rows is not None else "not read")
        print(f"{path}: {size}")
        for level in ("PROBLEM", "CHECK", "NOTE"):
            for kind, text in report.lines:
                if kind == level:
                    print(f"  {level:<8} {text}")
        counts = [report.count(level) for level in ("PROBLEM", "CHECK", "NOTE")]
        print(f"  {counts[0]} problem(s), {counts[1]} check(s), {counts[2]} note(s)")
        problems += counts[0]
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
