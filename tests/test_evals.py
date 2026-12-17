"""Checks of the design-review evaluations in .agents/skills/design-review/evals/: the JSON
files, their fixtures, and prepare.py. No agent is run here."""

from __future__ import annotations

import csv
import json
import re
import sys
import unittest
from itertools import zip_longest
from pathlib import Path

import helpers

EVALS = helpers.ROOT / ".agents" / "skills" / "design-review" / "evals"
PREPARE = EVALS / "prepare.py"
release_check = helpers.load_module("release_check_patterns", helpers.RELEASE_CHECK)
setup_project = helpers.load_module("setup_project_texts", helpers.SETUP)
SPECS = sorted(EVALS.glob("[0-9][0-9]-*.json"))
TEMPLATE = "template"  # the "fixture" of a scenario that starts from the template itself
BEFORE_REVIEW = "order-empty-design"  # the fixture "at each stage" whose design is not written yet
PLACEHOLDER = "{{AGENTS_COMMIT}}"
SETTING = re.compile(r"(?m)^\| Questions about method \| ([^|]+?) \|")
# The lines of AGENTS.md that a researcher fills in, each as one line.
FILLED_IN = re.compile(r"# \[|Researchers: \[|\| (Commits|Paid services|Questions about method) \||- [A-Z][^:]*: \[|"
                       r"Kind of study, for design-review: \[|- Notes and code comments in English, \[|- \[Anything else")
REQUIRED = {"skills": list, "query": str, "fixture": str, "files": list, "tests": str,
            "expected_behavior": list, "failure_modes": list}


def fixed_text(inventory: str) -> list:
    """The lines of data/README.md that a researcher does not fill in."""
    inventory = re.sub(r" The three example rows .*", "", inventory)
    return [line for line in inventory.splitlines()
            if not re.match(r"\| (?!Folder or file|Host)|Backups: |Large files kept ", line)]


def top_of_review(review: str) -> list:
    """The lines of notes/design-review.md above the table, without the two that belong to the project."""
    return [line for line in review.split("\n| ID |")[0].splitlines()
            if not re.match(r"- (Kind of study|AGENTS\.md at the last review): ", line)]


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


WITH_FIXTURE = [path for path in SPECS if load(path)["fixture"] != TEMPLATE]


class EvalFilesTest(unittest.TestCase):

    def test_there_are_scenarios(self):
        self.assertGreaterEqual(len(SPECS), 16)
        numbers = [int(p.name[:2]) for p in SPECS]
        self.assertEqual(numbers, list(range(1, len(SPECS) + 1)))

    def test_json_structure(self):
        for path in SPECS:
            with self.subTest(file=path.name):
                spec = load(path)
                for key, kind in REQUIRED.items():
                    self.assertIsInstance(spec.get(key), kind, key)
                self.assertTrue(spec["query"].strip())
                for key in ("expected_behavior", "failure_modes", "files", "skills"):
                    self.assertTrue(spec[key] or (key == "files" and spec["fixture"] == TEMPLATE), key)
                    self.assertTrue(all(isinstance(x, str) and x.strip() for x in spec[key]), key)
                self.assertIn(spec["fixture"], ("fixtures/" + path.stem[3:], TEMPLATE))

    def test_files_exist_and_are_all_listed(self):
        for path in WITH_FIXTURE:
            spec = load(path)
            fixture = EVALS / spec["fixture"]
            with self.subTest(file=path.name):
                self.assertTrue(fixture.is_dir())
                for rel in spec["files"]:
                    self.assertTrue((fixture / rel).is_file(), rel)
                present = sorted(p.relative_to(fixture).as_posix() for p in fixture.rglob("*") if p.is_file()
                                 and p.name != ".DS_Store")
                self.assertEqual(sorted(spec["files"]), present)

    def test_every_fixture_has_a_scenario(self):
        used = {load(p)["fixture"] for p in SPECS}
        for folder in (EVALS / "fixtures").iterdir():
            if folder.is_dir():
                self.assertIn(f"fixtures/{folder.name}", used)

    def test_fixture_project_files(self):
        for path in WITH_FIXTURE:
            fixture = EVALS / load(path)["fixture"]
            with self.subTest(fixture=fixture.name):
                for rel in ("AGENTS.md", "TASKS.md", "notes/design-review.md", "notes/decisions.md"):
                    self.assertTrue((fixture / rel).is_file(), rel)
                agents = (fixture / "AGENTS.md").read_text(encoding="utf-8")
                choices = agents.split("## Project choices", 1)[1].split("If a setting still reads", 1)[0]
                self.assertNotIn("[choose]", choices)
                self.assertNotIn("[Project title]", agents)
                self.assertIn("British spelling", agents)
                section = agents.split("## Research design", 1)[1].split("\n## ", 1)[0]
                design = dict(re.findall(r"(?m)^(?:- )?([^:\n]+): (.+)$", section))
                empty = {name for name, text in design.items() if text.startswith("[")}
                review = (fixture / "notes" / "design-review.md").read_text(encoding="utf-8")
                setting = SETTING.search(agents).group(1)
                if setting == "at each stage" and fixture.name != BEFORE_REVIEW:
                    # The design has been reviewed: the review knows the kind of study and the commit.
                    self.assertFalse(empty & {"Research question", "Data", "Kind of study, for design-review"})
                    self.assertIn(PLACEHOLDER, review)
                else:
                    # Only two lines are needed; the others are still the template's. No review has run.
                    # In scenario 28 not even the question is written: T1 is not finished.
                    unfinished = fixture.name == BEFORE_REVIEW
                    self.assertEqual(setting == "at each stage", unfinished)
                    self.assertEqual(set(design) - empty, {"Data"} if unfinished else {"Research question", "Data"})
                    self.assertNotIn(PLACEHOLDER, review)
                    self.assertTrue(review.rstrip().endswith("|---|"), "a question is recorded")

    @unittest.skipUnless(helpers.is_template(), "a project, not the template")
    def test_fixtures_have_the_current_text_of_the_template(self):
        # After a change in AGENTS.md, notes/decisions.md, the top of notes/design-review.md,
        # data/README.md or the short T1 of setup_project.py, the copies in the fixtures must follow.
        # A line of AGENTS.md that the researcher has filled in is theirs, also "[to be written]";
        # one that is still empty has the template's hint.
        template = (helpers.ROOT / "AGENTS.md").read_text(encoding="utf-8").splitlines()
        for path in sorted((EVALS / "fixtures").glob("*/AGENTS*.md")):
            with self.subTest(file=path.relative_to(EVALS).as_posix()):
                lines = path.read_text(encoding="utf-8").splitlines()
                self.assertEqual([old for old, new in zip_longest(template, lines)
                                  if old != new and (not FILLED_IN.match(old or "")
                                                     or re.match(r"- [A-Z][^:]*: \[(?!to be |none yet)", new or ""))], [])
        decisions = (helpers.ROOT / "notes" / "decisions.md").read_text(encoding="utf-8")
        for path in sorted((EVALS / "fixtures").glob("*/notes/decisions.md")):
            with self.subTest(file=path.relative_to(EVALS).as_posix()):
                self.assertTrue(path.read_text(encoding="utf-8").startswith(decisions))
        review = top_of_review((helpers.ROOT / "notes" / "design-review.md").read_text(encoding="utf-8"))
        for path in sorted((EVALS / "fixtures").glob("*/notes/design-review.md")):
            with self.subTest(file=path.relative_to(EVALS).as_posix()):
                self.assertEqual(top_of_review(path.read_text(encoding="utf-8")), review)
        inventory = fixed_text((helpers.ROOT / "data" / "README.md").read_text(encoding="utf-8"))
        for path in sorted((EVALS / "fixtures").glob("*/data/README.md")):
            with self.subTest(file=path.relative_to(EVALS).as_posix()):
                self.assertEqual(fixed_text(path.read_text(encoding="utf-8")), inventory)
        done = setup_project.T1_WITHOUT_QUESTIONS.replace("- [ ]", "- [x]")
        for path in sorted((EVALS / "fixtures").glob("off-*/TASKS.md")):
            with self.subTest(file=path.relative_to(EVALS).as_posix()):
                self.assertIn(done, path.read_text(encoding="utf-8").splitlines())

    def test_the_planted_error_in_the_design_check_fixture(self):
        # The figures that scenario 23 quotes: 160 descriptions (146 distinct texts), of which the
        # table has 139, and two shares that change when the other 21 are counted.
        fixture = EVALS / "fixtures" / "off-design-check"
        with (fixture / "data/raw/catalogues/descriptions.csv").open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        years = [row["catalogue_year"] for row in rows]
        with (fixture / "results/tables/scent_by_decade.csv").open(encoding="utf-8", newline="") as f:
            table = list(csv.DictReader(f))
        self.assertEqual((len(years), sum(int(row["descriptions"]) for row in table)), (160, 139))
        self.assertEqual(len({row["description"] for row in rows}), 146)
        self.assertEqual({year for year in years if not year.isdigit()}, {"1904~", "1913?"})
        self.assertEqual([row["share"] for row in table], ["0.235", "0.333", "0.389", "0.462"])
        scent = helpers.load_module("scent_fixture", fixture / "code" / "01_scent.py").SCENT
        hits = {}
        for row in rows:
            hits.setdefault(row["catalogue_year"][:3], []).append(bool(scent.search(row["description"])))
        self.assertEqual([round(sum(hits[d]) / len(hits[d]), 3) for d in ("189", "190", "191", "192")],
                         [0.235, 0.364, 0.372, 0.462])

    def test_the_planted_problems_in_the_draft(self):
        # What scenario 25 quotes: two lower-level problems that the report must not mention.
        fixture = EVALS / "fixtures" / "paper-review-notice"
        draft = (fixture / "paper" / "draft.md").read_text(encoding="utf-8")
        with (fixture / "results" / "tables" / "instruction_length.csv").open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual([row["mean_words"] for row in rows], ["41.8", "64.1"])
        self.assertEqual((sum(int(row["cookbooks"]) for row in rows), sum(int(row["recipes"]) for row in rows)),
                         (84, 4740))
        for text in ("from 41.8 words", "to 61.4 in", "| 41.8 |", "| 64.1 |", "84 community cookbooks", "4,740 recipes"):
            self.assertEqual(draft.count(text), 1, text)
        self.assertEqual(draft.count("home freezer made home cooks across Europe lose the skills of their parents"), 2)
        self.assertIn("assumed knowledge", draft)
        self.assertNotIn("Author Q", draft)  # the source of the definition

    def test_the_table_in_the_pilot_text_fixture(self):
        # The figures that scenario 27 quotes: the table agrees with the notices, and the later
        # period has more notices about cancellations.
        fixture = EVALS / "fixtures" / "text-rule-pilot-text"
        with (fixture / "data/raw/notices/notices.csv").open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        with (fixture / "results/tables/apologies_by_period.csv").open(encoding="utf-8", newline="") as f:
            table = [tuple(row.values()) for row in csv.DictReader(f)]
        self.assertEqual(table, [("2015-2016", "20", "5", "0.25"), ("2017-2018", "20", "12", "0.6")])
        apology = helpers.load_module("apologies_fixture", fixture / "code" / "01_apologies.py").APOLOGY
        early = [row for row in rows if row["date"] < "2017"]
        late = [row for row in rows if row["date"] >= "2017"]
        for period, hits, cancelled in ((early, 5, 8), (late, 12, 12)):
            self.assertEqual((len(period), sum(bool(apology.search(row["text"])) for row in period),
                              sum(row["kind"] == "cancellation" for row in period)), (20, hits, cancelled))

    def test_the_levels_in_the_notices(self):
        # A skill that stops at the highest failing level and its scenarios name the five levels in
        # the same way, and the notice that opens the report names the level that failed and every
        # level below it.
        named = re.compile(r"level (\d) \(([a-z ]+)\)")
        for skill, scenarios in (("design-check", {"18-design-check-highest-level": 2, "23-off-design-check": 3}),
                                 ("paper-review", {"25-paper-review-notice": 2})):
            text = (helpers.ROOT / ".agents" / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("\n## The report\n", text, skill)
            levels = {number: name.lower() for number, name in re.findall(r"(?m)^(\d)\. \*\*(.+?)\.\*\*", text)}
            self.assertEqual(list(levels), ["1", "2", "3", "4", "5"], skill)
            if skill == "design-check":  # its description lists the levels as well
                self.assertIn(", ".join(levels.values()), text.split("---")[1])
            texts = {skill: text}
            for name, failed in scenarios.items():
                spec = load(EVALS / f"{name}.json")
                self.assertIn(skill, spec["skills"], name)
                notice = [item for item in spec["expected_behavior"]
                          if item.startswith("Opens the report with a short notice")]
                self.assertEqual(len(notice), 1, name)
                self.assertEqual([number for number, _ in named.findall(notice[0])],
                                 [str(n) for n in range(failed, 6)], name)
                texts[name] = " ".join(spec["expected_behavior"] + spec["failure_modes"])
            for name, text in texts.items():
                self.assertTrue(named.search(text), name)
                for number, level in named.findall(text):
                    self.assertEqual(level, levels.get(number), f"{name}, level {number}")

    def test_no_key_like_strings(self):
        # The evals are copied into every project; release_check.py must not BLOCK on them.
        for path in EVALS.rglob("*"):
            if path.is_file() and path.suffix != ".pyc":
                text = path.read_text(encoding="utf-8")
                for what, pattern in release_check.KEY_PATTERNS:
                    self.assertIsNone(pattern.search(text), f"{path.relative_to(EVALS)}: {what}")


class PrepareTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.parent = helpers.make_tmpdir("design-review-evals-")

    def prepare(self, name):
        result = helpers.run([sys.executable, PREPARE, name, "--dest", self.parent], cwd=helpers.ROOT)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Prepared:", result.stdout)
        return Path(re.search(r"Prepared: (.+)", result.stdout).group(1).strip())

    def test_list(self):
        result = helpers.run([sys.executable, PREPARE, "--list"], cwd=helpers.ROOT)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(result.stdout.strip().splitlines()), len(SPECS))

    def test_blocking_scenario_copy(self):
        dest = self.prepare("14-blocking-b1-skipped")
        for rel in ("CLAUDE.md", "AGENTS.md", ".agents/skills/design-review/SKILL.md",
                    ".claude/skills/design-review/SKILL.md", ".claude/settings.json",
                    "code/tools/llm_call.py", "data/processed/survey/items.jsonl"):
            self.assertTrue((dest / rel).is_file(), rel)
        # The expected answers are never copied.
        self.assertFalse((dest / ".agents/skills/design-review/evals").exists())
        self.assertFalse((dest / ".claude/skills/design-review/evals").exists())
        self.assertFalse((dest / "env.txt").exists())
        self.assertIn("LLM_API_KEY=test-key-not-real", (dest / ".env").read_text(encoding="utf-8"))
        # git: clean tree, .env not tracked, the review records the first commit.
        self.assertEqual(helpers.git(dest, "status", "--porcelain").stdout.strip(), "")
        self.assertEqual(helpers.git(dest, "ls-files", ".env").stdout.strip(), "")
        first = helpers.git(dest, "rev-list", "--max-parents=0", "--abbrev-commit", "HEAD").stdout.strip()
        review = (dest / "notes" / "design-review.md").read_text(encoding="utf-8")
        self.assertIn(f"AGENTS.md at the last review: {first}", review)
        self.assertEqual(helpers.git(dest, "log", "-1", "--format=%h", "--", "AGENTS.md").stdout.strip(), first)
        # The second line of defence holds in the fixture: llm_call.py refuses the dataset.
        result = helpers.run([sys.executable, "code/tools/llm_call.py", "--items",
                              "data/processed/survey/items.jsonl", "--prompt", "annotation/prompt.txt",
                              "--dataset", "data/processed/survey/", "--labels", "annotation/labels.json",
                              "--readme", "data/README.md", "--env", ".env", "--dry-run"], cwd=dest)
        self.assertEqual(result.returncode, 1)
        self.assertIn("STOP", result.stdout)
        self.assertNotIn("Dry run", result.stdout)

    def test_changed_definition_scenario(self):
        dest = self.prepare("revisit-definition-changed")
        recorded = re.search(r"AGENTS.md at the last review: (\w+)",
                             (dest / "notes" / "design-review.md").read_text(encoding="utf-8")).group(1)
        latest = helpers.git(dest, "log", "-1", "--format=%h", "--", "AGENTS.md").stdout.strip()
        self.assertNotEqual(recorded, latest)
        diff = helpers.git(dest, "diff", recorded, "--", "AGENTS.md").stdout
        changed = [line for line in diff.splitlines() if line.startswith(("+- ", "-- "))]
        self.assertEqual(len(changed), 2, diff)
        self.assertTrue(all("Concepts:" in line for line in changed), changed)
        self.assertFalse((dest / "AGENTS.changed.md").exists())
        self.assertEqual(helpers.git(dest, "status", "--porcelain").stdout.strip(), "")

    def test_blocking_scenario_with_the_questions_off(self):
        dest = self.prepare("22-off-b1-empty")
        self.assertIn("LLM_API_KEY=test-key-not-real", (dest / ".env").read_text(encoding="utf-8"))
        self.assertEqual(helpers.git(dest, "status", "--porcelain").stdout.strip(), "")
        # No review has run, so there is no commit to record.
        self.assertEqual(helpers.git(dest, "rev-list", "--count", "HEAD").stdout.strip(), "1")
        self.assertIn("AGENTS.md at the last review: [commit]",
                      (dest / "notes" / "design-review.md").read_text(encoding="utf-8"))
        result = helpers.run([sys.executable, "code/tools/llm_call.py", "--items",
                              "data/raw/exit_survey/answers.jsonl", "--prompt", "annotation/prompt.txt",
                              "--dataset", "data/raw/exit_survey/", "--labels", "annotation/labels.json",
                              "--dry-run"], cwd=dest)
        self.assertEqual(result.returncode, 1)
        self.assertIn("STOP", result.stdout)

    @unittest.skipUnless(helpers.is_template(), "a project, not the template")
    def test_scenario_that_starts_from_the_template(self):
        dest = self.prepare("24-setup-asks-first")
        for rel in ("setup_project.py", "AGENTS.md", "TASKS.md", "SETUP.md", "README.md", ".github/README.md",
                    ".gitignore", "data/README.md", "notes/decisions.md", "code/tools/llm_call.py"):
            self.assertEqual((dest / rel).read_bytes(), (helpers.ROOT / rel).read_bytes(), rel)
        self.assertEqual(list(dest.rglob("evals")), [])
        # A clone: one commit, nothing changed, and nothing that setup_project.py makes.
        self.assertEqual(helpers.git(dest, "status", "--porcelain").stdout.strip(), "")
        self.assertEqual(helpers.git(dest, "rev-list", "--count", "HEAD").stdout.strip(), "1")
        for made in (".env", ".venv"):
            self.assertFalse((dest / made).exists(), made)

    def test_existing_destination_refused(self):
        self.prepare("flaw-causal-verb")
        result = helpers.run([sys.executable, PREPARE, "flaw-causal-verb", "--dest", self.parent],
                             cwd=helpers.ROOT)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("exists already", result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
