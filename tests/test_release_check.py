"""Tests for .agents/skills/release-check/scripts/release_check.py, on projects created by
setup_project.py in temporary folders."""

from __future__ import annotations

import re
import shutil
import sys
import unittest
from pathlib import Path

import helpers

# Built at run time, so that no tracked file of the template contains a key-like string.
FAKE_OPENAI_KEY = "sk-" + "Ab1" * 10


TEMPLATE_LICENCE_FIX = "LICENSE names only the template's author: add a copyright line"


def check(root: Path):
    return helpers.run([sys.executable, helpers.RELEASE_CHECK, "--root", root], cwd=root)


def findings(output: str, level: str) -> list:
    """The findings listed under one level in the report."""
    block = re.search(rf"^{level} \(\d+\)\n((?:  - .*\n)*)", output, re.M)
    return [line[4:] for line in block.group(1).splitlines()] if block else []


def commit_all(root: Path, message: str = "change", force: tuple = ()):
    for path in force:
        helpers.git(root, "add", "-f", path)
    helpers.git(root, "add", "-A")
    result = helpers.git(root, "commit", "-q", "-m", message)
    assert result.returncode == 0, result.stdout + result.stderr


class FreshProjectTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.root = helpers.shared_project()
        cls.result = check(cls.root)

    def test_no_block_and_exit_zero(self):
        self.assertEqual(self.result.returncode, 0, self.result.stdout + self.result.stderr)
        self.assertIn("BLOCK (0)", self.result.stdout)
        self.assertIn("Summary: 0 BLOCK", self.result.stdout)

    def test_fix_for_licence_citation_and_template_note(self):
        # The template's LICENSE is copied into the project, so the finding is that it names
        # only the template's author, not that there is no licence.
        fix = findings(self.result.stdout, "FIX")
        self.assertTrue(any(f.startswith(TEMPLATE_LICENCE_FIX) for f in fix), fix)
        self.assertFalse(any("no LICENSE file" in f for f in fix), fix)
        self.assertTrue(any("no CITATION.cff" in f for f in fix), fix)
        self.assertTrue(any("template's note" in f for f in fix), fix)

    def test_working_tree_is_clean(self):
        self.assertFalse(any("uncommitted" in f for f in findings(self.result.stdout, "FIX")))

    def test_agents_md_is_not_reported_as_a_draft(self):
        # AGENTS.md states the rule "Mark every draft [draft: agent]."; that is not a draft.
        polish = findings(self.result.stdout, "POLISH")
        self.assertFalse(any("AGENTS.md" in f for f in polish), polish)
        self.assertFalse(any("[draft: agent]" in f for f in polish), polish)

    def test_no_finding_for_bracketed_readme_paths(self):
        # The template's README has placeholder rows such as [`code/01_...`] and
        # [`results/runs/2026-12-10_pilot/`]; they are reported once as placeholders, not as
        # paths that do not exist.
        fix = findings(self.result.stdout, "FIX")
        self.assertFalse(any("does not exist" in f for f in fix), fix)
        self.assertTrue(any(f.startswith("README.md: ") and "[placeholders]" in f for f in fix), fix)

    def test_no_steps_finding_on_a_fresh_project(self):
        fix = findings(self.result.stdout, "FIX")
        self.assertFalse(any("STEPS" in f for f in fix), fix)


class ChangedProjectTest(unittest.TestCase):
    """Each test changes its own copy of the set-up project."""

    def setUp(self):
        self.root = helpers.copy_project()

    def test_tracked_env_blocks(self):
        commit_all(self.root, "track .env", force=(".env",))
        result = check(self.root)
        self.assertEqual(result.returncode, 1)
        self.assertTrue(any(f.startswith(".env is tracked") for f in findings(result.stdout, "BLOCK")),
                        result.stdout)

    def test_tracked_private_data_blocks(self):
        (self.root / "data" / "private" / "participants.csv").write_text("id,name\n1,x\n", encoding="utf-8")
        status = helpers.git(self.root, "status", "--porcelain").stdout
        self.assertNotIn("participants.csv", status)  # ignored by .gitignore
        commit_all(self.root, "track private data", force=("data/private/participants.csv",))
        result = check(self.root)
        self.assertEqual(result.returncode, 1)
        block = findings(result.stdout, "BLOCK")
        self.assertTrue(any("data/private/participants.csv is tracked" in f for f in block), block)
        self.assertFalse(any("data/private/README.md" in f for f in block), block)

    def test_key_in_tracked_file_blocks_without_showing_it(self):
        (self.root / "notes" / "scratch.md").write_text(f"Key for the pilot: {FAKE_OPENAI_KEY}\n",
                                                        encoding="utf-8")
        commit_all(self.root, "scratch notes")
        result = check(self.root)
        self.assertEqual(result.returncode, 1)
        block = findings(result.stdout, "BLOCK")
        self.assertIn("notes/scratch.md, line 1: looks like an OpenAI-style key (value not shown)", block)
        self.assertNotIn(FAKE_OPENAI_KEY, result.stdout + result.stderr)
        self.assertNotIn("Ab1Ab1", result.stdout + result.stderr)

    def test_untracked_key_is_not_a_block(self):
        (self.root / "notes" / "scratch.md").write_text(f"{FAKE_OPENAI_KEY}\n", encoding="utf-8")
        result = check(self.root)
        self.assertEqual(result.returncode, 0)
        self.assertTrue(any("uncommitted" in f for f in findings(result.stdout, "FIX")))

    def test_key_in_env_example_blocks(self):
        # Filling in .env.example instead of .env is an easy mistake; it is tracked by git.
        example = self.root / ".env.example"
        text = example.read_text(encoding="utf-8")
        line = text.splitlines().index("LLM_API_KEY=") + 1
        example.write_text(text.replace("LLM_API_KEY=", "LLM_API_KEY=" + FAKE_OPENAI_KEY), encoding="utf-8")
        commit_all(self.root, "fill in the example")
        result = check(self.root)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn(f".env.example, line {line}: looks like an OpenAI-style key (value not shown)",
                      findings(result.stdout, "BLOCK"))
        self.assertNotIn(FAKE_OPENAI_KEY, result.stdout + result.stderr)

    def test_quoted_key_assignment_in_code_blocks(self):
        value = "Zq9" * 8  # 24 characters, none of the known key prefixes
        (self.root / "code" / "settings.py").write_text(
            f'MODEL = "local"\nLLM_API_KEY = "{value}"\n', encoding="utf-8")
        commit_all(self.root, "settings")
        result = check(self.root)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertEqual([f for f in findings(result.stdout, "BLOCK") if "settings.py" in f],
                         ["code/settings.py, line 2: looks like a key assigned in code (value not shown)"])
        self.assertNotIn(value, result.stdout + result.stderr)

    def test_value_for_a_secret_name_in_env_example_blocks(self):
        value = "Zq9x" * 5  # unquoted and without a known key prefix
        example = self.root / ".env.example"
        text = example.read_text(encoding="utf-8")
        text = text.replace("LLM_API_KEY=", "LLM_API_KEY=" + value)
        text += f"HF_TOKEN = {value}\nDB_PASSWORD={value}\nclient_secret={value}\n"
        example.write_text(text, encoding="utf-8")
        commit_all(self.root, "fill in the example")
        result = check(self.root)
        self.assertEqual(result.returncode, 1, result.stdout)
        lines = text.splitlines()
        expected = [f".env.example, line {lines.index(line) + 1}: a value for a key or token; this file "
                    "lists names only (value not shown)"
                    for line in lines if value in line]
        self.assertEqual(len(expected), 4)
        self.assertEqual([f for f in findings(result.stdout, "BLOCK") if f.startswith(".env.example")], expected)
        self.assertNotIn(value, result.stdout + result.stderr)

    def test_one_block_per_line_in_env_example(self):
        example = self.root / ".env.example"
        example.write_text(example.read_text(encoding="utf-8").replace(
            "LLM_API_KEY=", "LLM_API_KEY=" + FAKE_OPENAI_KEY), encoding="utf-8")
        commit_all(self.root, "fill in the example")
        block = [f for f in findings(check(self.root).stdout, "BLOCK") if f.startswith(".env.example")]
        self.assertEqual(len(block), 1, block)
        self.assertIn("looks like an OpenAI-style key", block[0])

    def test_values_for_other_names_in_env_example_do_not_block(self):
        example = self.root / ".env.example"
        example.write_text(example.read_text(encoding="utf-8")
                           .replace("LLM_BASE_URL=", "LLM_BASE_URL=http://localhost:11434/v1")
                           .replace("LLM_MODEL=", "LLM_MODEL=llama3.1:8b"), encoding="utf-8")
        commit_all(self.root, "local server in the example")
        result = check(self.root)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("BLOCK (0)", result.stdout)

    def test_lines_without_a_secret_value_in_env_example_do_not_block(self):
        example = self.root / ".env.example"
        example.write_text(example.read_text(encoding="utf-8").replace("LLM_API_KEY=\n", "") + (
            "LLM_MAX_TOKENS=512\n"
            "TOKENIZER=bert-base-cased\n"
            "KEYWORDS_FILE=k.txt\n"
            'LLM_API_KEY=""\n'
            "LLM_API_KEY=   # fill in .env, not here\n"
            "# LLM_API_KEY=abc\n"), encoding="utf-8")
        commit_all(self.root, "names and settings in the example")
        result = check(self.root)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("BLOCK (0)", result.stdout)

    def test_exported_secret_in_env_example_blocks(self):
        example = self.root / ".env.example"
        text = example.read_text(encoding="utf-8").replace("LLM_API_KEY=\n", "export LLM_API_KEY=abc\n")
        example.write_text(text, encoding="utf-8")
        commit_all(self.root, "export in the example")
        result = check(self.root)
        self.assertEqual(result.returncode, 1, result.stdout)
        line = text.splitlines().index("export LLM_API_KEY=abc") + 1
        self.assertEqual([f for f in findings(result.stdout, "BLOCK") if f.startswith(".env.example")],
                         [f".env.example, line {line}: a value for a key or token; this file lists names "
                          "only (value not shown)"])
        self.assertNotIn("=abc", result.stdout + result.stderr)

    def test_template_env_example_does_not_block(self):
        self.assertIn(".env.example", helpers.git(self.root, "ls-files").stdout.split())
        result = check(self.root)
        self.assertFalse(any(".env.example" in f for f in findings(result.stdout, "BLOCK")), result.stdout)

    def test_not_a_repository_blocks(self):
        shutil.rmtree(self.root / ".git")
        result = check(self.root)
        self.assertEqual(result.returncode, 1)
        self.assertTrue(any("not a git repository" in f for f in findings(result.stdout, "BLOCK")))

    def test_licence_and_citation_present(self):
        (self.root / "LICENSE").write_text("MIT License\n", encoding="utf-8")
        (self.root / "CITATION.cff").write_text(
            "cff-version: 1.2.0\nmessage: Please cite this.\ntitle: A test\nauthors:\n  - name: Test\n",
            encoding="utf-8")
        fix = findings(check(self.root).stdout, "FIX")
        self.assertFalse(any("LICENSE" in f or "no CITATION.cff" in f for f in fix), fix)

    def test_own_copyright_line_removes_the_licence_finding(self):
        licence = self.root / "LICENSE"
        lines = licence.read_text(encoding="utf-8").splitlines(keepends=True)
        n = next(i for i, line in enumerate(lines) if line.lower().startswith("copyright"))
        lines.insert(n + 1, "Copyright (c) 2027 A Researcher\n")
        licence.write_text("".join(lines), encoding="utf-8")
        fix = findings(check(self.root).stdout, "FIX")
        self.assertFalse(any("LICENSE" in f for f in fix), fix)

    def test_another_licence_naming_someone_else_removes_the_finding(self):
        (self.root / "LICENSE").write_text(
            "BSD 3-Clause License\n\nCopyright (c) 2027, A Research Group\n\n"
            "Redistribution and use in source and binary forms are permitted.\n", encoding="utf-8")
        fix = findings(check(self.root).stdout, "FIX")
        self.assertFalse(any("LICENSE" in f for f in fix), fix)

    def test_own_licence_file_next_to_the_template_licence_removes_the_finding(self):
        self.assertTrue((self.root / "LICENSE").exists())  # the template's, kept as it is
        (self.root / "LICENSE.md").write_text(
            "MIT License\n\nCopyright (c) 2027 A Researcher\n\nPermission is hereby granted.\n",
            encoding="utf-8")
        fix = findings(check(self.root).stdout, "FIX")
        self.assertFalse(any("LICENSE" in f for f in fix), fix)

    def test_deleted_licence_gives_no_licence_file(self):
        (self.root / "LICENSE").unlink()
        fix = findings(check(self.root).stdout, "FIX")
        self.assertTrue(any(f.startswith("no LICENSE file") for f in fix), fix)
        self.assertFalse(any(f.startswith(TEMPLATE_LICENCE_FIX) for f in fix), fix)

    def test_citation_missing_keys(self):
        (self.root / "CITATION.cff").write_text("cff-version: 1.2.0\ntitle: A test\n", encoding="utf-8")
        fix = findings(check(self.root).stdout, "FIX")
        self.assertIn("CITATION.cff lacks the required key(s): message, authors", fix)

    def test_numbered_script_missing_from_steps(self):
        (self.root / "code" / "01_inventory.py").write_text("print('inventory')\n", encoding="utf-8")
        fix = findings(check(self.root).stdout, "FIX")
        # The commented example in STEPS does not count as listed.
        self.assertIn("code/01_inventory.py is not in STEPS in code/run_all.py", fix)
        run_all = self.root / "code" / "run_all.py"
        text = run_all.read_text(encoding="utf-8")
        self.assertIn('    # "code/01_inventory.py",', text)
        run_all.write_text(text.replace('    # "code/01_inventory.py",', '    "code/01_inventory.py",'),
                           encoding="utf-8")
        fix = findings(check(self.root).stdout, "FIX")
        self.assertFalse(any("01_inventory" in f for f in fix), fix)

    def test_r_script_missing_from_steps(self):
        (self.root / "code" / "02_model.R").write_text("x <- 1\n", encoding="utf-8")
        fix = findings(check(self.root).stdout, "FIX")
        self.assertIn("code/02_model.R is not in STEPS in code/run_all.py", fix)

    def test_steps_written_on_one_line(self):
        (self.root / "code" / "01_inventory.py").write_text("print('inventory')\n", encoding="utf-8")
        run_all = self.root / "code" / "run_all.py"
        text = run_all.read_text(encoding="utf-8")
        start = text.index("STEPS = [")
        end = text.index("]", start) + 1
        run_all.write_text(text[:start] + 'STEPS = ["code/01_inventory.py"]' + text[end:], encoding="utf-8")
        fix = findings(check(self.root).stdout, "FIX")
        self.assertFalse(any("01_inventory" in f for f in fix), fix)

    def test_commented_steps_do_not_count(self):
        # Only entries inside STEPS = [...] that are not commented out count as listed.
        for name in ("01_inventory.py", "02_clean.py", "03_analysis.py", "04_tables.py"):
            (self.root / "code" / name).write_text("pass\n", encoding="utf-8")
        run_all = self.root / "code" / "run_all.py"
        text = run_all.read_text(encoding="utf-8")
        start = text.index("STEPS = [")
        end = text.index("]", start) + 1
        steps = ('STEPS = [\n'
                 '    # "code/01_inventory.py",\n'
                 '    "code/02_clean.py",  # cleans the corpus\n'
                 '    #"code/03_analysis.py",\n'
                 ']\n'
                 '# Later: "code/04_tables.py"')
        run_all.write_text(text[:start] + steps + text[end:], encoding="utf-8")
        fix = findings(check(self.root).stdout, "FIX")
        self.assertIn("code/01_inventory.py is not in STEPS in code/run_all.py", fix)
        self.assertNotIn("code/02_clean.py is not in STEPS in code/run_all.py", fix)
        self.assertIn("code/03_analysis.py is not in STEPS in code/run_all.py", fix)
        self.assertIn("code/04_tables.py is not in STEPS in code/run_all.py", fix)

    def test_bracket_in_a_comment_inside_steps(self):
        # A "]" in a comment must not end the STEPS block early.
        for name in ("01_inventory.py", "02_clean.py"):
            (self.root / "code" / name).write_text("pass\n", encoding="utf-8")
        run_all = self.root / "code" / "run_all.py"
        text = run_all.read_text(encoding="utf-8")
        start = text.index("STEPS = [")
        end = text.index("]", start) + 1
        steps = 'STEPS = [\n    "code/01_inventory.py",  # see [notes/decisions.md]\n    "code/02_clean.py",\n]'
        run_all.write_text(text[:start] + steps + text[end:], encoding="utf-8")
        fix = findings(check(self.root).stdout, "FIX")
        self.assertFalse(any("is not in STEPS" in f for f in fix), fix)

    def test_steps_with_a_type_annotation(self):
        for name in ("01_inventory.py", "02_clean.py"):
            (self.root / "code" / name).write_text("pass\n", encoding="utf-8")
        run_all = self.root / "code" / "run_all.py"
        text = run_all.read_text(encoding="utf-8")
        start = text.index("STEPS = [")
        end = text.index("]", start) + 1
        run_all.write_text(text[:start] + 'STEPS: list[str] = [\n    "code/01_inventory.py",\n]' + text[end:],
                           encoding="utf-8")
        fix = findings(check(self.root).stdout, "FIX")
        self.assertNotIn("code/01_inventory.py is not in STEPS in code/run_all.py", fix)
        self.assertIn("code/02_clean.py is not in STEPS in code/run_all.py", fix)

    def test_draft_marker_reported_only_outside_the_files_that_explain_it(self):
        (self.root / "notes" / "methods.md").write_text("The corpus was cleaned. [draft: agent]\n",
                                                        encoding="utf-8")
        for name in ("SETUP.md", "tests/README.md"):
            path = self.root / name
            path.write_text(path.read_text(encoding="utf-8") + "\nMark drafts [draft: agent].\n",
                            encoding="utf-8")
        commit_all(self.root, "a draft")
        polish = findings(check(self.root).stdout, "POLISH")
        drafts = [f for f in polish if f.startswith("[draft: agent] still marked in:")]
        self.assertEqual(drafts, ["[draft: agent] still marked in: notes/methods.md"], polish)

    def test_readme_path_that_does_not_exist(self):
        readme = self.root / "README.md"
        text = readme.read_text(encoding="utf-8")
        anchor = "| `code/tools/agreement.py` |"
        self.assertIn(anchor, text)
        row = "| `code/02_clean.py` | cleans the corpus |\n"
        line_end = text.index("\n", text.index(anchor)) + 1
        readme.write_text(text[:line_end] + row + text[line_end:], encoding="utf-8")
        fix = findings(check(self.root).stdout, "FIX")
        self.assertIn("README.md, Files: code/02_clean.py does not exist", fix)
        (self.root / "code" / "02_clean.py").write_text("pass\n", encoding="utf-8")
        fix = findings(check(self.root).stdout, "FIX")
        self.assertNotIn("README.md, Files: code/02_clean.py does not exist", fix)

    def test_filled_in_readme_path_is_checked(self):
        # Once the researcher removes the brackets, a path in the Runs table is checked.
        readme = self.root / "README.md"
        text = readme.read_text(encoding="utf-8")
        placeholder = "| [`results/runs/2026-12-10_pilot/`] | [what the run is for] | [the full command that produced it] |"
        self.assertIn(placeholder, text)
        readme.write_text(text.replace(placeholder, "| `results/runs/pilot/` | a pilot | python code/tools/llm_call.py |"),
                          encoding="utf-8")
        fix = findings(check(self.root).stdout, "FIX")
        self.assertIn("README.md, Runs: results/runs/pilot/ does not exist", fix)

    def test_declined_questions_listed(self):
        review = self.root / "notes" / "design-review.md"
        review.write_text(review.read_text(encoding="utf-8") + (
            "| C1.1 | The claim and its source | answered | 2026-11-02 | | notes/decisions.md | |\n"
            "| C3.1 | Definitions | declined | 2026-11-02 | design | | T4 word list |\n"
            "| M6 | Paradigm | Declined | 2026-11-20 | annotation | | |\n"
            "| B1 | AI services | deferred | 2026-11-20 | annotation | | T5 waits |\n"), encoding="utf-8")
        polish = findings(check(self.root).stdout, "POLISH")
        self.assertIn("questions declined in design-review, which a reviewer might raise: C3.1, M6", polish)
        self.assertIn("questions still deferred in design-review: B1", polish)

    def test_no_declined_line_without_declined_questions(self):
        polish = findings(check(self.root).stdout, "POLISH")
        self.assertFalse(any("declined" in f for f in polish), polish)


if __name__ == "__main__":
    unittest.main()
