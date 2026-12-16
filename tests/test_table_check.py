"""Tests for code/tools/table_check.py, which checks CSV tables against the conventions in
.agents/skills/data-management/tables.md. Every table is written to a temporary folder under
/tmp; the values in them are invented."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import helpers

TABLE_CHECK = helpers.ROOT / "code" / "tools" / "table_check.py"
LEVELS = ("PROBLEM", "CHECK", "NOTE")


def parse(output: str) -> dict:
    """{file name: {"size": text, "PROBLEM": [...], "CHECK": [...], "NOTE": [...]}}.

    The tool prints "<path>: <size>", then "  <LEVEL, padded to 8> <text>" for each finding."""
    files: dict = {}
    current = None
    for line in output.splitlines():
        if line and not line.startswith(" "):
            name, _, size = line.partition(": ")
            current = files.setdefault(Path(name).name, {"size": size, **{level: [] for level in LEVELS}})
        elif current is not None and line[2:10].strip() in LEVELS:
            current[line[2:10].strip()].append(line[11:])
    return files


class TableCheckCase(unittest.TestCase):

    def setUp(self):
        self.dir = helpers.make_tmpdir("table-check-")

    def write(self, name: str, text: str | None = None, raw: bytes | None = None) -> str:
        path = self.dir / name
        if raw is not None:
            path.write_bytes(raw)
        else:
            path.write_text(text, encoding="utf-8", newline="")
        return name

    def run_check(self, *args):
        return helpers.run([sys.executable, TABLE_CHECK, *args], cwd=self.dir)

    def check(self, text: str, *args, name: str = "table.csv", exit_code: int | None = None) -> dict:
        """Write one table, check it and return its findings."""
        self.write(name, text)
        result = self.run_check(name, *args)
        self.assertEqual(result.stderr, "")
        if exit_code is not None:
            self.assertEqual(result.returncode, exit_code, result.stdout)
        report = parse(result.stdout)
        self.assertIn(name, report, result.stdout)
        self.result = result
        return report[name]

    def assertFinding(self, findings: list, start: str):
        self.assertTrue(any(f.startswith(start) for f in findings), f"no finding starting {start!r} in {findings}")

    def assertNoFinding(self, findings: list, part: str):
        self.assertFalse(any(part in f for f in findings), f"unexpected finding with {part!r}: {findings}")


class EncodingTest(TableCheckCase):

    def test_not_utf8_is_a_problem_and_not_read_further(self):
        raw = "work_id,title\nw1,Café one\nw1,Café one\n".encode("latin-1")
        offset = raw.index(b"\xe9")
        self.write("latin.csv", raw=raw)
        result = self.run_check("latin.csv")
        self.assertEqual(result.returncode, 1)
        report = parse(result.stdout)["latin.csv"]
        self.assertEqual(report["size"], "not read")
        self.assertEqual(len(report["PROBLEM"]), 1)
        self.assertTrue(report["PROBLEM"][0].startswith(
            f"not UTF-8: the first byte that is not valid UTF-8 is at offset {offset}."), report)
        # Not read further: the repeated ID and the repeated row are not reported.
        self.assertEqual(report["CHECK"] + report["NOTE"], [])

    def test_bom_gives_a_note_and_the_file_is_read(self):
        report = self.check("﻿work_id,title\nw1,One\nw1,Two\n", exit_code=1)
        self.assertFinding(report["NOTE"], "starts with a byte-order mark")
        self.assertEqual(report["size"], "2 rows, 2 columns")
        # The header is read without the mark: work_id is a valid name and the ID column.
        self.assertNoFinding(report["CHECK"], "column names")
        self.assertNoFinding(report["CHECK"], "no ID column")
        self.assertEqual(report["PROBLEM"], ["work_id: 1 row(s) repeat an ID used above (line 3)"])

    def test_missing_file_is_reported_with_exit_1(self):
        self.write("good.csv", "work_id,title\nw1,One\n")
        result = self.run_check("nowhere.csv", "good.csv")
        self.assertEqual(result.returncode, 1)
        self.assertIn("nowhere.csv: not found", result.stdout)
        self.assertEqual(parse(result.stdout)["good.csv"]["size"], "1 rows, 2 columns")


class StructureTest(TableCheckCase):

    def test_empty_file(self):
        report = self.check("", exit_code=1)
        self.assertEqual(report["PROBLEM"], ["the file is empty"])

    def test_file_with_only_a_line_break_is_empty(self):
        for text in ("\n", "\r\n", " , \n"):
            report = self.check(text, exit_code=1)
            self.assertEqual(report["PROBLEM"], ["the file is empty"], repr(text))
            self.assertEqual(report["size"], "not read")
            self.assertEqual(report["CHECK"] + report["NOTE"], [])

    def test_file_of_blank_lines_only_is_empty(self):
        report = self.check("\n\n\n", exit_code=1)
        self.assertEqual(report["PROBLEM"], ["the file is empty"])
        self.assertEqual(report["size"], "not read")

    def test_blank_lines_before_the_header(self):
        report = self.check("\n\nauthor_id\n", exit_code=1)
        self.assertEqual(report["PROBLEM"], [
            "line 1 is empty: the header row with the column names must be on line 1"])

    def test_line_1_empty_with_data_below(self):
        for first in ("\n", ",,\n", "  \n"):
            report = self.check(first + "work_id,title\nw1,One\nw1,One\n", exit_code=1)
            self.assertEqual(report["PROBLEM"], [
                "line 1 is empty: the header row with the column names must be on line 1"], repr(first))
            self.assertEqual(report["size"], "not read")
            self.assertEqual(report["CHECK"] + report["NOTE"], [])

    def test_header_with_a_blank_name(self):
        report = self.check("work_id,,title\nw1,x,One\nw2,y,Two\n", exit_code=1)
        self.assertEqual(report["PROBLEM"], ["column(s) 2 have no name"])

    def test_repeated_column_names(self):
        report = self.check("work_id,title,title\nw1,One,Two\n", exit_code=1)
        self.assertEqual(report["PROBLEM"], ["column names used more than once: title"])

    def test_rows_with_too_many_or_too_few_fields(self):
        report = self.check("work_id,title\nw1,One\nw2,Two,extra\nw3,Three\nw4\nw5,Five\n", exit_code=1)
        self.assertEqual(report["PROBLEM"], [
            "2 row(s) have a different number of fields from the header (2); a separator or a "
            "quote is probably missing (lines 3, 5)"])
        self.assertEqual(report["size"], "5 rows, 2 columns")

    def test_more_than_five_ragged_lines_are_cut_short(self):
        rows = "".join(f"w{n},x,y\n" for n in range(2, 9))
        report = self.check("work_id,title\n" + rows, exit_code=1)
        self.assertEqual(len(report["PROBLEM"]), 1)
        self.assertIn("7 row(s)", report["PROBLEM"][0])
        self.assertTrue(report["PROBLEM"][0].endswith("(lines 2, 3, 4, 5, 6 ...)"), report["PROBLEM"])

    def test_blank_lines_are_ignored_but_counted_in_line_numbers(self):
        report = self.check("work_id,title\n\nw1,One\n   \n\nw1,Two\n", exit_code=1)
        self.assertEqual(report["size"], "2 rows, 2 columns")
        self.assertEqual(report["PROBLEM"], ["work_id: 1 row(s) repeat an ID used above (line 6)"])

    def test_quoted_commas_and_line_breaks(self):
        text = ('work_id,title,description\n'
                'w1,"Smith, Jane","first line\nsecond line, with a comma\nthird line"\n'
                'w1,Two,x\n'
                'w3,Three,x,extra\n')
        report = self.check(text, exit_code=1)
        self.assertEqual(report["size"], "3 rows, 3 columns")
        self.assertIn("work_id: 1 row(s) repeat an ID used above (line 5)", report["PROBLEM"])
        self.assertIn("1 row(s) have a different number of fields from the header (3); a separator "
                      "or a quote is probably missing (line 6)", report["PROBLEM"])

    def test_line_number_of_a_value_over_several_lines_is_its_last_line(self):
        report = self.check('work_id,title\nw1,One\nw1,"one\ntwo\nthree"\n', exit_code=1)
        self.assertEqual(report["PROBLEM"], ["work_id: 1 row(s) repeat an ID used above (line 5)"])

    def test_unicode_line_separators_inside_a_cell_do_not_split_the_row(self):
        text = "work_id,title,place\nw1,One more,Here\u0085there\nw2,Two x,y\u000bz\n"
        report = self.check(text, exit_code=0)
        self.assertEqual(report["size"], "2 rows, 3 columns")
        self.assertEqual(report["PROBLEM"], [])

    def test_tsv_is_read_with_a_tab(self):
        report = self.check("work_id\ttitle\nw1\tSmith, Jane\nw2\tDoe, John\n", name="table.tsv", exit_code=0)
        self.assertEqual(report["size"], "2 rows, 2 columns")
        self.assertEqual(report["PROBLEM"], [])

    def test_delimiter_option(self):
        report = self.check("work_id;title\nw1;Smith, Jane\nw1;Doe, John\n", "--delimiter", ";", exit_code=1)
        self.assertEqual(report["size"], "2 rows, 2 columns")
        self.assertEqual(report["PROBLEM"], ["work_id: 1 row(s) repeat an ID used above (line 3)"])

    def test_delimiter_of_two_characters_is_refused(self):
        self.write("table.csv", "work_id;;title\nw1;;One\n")
        for delimiter in (";;", ""):
            result = self.run_check("table.csv", "--delimiter", delimiter)
            self.assertEqual(result.returncode, 1, delimiter)
            self.assertIn("STOP: --delimiter must be one character.", result.stdout)
            self.assertNotIn("table.csv:", result.stdout)


class IdTest(TableCheckCase):

    def test_first_column_ending_in_id_is_the_row_id(self):
        # author_id repeats, as a link to another table should; work_id is the row ID.
        report = self.check("title,work_id,author_id\nOne,w1,a1\nTwo,w2,a1\nThree,w3,a1\n", exit_code=0)
        self.assertEqual(report["PROBLEM"], [])
        self.assertNoFinding(report["CHECK"], "no ID column")
        report = self.check("title,work_id,author_id\nOne,w1,a1\nTwo,w1,a2\n", exit_code=1)
        self.assertEqual(report["PROBLEM"], ["work_id: 1 row(s) repeat an ID used above (line 3)"])

    def test_column_named_id(self):
        report = self.check("id,title\n1,One\n1,Two\n", exit_code=1)
        self.assertIn("a column is named 'id': name what it identifies, e.g. author_id", report["CHECK"])
        self.assertEqual(report["PROBLEM"], ["id: 1 row(s) repeat an ID used above (line 3)"])

    def test_id_option(self):
        report = self.check("record_key,title\nk1,One\nk1,Two\n", "--id", "record_key", exit_code=1)
        self.assertEqual(report["PROBLEM"], ["record_key: 1 row(s) repeat an ID used above (line 3)"])
        self.assertNoFinding(report["CHECK"], "no ID column")

    def test_id_option_with_a_missing_column(self):
        report = self.check("work_id,title\nw1,One\n", "--id", "record_key", exit_code=1)
        self.assertEqual(report["PROBLEM"], ["no column named 'record_key' (given with --id)"])

    def test_repeated_and_empty_ids(self):
        text = "work_id,title\nw1,One\n,Two\nw1,Three\nNA,Four\nw2,Five\n w2 ,Six\n"
        report = self.check(text, exit_code=1)
        self.assertEqual(report["PROBLEM"], [
            "work_id: 2 row(s) without an ID (lines 3, 5)",
            "work_id: 2 row(s) repeat an ID used above (lines 4, 7)",
        ])

    def test_id_of_spaces_only_is_an_empty_id(self):
        # A cell of spaces holds no ID, as an empty cell does.
        report = self.check("work_id,title\n  ,One\nw2,Two\n", exit_code=1)
        self.assertEqual(report["PROBLEM"], ["work_id: 1 row(s) without an ID (line 2)"])

    def test_no_id_column_is_a_check(self):
        report = self.check("title,year\nOne,1990\nTwo,1991\n", exit_code=0)
        self.assertFinding(report["CHECK"], "no ID column (a column whose name ends in _id)")

    def test_rows_identical_in_full(self):
        report = self.check("title,year\nOne,1990\nTwo,1991\nOne,1990\n", exit_code=0)
        self.assertIn("2 rows are identical to another row (lines 2, 4)", report["CHECK"])
        self.assertEqual(report["PROBLEM"], [])


class ColumnTest(TableCheckCase):

    def test_column_names_not_in_snake_case(self):
        text = "work_id,Title,pubDate,author name,author1,viaf\nw1,a,b,c,d,e\n"
        report = self.check(text)
        names = [f for f in report["CHECK"] if f.startswith("column names not in lower case")]
        self.assertEqual(names, ["column names not in lower case with words joined by '_': "
                                 "column 2, column 3, column 4. If line 1 holds data rather than "
                                 "names, add a header row"])
        report = self.check(text, "--show-values")
        names = [f for f in report["CHECK"] if f.startswith("column names not in lower case")]
        self.assertEqual(names, ["column names not in lower case with words joined by '_': "
                                 "'Title', 'pubDate', 'author name'"])

    def test_findings_name_a_badly_named_column_by_number_unless_values_are_shown(self):
        text = "Record Key,Publisher Name,pub_date\nk1, Press one,1990\nk1,Press two,July 1976\n"
        report = self.check(text, "--id", "Record Key", exit_code=1)
        self.assertEqual(report["PROBLEM"], ["column 1: 1 row(s) repeat an ID used above (line 3)"])
        self.assertIn("column 2: 1 value(s) with spaces at the start or end (line 2)", report["CHECK"])
        self.assertFinding(report["CHECK"], "pub_date: 1 value(s) not in ISO 8601")
        self.assertNoFinding(self.result.stdout.splitlines()[1:], "Record Key")
        self.assertNotIn("Publisher Name", self.result.stdout)
        report = self.check(text, "--id", "Record Key", "--show-values", exit_code=1)
        self.assertEqual(report["PROBLEM"], ["Record Key: 1 row(s) repeat an ID used above (line 3): 'k1'"])
        self.assertIn("Publisher Name: 1 value(s) with spaces at the start or end (line 2): ' Press one'",
                      report["CHECK"])
        self.assertNoFinding(report["CHECK"] + report["PROBLEM"], "column 1")
        self.assertNoFinding(report["CHECK"] + report["PROBLEM"], "column 2")

    def test_repeated_names_that_break_the_convention_are_shown_by_number(self):
        text = "work_id,Title,title,Title,title\nw1,a,b,c,d\n"
        report = self.check(text, exit_code=1)
        self.assertIn("column names used more than once: columns 2, 4, title", report["PROBLEM"])
        self.assertNotIn("Title", self.result.stdout)
        report = self.check(text, "--show-values", exit_code=1)
        self.assertIn("column names used more than once: Title, title", report["PROBLEM"])

    def test_gaps_written_in_several_ways(self):
        text = ("work_id,publisher\n"
                "w1,\nw2,NA\nw3,n/a\nw4,unknown\nw5,Unknown\nw6,Press one\nw7,Press two\n")
        report = self.check(text, exit_code=0)
        gaps = [f for f in report["CHECK"] if f.startswith("publisher: gaps written in")]
        self.assertEqual(len(gaps), 1, report["CHECK"])
        for part in ("gaps written in 4 ways", "(empty) 1", "'NA' 1", "'n/a' 1", "'unknown' 2"):
            self.assertIn(part, gaps[0])
        # Only the markers pandas reads as missing, and not the empty cell.
        self.assertIn("publisher: pandas reads 'NA', 'n/a' as missing unless keep_default_na=False",
                      report["NOTE"])
        self.assertNoFinding(report["NOTE"], "publisher: no values")

    def test_column_with_only_gaps(self):
        report = self.check("work_id,translator\nw1,\nw2,NA\nw3,missing\nw4,\n", exit_code=0)
        gaps = [f for f in report["CHECK"] if f.startswith("translator: gaps written in")]
        self.assertEqual(len(gaps), 1, report["CHECK"])
        self.assertIn("gaps written in 3 ways", gaps[0])
        self.assertIn("(empty) 2", gaps[0])
        self.assertIn("translator: no values, only gaps", report["NOTE"])
        self.assertIn("translator: pandas reads 'NA' as missing unless keep_default_na=False", report["NOTE"])

    def test_one_way_of_writing_gaps_is_not_reported(self):
        report = self.check("work_id,publisher\nw1,unknown\nw2,Press one\nw3,unknown\n", exit_code=0)
        self.assertNoFinding(report["CHECK"], "gaps written")
        self.assertEqual(report["NOTE"], [])

    def test_spaces_at_start_or_end(self):
        report = self.check('work_id,title\nw1, One\nw2,"Two "\nw3,Three\n', exit_code=0)
        self.assertIn("title: 2 value(s) with spaces at the start or end (lines 2, 3)", report["CHECK"])

    def test_both_separators_in_one_column(self):
        report = self.check("work_id,genre\nw1,poetry;drama\nw2,prose|essay\nw3,poetry\n", exit_code=0)
        self.assertIn("genre: both ';' and '|' appear as separators; use one (lines 2, 3)", report["CHECK"])
        report = self.check("work_id,genre\nw1,poetry;drama\nw2,prose;essay\n", exit_code=0)
        self.assertNoFinding(report["CHECK"], "separators")

    def test_dates_in_iso_8601_are_accepted(self):
        good = ["1794", "1794-07", "1794-07-27", "201x", "18xx", "1603-10-12?", "1794-07-27~", "1990/1995"]
        text = "work_id,pub_date\n" + "".join(f"w{n},{v}\n" for n, v in enumerate(good))
        report = self.check(text, exit_code=0)
        self.assertNoFinding(report["CHECK"], "ISO 8601")

    def test_dates_not_in_iso_8601_are_reported(self):
        bad = ["July 1976", "1987-13-01", "1999-02-30", "27/07/1794"]
        text = "work_id,pub_date\nw0,1794\n" + "".join(f"w{n},{v}\n" for n, v in enumerate(bad, 1))
        report = self.check(text, exit_code=0)
        wrong = [f for f in report["CHECK"] if "ISO 8601" in f]
        self.assertEqual(len(wrong), 1, report["CHECK"])
        self.assertTrue(wrong[0].startswith("pub_date: 4 value(s) not in ISO 8601"), wrong)
        self.assertTrue(wrong[0].endswith("(lines 3, 4, 5, 6)"), wrong)

    def test_which_columns_hold_dates(self):
        # Name parts "date" or "year" make a date column; words that contain them do not.
        for name, is_date in (("pub_date", True), ("year", True), ("birth_year", True),
                              ("candidate", False), ("update", False), ("yearbook", False),
                              ("date_on_text", False), ("printed_date", False), ("year_text", False)):
            report = self.check(f"work_id,{name}\nw1,July 1976\nw2,1976\n")
            found = any("ISO 8601" in f for f in report["CHECK"])
            self.assertEqual(found, is_date, name)

    def test_date_as_printed_is_not_a_date_column(self):
        # tables.md: the date as printed on the item may go in a column such as date_on_text.
        report = self.check("work_id,pub_date,date_on_text,printed_year\n"
                            "w1,1976-07,July 1976,MDCCCI\nw2,1801,3 May 1801,1801\n")
        self.assertNoFinding(report["CHECK"], "ISO 8601")

    def test_language_codes(self):
        report = self.check("work_id,language_code\nw1,eng\nw2,English\nw3,EN\nw4,ita\n", exit_code=0)
        self.assertIn("language_code: 2 value(s) not a three-letter ISO 639-2 code in lower case "
                      "(lines 3, 4)", report["CHECK"])

    def test_leading_zeros_only_in_columns_of_digits(self):
        report = self.check("work_id,oclc_number,shelf_mark,copies\n"
                            "w1,000609702,007a,0\nw2,12345,A12,3\nw3,0042,B7,10\n", exit_code=0)
        self.assertEqual([f for f in report["NOTE"] if "begin with 0" in f], [
            "oclc_number: 2 value(s) begin with 0; read this column as text (dtype=str in pandas, "
            "col_types in readr), or the zeros are lost (lines 2, 4)"])

    def test_leading_zeros_in_the_id_column(self):
        # The ID column gets every column check; IDs are the values most often joined on.
        report = self.check("record_id,title\n000609702,One\n000609703,Two\n", exit_code=0)
        self.assertFinding(report["NOTE"], "record_id: 2 value(s) begin with 0")

    def test_variant_forms_of_a_name(self):
        text = ("work_id,author\n"
                "w1,\"Le Guin, Ursula K.\"\n"
                "w2,Ursula K. Le Guin\n"
                "w3,le guin ursula k\n"
                "w4,Glück\n"
                "w5,Gluck\n"
                "w6,Someone Else\n"
                "w7,Le Guin\n")
        report = self.check(text, exit_code=0)
        self.assertIn("author: 2 group(s) of values that differ only in case, spacing, punctuation, "
                      "accents or word order; standardise them or keep them on purpose "
                      "(design-review D13) (lines 2, 3, 4, 5, 6)", report["CHECK"])

    def test_variant_ids(self):
        report = self.check("work_id,title\nB1,One\nb1,Two\nb2,Three\n", exit_code=0)
        self.assertEqual(report["PROBLEM"], [])  # not the same ID, but probably meant to be
        self.assertFinding(report["CHECK"], "work_id: 1 group(s) of values that differ only in case")
        self.assertTrue(any(f.endswith("(lines 2, 3)") for f in report["CHECK"] if f.startswith("work_id:")),
                        report["CHECK"])

    def test_no_variants_for_numbers_or_dates(self):
        report = self.check("work_id,score,pub_date\nw1,1.5,1990/1995\nw2,5.1,1995/1990\n", exit_code=0)
        self.assertNoFinding(report["CHECK"], "group(s) of values")


class PrivacyTest(TableCheckCase):
    """Without --show-values no value from the table reaches the output, whatever is found."""

    # Invented values, each found by at least one check, and unlikely to appear by chance.
    VALUES = {
        "duplicate_id": "zqx-1001", "title_space": " Vorlaine Quistrel", "both_separators_a": "Mirrowen;Tashfell",
        "both_separators_b": "Ulkebrand|Pemmowick", "bad_date": "Thermidor Quintidi", "bad_language": "Qwenthic",
        "zeros": "0071983355", "variant_a": "Brannick, Osgol", "variant_b": "Osgol Brannick",
        "ragged": "Trellisande Overmoor", "repeated_row": "Haskethorne Vale",
    }

    def table(self) -> str:
        v = self.VALUES
        return ("work_id,title,genre,pub_date,language_code,shelf_number,author,place\n"
                f"{v['duplicate_id']},\"{v['title_space']}\",\"{v['both_separators_a']}\",{v['bad_date']},"
                f"{v['bad_language']},{v['zeros']},\"{v['variant_a']}\",NA\n"
                f"{v['duplicate_id']},Two,\"{v['both_separators_b']}\",1990,eng,12345,{v['variant_b']},n/a\n"
                f",{v['repeated_row']},x,1991,eng,12346,Someone,unknown\n"
                f"w4,{v['ragged']},x\n"
                f"w5,{v['repeated_row']},x,1991,eng,12346,Someone,\n"
                f"w5,{v['repeated_row']},x,1991,eng,12346,Someone,\n")

    def test_no_values_without_show_values(self):
        self.write("table.csv", self.table())
        self.write("bom.csv", "﻿work_id,title\nw1,Ossenvale Drumm\n")
        self.write("latin.csv", raw="work_id,title\nw1,Quérinthe Abbey\n".encode("latin-1"))
        result = self.run_check("table.csv", "bom.csv", "latin.csv")
        self.assertEqual(result.returncode, 1)
        report = parse(result.stdout)["table.csv"]
        # Every check that could show a value has fired.
        for start in ("work_id: 2 row(s) repeat an ID", "work_id: 1 row(s) without an ID", "1 row(s) have a different"):
            self.assertFinding(report["PROBLEM"], start)
        for start in ("2 rows are identical", "title: 1 value(s) with spaces", "genre: both ';' and '|'",
                      "pub_date: 1 value(s) not in ISO", "language_code: 1 value(s) not a three-letter",
                      "author: 1 group(s)", "place: gaps written in"):
            self.assertFinding(report["CHECK"], start)
        self.assertFinding(report["NOTE"], "shelf_number: 1 value(s) begin with 0")
        output = result.stdout + result.stderr
        for value in list(self.VALUES.values()) + ["Ossenvale", "Querinthe", "Quérinthe"]:
            for part in value.replace(";", " ").replace("|", " ").replace(",", " ").split():
                self.assertNotIn(part, output)

    def test_no_values_from_a_table_without_a_header(self):
        # The first line is taken as the header; names that break the convention are shown
        # as column numbers, so data on line 1 do not reach the output.
        first = ["Ada Zorblax", "Vexmoor Hall", "1987-02-03", "Quenmoor Press", "Drellish", "Pell\u00edthorne"]
        self.write("plain.csv", ",".join(first) + "\n"
                   "Bo Quux, Hallow End,1990,NA,Drellish,Tarnby\n"
                   "Cy Wend,Hallow End,1991,n/a,drellish,Tarnby\n"
                   "Cy Wend,Hallow End,1991,n/a,drellish,Tarnby\n"
                   "Dee Morrow,Elsewhere\n")
        result = self.run_check("plain.csv")
        self.assertEqual(result.returncode, 1)
        report = parse(result.stdout)["plain.csv"]
        # Findings for these columns are made, and name them by number.
        self.assertIn("column names not in lower case with words joined by '_': column 1, column 2, "
                      "column 3, column 4, column 5, column 6. If line 1 holds data rather than names, "
                      "add a header row", report["CHECK"])
        self.assertFinding(report["CHECK"], "column 2: 1 value(s) with spaces")
        self.assertFinding(report["CHECK"], "column 4: gaps written in 2 ways")
        self.assertIn("column 4: no values, only gaps", report["NOTE"])
        self.assertFinding(report["CHECK"], "column 5: 1 group(s) of values")
        self.assertFinding(report["CHECK"], "2 rows are identical")
        self.assertFinding(report["PROBLEM"], "1 row(s) have a different number of fields")
        for value in first + ["Pellithorne", "Quux", "Hallow", "Wend", "drellish", "Tarnby", "Morrow"]:
            for part in value.split():
                self.assertNotIn(part, result.stdout + result.stderr)

    def test_line_1_with_a_number_or_date_numbers_every_column(self):
        # "1987" cannot be a column name, so line 1 is taken to hold data, and even the cells
        # that look like names ("quillmore", "eng") are not printed.
        text = ("quillmore,eng,1987\n"
                "Zorvex, Plain,1990\n"
                "Zorvex,NA,1991\n"
                "Zorvex,n/a,1992\n")
        report = self.check(text)
        self.assertIn("line 1 may hold data rather than column names: column(s) 3 hold a number or a "
                      "date. Add a header row; until then every column is shown by its number", report["CHECK"])
        self.assertFinding(report["CHECK"], "column 2: 1 value(s) with spaces")
        self.assertFinding(report["CHECK"], "column 2: gaps written in 2 ways")
        for word in ("quillmore", "eng", "1987", "Zorvex", "Plain"):
            self.assertNotRegex(self.result.stdout, rf"\b{word}\b")
        for date_like in ("1987-02-03", "18xx"):
            report = self.check(f"{date_like},quillmore\nx,y\n")
            self.assertFinding(report["CHECK"], "line 1 may hold data rather than column names: column(s) 1")
            self.assertNotIn("quillmore", self.result.stdout)
        report = self.check(text, "--show-values")
        self.assertIn("line 1 may hold data rather than column names: column(s) 3 hold a number or a "
                      "date. Add a header row", report["CHECK"])
        self.assertFinding(report["CHECK"], "eng: 1 value(s) with spaces")

    def test_header_less_file_of_lower_case_words_is_not_recognised(self):
        # The documented limit (docstring and tables.md), not a bug: a line 1 of lower-case
        # words without a number or a date looks like a header, so its cells are shown as
        # column names.
        report = self.check("quillmore,eng,tarnby\nQuillmore,eng, Tarnby\nquillmore,ita,x\n")
        self.assertNoFinding(report["CHECK"], "line 1 may hold data")
        self.assertFinding(report["CHECK"], "quillmore: 1 group(s) of values")
        self.assertFinding(report["CHECK"], "tarnby: 1 value(s) with spaces")

    def test_show_values(self):
        self.write("table.csv", self.table())
        result = self.run_check("table.csv", "--show-values")
        report = parse(result.stdout)["table.csv"]
        duplicate = [f for f in report["PROBLEM"] if "repeat an ID" in f]
        self.assertEqual(duplicate, [f"work_id: 2 row(s) repeat an ID used above (lines 3, 7): "
                                     f"'{self.VALUES['duplicate_id']}'; 'w5'"])
        self.assertIn(repr(self.VALUES["bad_language"]), result.stdout)
        self.assertIn(repr(self.VALUES["title_space"]), result.stdout)

    def test_show_values_cuts_long_values_and_shows_three_at_most(self):
        long_value = "Q" + "w" * 70 + " Zenthorpe"
        rows = [f"w{n}, Pellucid{n}" for n in range(1, 6)] + [f'w6," {long_value}"']
        self.write("table.csv", "work_id,title\n" + "\n".join(rows) + "\n")
        result = self.run_check("table.csv", "--show-values")
        spaced = [f for f in parse(result.stdout)["table.csv"]["CHECK"] if f.startswith("title: 6 value(s)")]
        self.assertEqual(len(spaced), 1, result.stdout)
        self.assertTrue(spaced[0].endswith(": ' Pellucid1'; ' Pellucid2'; ' Pellucid3'"), spaced)
        for n in (4, 5):
            self.assertNotIn(f"Pellucid{n}", result.stdout)
        # A long value: its first 60 characters and "...".
        self.write("long.csv", f'work_id,title\nw1," {long_value}"\n')
        result = self.run_check("long.csv", "--show-values")
        self.assertIn(repr((" " + long_value)[:60] + "..."), result.stdout)
        self.assertNotIn("Zenthorpe", result.stdout)


class ExitCodeAndFilesTest(TableCheckCase):

    def test_only_checks_and_notes_exit_0(self):
        self.write("a.csv", "Title,pub_date\nOne,July 1976\nTwo,\nThree,NA\nFour,n/a\n")
        result = self.run_check("a.csv")
        self.assertEqual(result.returncode, 0, result.stdout)
        report = parse(result.stdout)["a.csv"]
        self.assertEqual(report["PROBLEM"], [])
        self.assertTrue(report["CHECK"] and report["NOTE"], report)
        self.assertIn("  0 problem(s), ", result.stdout)

    def test_several_files_each_reported_and_any_problem_gives_exit_1(self):
        self.write("one.csv", "work_id,title\nw1,One\n")
        self.write("two.csv", "work_id,title\nw1,One\nw1,Two\n")
        self.write("three.tsv", "work_id\ttitle\nw1\tOne\n")
        result = self.run_check("one.csv", "two.csv", "three.tsv")
        self.assertEqual(result.returncode, 1)
        report = parse(result.stdout)
        self.assertEqual(list(report), ["one.csv", "two.csv", "three.tsv"])
        self.assertEqual(report["one.csv"]["PROBLEM"], [])
        self.assertEqual(len(report["two.csv"]["PROBLEM"]), 1)
        self.assertEqual(report["three.tsv"]["PROBLEM"], [])
        self.assertEqual(result.stdout.count(" problem(s), "), 3)
        result = self.run_check("one.csv", "three.tsv")
        self.assertEqual(result.returncode, 0)


class ReadOnlyTest(TableCheckCase):

    def snapshot(self) -> dict:
        return {p.relative_to(self.dir).as_posix(): (p.read_bytes() if p.is_file() else None, p.stat().st_mtime_ns)
                for p in sorted(self.dir.rglob("*"))}

    def test_changes_nothing(self):
        self.write("a.csv", "work_id,title\nw1, One\nw1,One\n")
        self.write("b.tsv", "Title\tpub_date\nOne\tJuly 1976\n")
        self.write("c.csv", "﻿work_id,title\nw1,One\n")
        self.write("d.csv", raw="work_id,title\nw1,Café\n".encode("latin-1"))
        (self.dir / "sub").mkdir()
        self.write("sub/e.csv", "")
        before = self.snapshot()
        for args in (["a.csv", "b.tsv", "c.csv", "d.csv", "sub/e.csv"],
                     ["a.csv", "b.tsv", "c.csv", "d.csv", "sub/e.csv", "--show-values"],
                     ["a.csv", "--id", "title", "--delimiter", ","]):
            self.run_check(*args)
        self.assertEqual(self.snapshot(), before)


if __name__ == "__main__":
    unittest.main()
