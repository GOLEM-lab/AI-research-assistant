"""Tests for code/tools/agreement.py: the coefficients, then each subcommand end to end."""

from __future__ import annotations

import csv
import json
import sys
import unittest
from pathlib import Path

import helpers

agreement = helpers.load_module("agreement_under_test", helpers.AGREEMENT)


def write_jsonl(path: Path, rows: list) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    return path


def read_jsonl(path: Path) -> list:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def labels_file(path: Path, annotator: str, labels: dict) -> Path:
    return write_jsonl(path, [{"id": k, "annotator": annotator, "label": v} for k, v in labels.items()])


def case_insensitive_tmp() -> bool:
    """True if the file system under /tmp treats "a" and "A" as the same name."""
    folder = helpers.make_tmpdir("agreement-case-")
    (folder / "probe").write_text("", encoding="utf-8")
    return (folder / "PROBE").exists()


class CohenKappaTest(unittest.TestCase):

    def test_hand_computed_example(self):
        # 10 items. a: A A A A A B B B B B; b: A A A A B B B B B A.
        # Observed agreement: items 1-4 (A) and 6-9 (B) = 8/10 = 0.8.
        # Marginals: a has A 5, B 5; b has A 5, B 5.
        # Expected agreement: (5*5 + 5*5) / 10^2 = 50/100 = 0.5.
        # kappa = (0.8 - 0.5) / (1 - 0.5) = 0.6.
        a = dict(zip(map(str, range(1, 11)), "AAAAABBBBB"))
        b = dict(zip(map(str, range(1, 11)), "AAAABBBBBA"))
        n, observed, kappa = agreement.cohen_kappa(a, b)
        self.assertEqual(n, 10)
        self.assertAlmostEqual(observed, 0.8)
        self.assertAlmostEqual(kappa, 0.6)

    def test_unequal_marginals(self):
        # a: A A A B; b: A A B B. Observed: items 1, 2 and 4 agree = 3/4 = 0.75.
        # Marginals: a A 3, B 1; b A 2, B 2. Expected: (3*2 + 1*2) / 16 = 8/16 = 0.5.
        # kappa = (0.75 - 0.5) / 0.5 = 0.5.
        a = {"1": "A", "2": "A", "3": "A", "4": "B"}
        b = {"1": "A", "2": "A", "3": "B", "4": "B"}
        n, observed, kappa = agreement.cohen_kappa(a, b)
        self.assertEqual(n, 4)
        self.assertAlmostEqual(observed, 0.75)
        self.assertAlmostEqual(kappa, 0.5)

    def test_perfect_agreement(self):
        # Observed 1; expected (2*2 + 2*2)/16 = 0.5; kappa = (1 - 0.5)/(1 - 0.5) = 1.
        a = {"1": "A", "2": "A", "3": "B", "4": "B"}
        n, observed, kappa = agreement.cohen_kappa(a, dict(a))
        self.assertEqual((n, observed), (4, 1.0))
        self.assertAlmostEqual(kappa, 1.0)

    def test_agreement_exactly_at_chance(self):
        # a: A A B B; b: A B A B. Observed: items 1 and 4 = 2/4 = 0.5.
        # Expected: (2*2 + 2*2) / 16 = 0.5. kappa = (0.5 - 0.5) / 0.5 = 0.
        a = {"1": "A", "2": "A", "3": "B", "4": "B"}
        b = {"1": "A", "2": "B", "3": "A", "4": "B"}
        n, observed, kappa = agreement.cohen_kappa(a, b)
        self.assertAlmostEqual(observed, 0.5)
        self.assertAlmostEqual(kappa, 0.0)

    def test_expected_agreement_one_gives_none(self):
        # Both use only A: expected = (3*3)/3^2 = 1, so kappa = 0/0, undefined.
        a = {"1": "A", "2": "A", "3": "A"}
        n, observed, kappa = agreement.cohen_kappa(a, dict(a))
        self.assertEqual((n, observed), (3, 1.0))
        self.assertIsNone(kappa)

    def test_only_shared_items_count(self):
        # Item 3 is labelled by a only, item 4 by b only: only items 1 and 2 are compared.
        a = {"1": "A", "2": "B", "3": "A"}
        b = {"1": "A", "2": "B", "4": "B"}
        n, observed, kappa = agreement.cohen_kappa(a, b)
        self.assertEqual(n, 2)
        self.assertAlmostEqual(observed, 1.0)

    def test_no_items_in_common(self):
        self.assertEqual(agreement.cohen_kappa({"1": "A"}, {"2": "A"}), (0, None, None))


class KrippendorffAlphaTest(unittest.TestCase):

    def test_published_nominal_example(self):
        # Krippendorff, K. (2011). Computing Krippendorff's Alpha-Reliability. Annenberg
        # School for Communication, University of Pennsylvania. The nominal example with
        # four observers, twelve units and missing values (None). Unit 12 has one value
        # only, so 11 units are pairable; the coincidence matrix has n = 40 pairable values,
        # with marginals n1 = 9, n2 = 13, n3 = 10, n4 = 5, n5 = 3. The paper reports
        # alpha (nominal) = 0.743. Here: off-diagonal sum of o_ck = 8, and
        # sum over c != k of n_c * n_k = 40^2 - (81 + 169 + 100 + 25 + 9) = 1216, so
        # alpha = 1 - (40 - 1) * 8 / 1216 = 1 - 312/1216 = 0.74342...
        data = {
            "A": [1, 2, 3, 3, 2, 1, 4, 1, 2, None, None, None],
            "B": [1, 2, 3, 3, 2, 2, 4, 1, 2, 5, None, 3],
            "C": [None, 3, 3, 3, 2, 3, 4, 2, 2, 5, 1, None],
            "D": [1, 2, 3, 3, 2, 4, 4, 1, 2, 5, 1, None],
        }
        table = {obs: {str(i + 1): str(v) for i, v in enumerate(values) if v is not None}
                 for obs, values in data.items()}
        used, alpha = agreement.krippendorff_alpha(table, ["A", "B", "C", "D"])
        self.assertEqual(used, 11)
        self.assertAlmostEqual(alpha, 1 - 39 * 8 / 1216, places=9)
        self.assertEqual(round(alpha, 3), 0.743)

    def test_hand_computed_three_annotators_with_missing(self):
        # Annotators x, y, z; "-" is missing.
        #   u1: A A A   m=3: 6 ordered pairs (A,A), each weight 1/(m-1) = 1/2 -> o_AA += 3
        #   u2: A B -   m=2: (A,B), (B,A), weight 1          -> o_AB += 1, o_BA += 1
        #   u3: B B B   m=3: 6 pairs (B,B), weight 1/2        -> o_BB += 3
        #   u4: A A B   m=3: (A,A) x2 -> o_AA += 1; (A,B) x2 -> o_AB += 1; (B,A) x2 -> o_BA += 1
        #   u5: B - -   one value: not pairable, left out
        # o_AA = 4, o_AB = 2, o_BA = 2, o_BB = 3; n_A = 6, n_B = 5, n = 11.
        # alpha = 1 - (n - 1) * (o_AB + o_BA) / (n_A*n_B + n_B*n_A) = 1 - 10*4/60 = 1/3.
        table = {
            "x": {"u1": "A", "u2": "A", "u3": "B", "u4": "A", "u5": "B"},
            "y": {"u1": "A", "u2": "B", "u3": "B", "u4": "A"},
            "z": {"u1": "A", "u3": "B", "u4": "B"},
        }
        used, alpha = agreement.krippendorff_alpha(table, ["x", "y", "z"])
        self.assertEqual(used, 4)
        self.assertAlmostEqual(alpha, 1 / 3)

    def test_two_annotators_hand_computed(self):
        # u1 (A,A): o_AA += 2; u2 (A,B): o_AB += 1, o_BA += 1; u3 (B,B): o_BB += 2.
        # n_A = 3, n_B = 3, n = 6. alpha = 1 - 5 * 2 / (3*3 + 3*3) = 1 - 10/18 = 4/9.
        table = {"a": {"1": "A", "2": "A", "3": "B"}, "b": {"1": "A", "2": "B", "3": "B"}}
        used, alpha = agreement.krippendorff_alpha(table, ["a", "b"])
        self.assertEqual(used, 3)
        self.assertAlmostEqual(alpha, 4 / 9)

    def test_only_one_value_gives_none(self):
        table = {"a": {"1": "A", "2": "A"}, "b": {"1": "A", "2": "A"}}
        self.assertEqual(agreement.krippendorff_alpha(table, ["a", "b"]), (2, None))

    def test_no_pairable_units(self):
        table = {"a": {"1": "A"}, "b": {"2": "B"}}
        self.assertEqual(agreement.krippendorff_alpha(table, ["a", "b"]), (0, None))


class CommandTest(unittest.TestCase):
    """Runs agreement.py as a subprocess in a temporary folder."""

    def setUp(self):
        self.dir = helpers.make_tmpdir("agreement-")

    def cli(self, *args):
        return helpers.run([sys.executable, helpers.AGREEMENT, *args], cwd=self.dir)

    def read_csv(self, name):
        with (self.dir / name).open(encoding="utf-8", newline="") as f:
            return list(csv.reader(f))


class SheetTest(CommandTest):

    def test_columns_without_options(self):
        write_jsonl(self.dir / "items.jsonl", [
            {"id": "1", "text": "first text"},
            {"text": "second, with a comma", "meta": {"id": 2}},
        ])
        result = self.cli("sheet", "items.jsonl", "--out", "sheet.csv")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        rows = self.read_csv("sheet.csv")
        self.assertEqual(rows[0], ["id", "text", "label", "note"])
        self.assertEqual(rows[1:], [["1", "first text", "", ""], ["2", "second, with a comma", "", ""]])

    def test_options_column_for_blind_file(self):
        write_jsonl(self.dir / "blind.jsonl", [
            {"id": "1", "text": "t1", "options": ["POS", "NEG"]},
            {"id": "2", "text": "t2", "options": []},
        ])
        result = self.cli("sheet", "blind.jsonl", "--out", "judge.csv")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        rows = self.read_csv("judge.csv")
        self.assertEqual(rows[0], ["id", "text", "options", "label", "note"])
        self.assertEqual(rows[1], ["1", "t1", "POS | NEG", "", ""])
        self.assertEqual(rows[2], ["2", "t2", "", "", ""])

    def test_refuses_existing_out(self):
        write_jsonl(self.dir / "items.jsonl", [{"id": "1", "text": "t"}])
        (self.dir / "sheet.csv").write_text("keep me", encoding="utf-8")
        result = self.cli("sheet", "items.jsonl", "--out", "sheet.csv")
        self.assertEqual(result.returncode, 1)
        self.assertIn("STOP", result.stdout)
        self.assertEqual((self.dir / "sheet.csv").read_text(encoding="utf-8"), "keep me")

    def test_refuses_items_without_text(self):
        write_jsonl(self.dir / "items.jsonl", [{"id": "1"}])
        result = self.cli("sheet", "items.jsonl", "--out", "sheet.csv")
        self.assertEqual(result.returncode, 1)
        self.assertFalse((self.dir / "sheet.csv").exists())


class CollectTest(CommandTest):

    def test_blank_labels_become_null_and_notes_kept(self):
        with (self.dir / "filled.csv").open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["id", "text", "label", "note"])
            writer.writerow(["1", "t1", "POS", ""])
            writer.writerow(["2", "t2", "  ", "not sure"])
            writer.writerow(["3", "t3", "NEG", ""])
        result = self.cli("collect", "filled.csv", "--annotator", "ann", "--out", "out/ann.jsonl")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("1 without a label", result.stdout)
        self.assertEqual(read_jsonl(self.dir / "out" / "ann.jsonl"), [
            {"id": "1", "annotator": "ann", "label": "POS"},
            {"id": "2", "annotator": "ann", "label": None, "note": "not sure"},
            {"id": "3", "annotator": "ann", "label": "NEG"},
        ])

    def test_utf8_bom_from_a_spreadsheet(self):
        # Excel saves "CSV UTF-8" with a byte-order mark; the first column must still be "id".
        (self.dir / "bom.csv").write_text("id,text,label,note\n1,café,POS,\n", encoding="utf-8-sig")
        self.assertTrue((self.dir / "bom.csv").read_bytes().startswith(b"\xef\xbb\xbf"))
        result = self.cli("collect", "bom.csv", "--annotator", "ann", "--out", "ann.jsonl")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(read_jsonl(self.dir / "ann.jsonl"), [{"id": "1", "annotator": "ann", "label": "POS"}])

    def test_refuses_sheet_without_label_column(self):
        (self.dir / "bad.csv").write_text("id,text\n1,t\n", encoding="utf-8")
        result = self.cli("collect", "bad.csv", "--annotator", "ann", "--out", "ann.jsonl")
        self.assertEqual(result.returncode, 1)
        self.assertIn("'id' and 'label'", result.stdout)

    def test_refuses_existing_out(self):
        (self.dir / "s.csv").write_text("id,label\n1,A\n", encoding="utf-8")
        (self.dir / "ann.jsonl").write_text("old\n", encoding="utf-8")
        result = self.cli("collect", "s.csv", "--annotator", "ann", "--out", "ann.jsonl")
        self.assertEqual(result.returncode, 1)
        self.assertEqual((self.dir / "ann.jsonl").read_text(encoding="utf-8"), "old\n")


class FromRunTest(CommandTest):

    def make_run(self, records):
        write_jsonl(self.dir / "run" / "responses.jsonl",
                    [{"id": i, "run": r, "label": lab, "response": None, "error": None}
                     for i, r, lab in records])

    def test_runs_majority_and_summary(self):
        self.make_run([
            ("a", 1, "POS"), ("a", 2, "POS"), ("a", 3, "POS"),   # all runs equal
            ("b", 1, "POS"), ("b", 2, "NEG"), ("b", 3, "POS"),   # majority POS, not all equal
            ("c", 1, "POS"), ("c", 2, "NEG"), ("c", 3, None),    # a run gave no label; 1 < 1.5
        ])
        result = self.cli("from-run", "run", "--name", "llm", "--out", "llm.jsonl")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        rows = read_jsonl(self.dir / "llm.jsonl")
        by = {(r["id"], r["annotator"]): r["label"] for r in rows}
        self.assertEqual(len(rows), 12)  # 3 items x (3 runs + majority)
        self.assertEqual(by[("a", "llm#1")], "POS")
        self.assertEqual(by[("a", "llm")], "POS")
        self.assertEqual(by[("b", "llm#2")], "NEG")
        self.assertEqual(by[("b", "llm")], "POS")
        self.assertIsNone(by[("c", "llm#3")])
        self.assertIsNone(by[("c", "llm")])
        self.assertIn("3 items, 3 run(s)", result.stdout)
        self.assertIn("all runs equal: 1 (33.3%)", result.stdout)
        self.assertIn("majority, not all equal: 1 (33.3%)", result.stdout)
        self.assertIn("a run gave no label: 1 (33.3%)", result.stdout)

    def test_tie_gives_no_majority(self):
        self.make_run([
            ("a", 1, "POS"), ("a", 2, "NEG"), ("a", 3, "POS"), ("a", 4, "NEG"),
            ("b", 1, "POS"), ("b", 2, "POS"), ("b", 3, "POS"), ("b", 4, "NEG"),
        ])
        result = self.cli("from-run", "run", "--name", "m", "--out", "m.jsonl")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        by = {(r["id"], r["annotator"]): r["label"] for r in read_jsonl(self.dir / "m.jsonl")}
        self.assertIsNone(by[("a", "m")])          # 2 of 4 is not more than half
        self.assertEqual(by[("b", "m")], "POS")    # 3 of 4
        self.assertIn("no majority: 1 (50.0%)", result.stdout)

    def test_single_run(self):
        self.make_run([("a", 1, "POS"), ("b", 1, None)])
        result = self.cli("from-run", "run", "--name", "m", "--out", "m.jsonl")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        by = {(r["id"], r["annotator"]): r["label"] for r in read_jsonl(self.dir / "m.jsonl")}
        self.assertEqual(by, {("a", "m#1"): "POS", ("a", "m"): "POS", ("b", "m#1"): None, ("b", "m"): None})
        self.assertNotIn("runs equal", result.stdout)

    def test_output_feeds_agree(self):
        # The majority rows with null labels are skipped as empty by 'agree'.
        self.make_run([("a", 1, "POS"), ("a", 2, "NEG"), ("b", 1, "NEG"), ("b", 2, "NEG")])
        self.cli("from-run", "run", "--name", "m", "--out", "m.jsonl")
        result = self.cli("agree", "m.jsonl", "--annotators", "m#1,m#2")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("50.0", result.stdout)
        self.assertIn("Empty labels skipped: 1", result.stdout)


class CountsTest(CommandTest):

    def test_counts_and_rare_label_note(self):
        labels_file(self.dir / "a.jsonl", "ann", {str(i): ("POS" if i < 6 else "NEG") for i in range(1, 9)})
        write_jsonl(self.dir / "b.jsonl", [{"id": "1", "annotator": "bob", "label": ""},
                                           {"id": "2", "annotator": "bob", "label": "POS"}])
        result = self.cli("counts", "a.jsonl", "b.jsonl")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("ann: 8 items; NEG 3, POS 5", result.stdout)
        self.assertIn("bob: 1 items; POS 1", result.stdout)
        self.assertIn("empty labels skipped: 1", result.stdout)
        # POS is used 6 times overall, NEG 3 times: only NEG is rare.
        self.assertIn("NOTE  used fewer than 5 times: NEG.", result.stdout)

    def test_no_note_when_no_label_is_rare(self):
        labels_file(self.dir / "a.jsonl", "ann", {str(i): ("POS" if i % 2 else "NEG") for i in range(10)})
        result = self.cli("counts", "a.jsonl")
        self.assertNotIn("NOTE", result.stdout)


class AgreeTest(CommandTest):

    def setUp(self):
        super().setUp()
        # The 10-item example of CohenKappaTest: 80 % agreement, kappa 0.6.
        labels_file(self.dir / "a.jsonl", "ann", dict(zip(map(str, range(1, 11)), "AAAAABBBBB")))
        labels_file(self.dir / "b.jsonl", "bob", dict(zip(map(str, range(1, 11)), "AAAABBBBBA")))

    def test_table_and_out_csv(self):
        result = self.cli("agree", "a.jsonl", "b.jsonl", "--out", "table.csv")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("80.0", result.stdout)
        self.assertIn("0.600", result.stdout)
        rows = self.read_csv("table.csv")
        self.assertEqual(rows[0], ["annotator_a", "annotator_b", "items", "percent_agreement", "cohen_kappa"])
        self.assertEqual(rows[1], ["ann", "bob", "10", "80.0", "0.600"])
        # alpha for two annotators, 10 items: n_A = n_B = 10, n = 20, disagreements o_AB + o_BA = 4,
        # alpha = 1 - 19 * 4 / (2 * 10 * 10) = 1 - 76/200 = 0.62.
        self.assertEqual(rows[2][0], "all")
        self.assertEqual(rows[2][2], "10")
        self.assertEqual(rows[2][4], "krippendorff_alpha=0.620")

    def test_refuses_existing_out(self):
        (self.dir / "table.csv").write_text("old", encoding="utf-8")
        result = self.cli("agree", "a.jsonl", "b.jsonl", "--out", "table.csv")
        self.assertEqual(result.returncode, 1)
        self.assertIn("exists already", result.stdout)
        self.assertEqual((self.dir / "table.csv").read_text(encoding="utf-8"), "old")

    def test_unknown_annotator_refused(self):
        result = self.cli("agree", "a.jsonl", "b.jsonl", "--annotators", "ann,zoe")
        self.assertEqual(result.returncode, 1)
        self.assertIn("no labels for: zoe", result.stdout)

    def test_undefined_kappa_is_shown(self):
        labels_file(self.dir / "c.jsonl", "c1", {"1": "A", "2": "A"})
        labels_file(self.dir / "d.jsonl", "c2", {"1": "A", "2": "A"})
        result = self.cli("agree", "c.jsonl", "d.jsonl")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("undefined", result.stdout)


class SampleTest(CommandTest):
    """Disagreement groups between 'coder' (a) and 'model' (b), by (a label, b label):
         (A, B): items 1-4    4 items
         (B, A): item 5       1 item
         (A, C): items 6-7    2 items
       agreements: items 8-12 (5 items)."""

    A = {"1": "A", "2": "A", "3": "A", "4": "A", "5": "B", "6": "A", "7": "A",
         "8": "A", "9": "B", "10": "C", "11": "A", "12": "B"}
    B = {"1": "B", "2": "B", "3": "B", "4": "B", "5": "A", "6": "C", "7": "C",
         "8": "A", "9": "B", "10": "C", "11": "A", "12": "B"}
    GROUP = {"1": ("A", "B"), "2": ("A", "B"), "3": ("A", "B"), "4": ("A", "B"),
             "5": ("B", "A"), "6": ("A", "C"), "7": ("A", "C")}

    def setUp(self):
        super().setUp()
        labels_file(self.dir / "coder.jsonl", "coder", self.A)
        labels_file(self.dir / "model.jsonl", "model", self.B)
        write_jsonl(self.dir / "items.jsonl", [{"id": k, "text": f"item text number {k}"} for k in self.A])

    def sample(self, *extra, out="blind.jsonl", key="key.jsonl"):
        return self.cli("sample", "coder.jsonl", "model.jsonl", "--a", "coder", "--b", "model",
                        "--items", "items.jsonl", "--out", out, "--key", key, *extra)

    def chosen_groups(self, key="key.jsonl"):
        rows = read_jsonl(self.dir / key)
        return [self.GROUP[r["id"]] for r in rows if not r["random"]]

    def test_smallest_groups_first(self):
        # Budget 2: one from each of the two smallest groups, (B, A) and (A, C); none from (A, B).
        result = self.sample("--disagreements", "2")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(sorted(self.chosen_groups()), [("A", "C"), ("B", "A")])

    def test_round_robin(self):
        # Budget 4: round 1 takes one from (B,A), (A,C), (A,B); round 2: (B,A) is empty, so (A,C).
        result = self.sample("--disagreements", "4")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        groups = self.chosen_groups()
        self.assertEqual(groups.count(("B", "A")), 1)
        self.assertEqual(groups.count(("A", "C")), 2)
        self.assertEqual(groups.count(("A", "B")), 1)
        self.assertIn("12 items labelled by both; 7 disagreements in 3 pairs", result.stdout)

    def test_all_disagreements_when_budget_is_large(self):
        self.sample("--disagreements", "150")
        self.assertEqual(len(self.chosen_groups()), 7)

    def test_random_items_and_blind_file(self):
        result = self.sample("--disagreements", "3", "--random", "4", "--seed", "7")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        blind = read_jsonl(self.dir / "blind.jsonl")
        key = read_jsonl(self.dir / "key.jsonl")
        self.assertEqual(len(blind), 7)
        self.assertEqual([b["id"] for b in blind], [k["id"] for k in key])  # same order
        chosen = {k["id"] for k in key if not k["random"]}
        randoms = [k for k in key if k["random"]]
        self.assertEqual(len(chosen), 3)
        self.assertEqual(len(randoms), 4)
        self.assertFalse(chosen & {k["id"] for k in randoms})
        for b, k in zip(blind, key):
            self.assertEqual(set(b), {"id", "text", "options"})
            self.assertEqual(b["text"], f"item text number {b['id']}")
            self.assertEqual(k["sources"], {"coder": self.A[k["id"]], "model": self.B[k["id"]]})
            if k["random"]:
                self.assertEqual(b["options"], [])
                self.assertEqual(k["shown"], [])
            else:
                self.assertEqual(b["options"], k["shown"])
                self.assertEqual(sorted(b["options"]), sorted([self.A[k["id"]], self.B[k["id"]]]))
        # No source names in the blind file.
        text = (self.dir / "blind.jsonl").read_text(encoding="utf-8")
        self.assertNotIn("coder", text)
        self.assertNotIn("model", text)
        self.assertNotIn("sources", text)

    def test_same_seed_same_output(self):
        self.sample("--disagreements", "4", "--random", "3", "--seed", "3", out="b1.jsonl", key="k1.jsonl")
        self.sample("--disagreements", "4", "--random", "3", "--seed", "3", out="b2.jsonl", key="k2.jsonl")
        self.assertEqual((self.dir / "b1.jsonl").read_bytes(), (self.dir / "b2.jsonl").read_bytes())
        self.assertEqual((self.dir / "k1.jsonl").read_bytes(), (self.dir / "k2.jsonl").read_bytes())

    def test_refuses_existing_blind_file(self):
        (self.dir / "blind.jsonl").write_text("old\n", encoding="utf-8")
        result = self.sample()
        self.assertEqual(result.returncode, 1)
        self.assertEqual((self.dir / "blind.jsonl").read_text(encoding="utf-8"), "old\n")
        self.assertFalse((self.dir / "key.jsonl").exists())

    def test_refuses_existing_key_file(self):
        (self.dir / "key.jsonl").write_text("old\n", encoding="utf-8")
        result = self.sample()
        self.assertEqual(result.returncode, 1)
        self.assertIn("exists already", result.stdout)
        self.assertEqual((self.dir / "key.jsonl").read_text(encoding="utf-8"), "old\n")

    def test_existing_key_file_leaves_no_blind_file(self):
        # Both names are checked before either file is written, so a refusal leaves no
        # blind file without its key.
        (self.dir / "key.jsonl").write_text("old\n", encoding="utf-8")
        result = self.sample()
        self.assertEqual(result.returncode, 1)
        self.assertFalse((self.dir / "blind.jsonl").exists())

    def test_same_name_for_out_and_key_refused(self):
        # The key must stay away from the judge, so one file cannot be both.
        (self.dir / "sub").mkdir()
        for out, key in (("judge.jsonl", "judge.jsonl"), ("judge.jsonl", "./sub/../judge.jsonl")):
            result = self.sample(out=out, key=key)
            self.assertEqual(result.returncode, 1, (out, key))
            self.assertIn("--out and --key must be different files", result.stdout)
            self.assertFalse((self.dir / "judge.jsonl").exists())

    @unittest.skipUnless(case_insensitive_tmp(), "the file system of /tmp tells upper and lower case apart")
    def test_names_differing_only_in_case_on_a_case_insensitive_disk(self):
        # On macOS and Windows "judge.jsonl" and "Judge.jsonl" are one file.
        result = self.sample(out="judge.jsonl", key="Judge.jsonl")
        self.assertEqual(result.returncode, 1)
        self.assertIn("--out and --key must be different files", result.stdout)
        self.assertFalse((self.dir / "judge.jsonl").exists())

    def test_refuses_items_without_text(self):
        write_jsonl(self.dir / "items.jsonl", [{"id": k, "text": "t"} for k in self.A if k != "5"])
        result = self.sample()
        self.assertEqual(result.returncode, 1)
        self.assertIn("1 items have labels but no text", result.stdout)
        self.assertFalse((self.dir / "blind.jsonl").exists())

    def test_unknown_annotator_refused(self):
        result = self.cli("sample", "coder.jsonl", "--a", "coder", "--b", "model",
                          "--items", "items.jsonl", "--out", "o.jsonl", "--key", "k.jsonl")
        self.assertEqual(result.returncode, 1)
        self.assertIn("no labels for model", result.stdout)


if __name__ == "__main__":
    unittest.main()
