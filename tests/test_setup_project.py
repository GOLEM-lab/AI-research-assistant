"""Tests for setup_project.py. Every project is created in a temporary folder under /tmp:
the template may sit in a cloud-synced folder, which the script refuses on purpose."""

from __future__ import annotations

import contextlib
import io
import re
import sys
import unittest
from pathlib import Path

import helpers

SETUP_MODULE = helpers.load_module("setup_project_under_test", helpers.SETUP)
FIRST_COMMIT = "T0: start of research workspace"
IGNORED = frozenset({"__pycache__", ".DS_Store"})
NOT_COPIED = frozenset({"evals"})  # folders that setup_project.py leaves out of .claude/skills/


def tree(root: Path, skip: frozenset = frozenset()) -> dict:
    """{relative path: bytes} for every file under root, leaving out paths with a part in
    IGNORED or in skip."""
    files = {}
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if (IGNORED | skip) & set(rel.parts) or not path.is_file():
            continue
        files[rel.as_posix()] = path.read_bytes()
    return files


def venv_python(root: Path) -> Path:
    if sys.platform.startswith("win"):
        return root / ".venv" / "Scripts" / "python.exe"
    return root / ".venv" / "bin" / "python"


def commit_count(root: Path) -> int:
    return int(helpers.git(root, "rev-list", "--count", "HEAD").stdout.strip())


class FreshSetupTest(unittest.TestCase):
    """The project set up once by helpers.shared_project(); read only."""

    @classmethod
    def setUpClass(cls):
        cls.root = helpers.shared_project()
        cls.output = helpers.shared_project_output()

    def test_reports_each_step(self):
        for line in ("template copied to", "git repository created (branch main)",
                     "git name and email stored", ".env created from .env.example", ".venv created",
                     "first commit:"):
            self.assertIn(line, self.output)

    def test_branch_main_with_one_commit(self):
        self.assertEqual(helpers.git(self.root, "symbolic-ref", "--short", "HEAD").stdout.strip(), "main")
        self.assertEqual(commit_count(self.root), 1)
        self.assertEqual(helpers.git(self.root, "log", "-1", "--format=%s").stdout.strip(), FIRST_COMMIT)

    def test_identity_stored_in_the_project(self):
        self.assertEqual(helpers.git(self.root, "config", "--local", "user.name").stdout.strip(), "Test Person")
        self.assertEqual(helpers.git(self.root, "config", "--local", "user.email").stdout.strip(),
                         "test.person@example.invalid")

    def test_claude_skills_are_an_exact_copy_without_evals(self):
        source = tree(self.root / ".agents" / "skills", skip=NOT_COPIED)
        copy = tree(self.root / ".claude" / "skills")
        self.assertTrue(source)
        self.assertEqual(sorted(source), sorted(copy))
        for name in source:
            self.assertEqual(source[name], copy[name], name)
        # The copy is committed with everything else.
        tracked = helpers.git(self.root, "ls-files", ".claude/skills").stdout.splitlines()
        self.assertEqual(len(tracked), len(copy))

    def test_evals_stay_in_agents_skills_only(self):
        # Test scenarios for a skill are for the people who change it, not for the agent.
        self.assertTrue((self.root / ".agents" / "skills" / "design-review" / "evals").is_dir())
        self.assertFalse((self.root / ".claude" / "skills" / "design-review" / "evals").exists())
        self.assertEqual([p for p in (self.root / ".claude" / "skills").rglob("evals")], [])
        tracked = helpers.git(self.root, "ls-files").stdout.splitlines()
        self.assertTrue(any(t.startswith(".agents/skills/design-review/evals/") for t in tracked))
        self.assertFalse(any("/evals/" in t for t in tracked if t.startswith(".claude/")))

    def test_licences_copied_and_in_the_first_commit(self):
        first = helpers.git(self.root, "rev-list", "--max-parents=0", "HEAD").stdout.split()
        self.assertEqual(len(first), 1)
        committed = helpers.git(self.root, "ls-tree", "-r", "--name-only", first[0]).stdout.splitlines()
        for name in ("LICENSE", "LICENSE-text.md"):
            self.assertIn(name, committed)
            self.assertEqual((self.root / name).read_bytes(), (helpers.ROOT / name).read_bytes(), name)

    def test_env_created_and_not_committed(self):
        env = self.root / ".env"
        self.assertTrue(env.is_file())
        self.assertEqual(env.read_bytes(), (self.root / ".env.example").read_bytes())
        self.assertEqual(helpers.git(self.root, "ls-files", ".env").stdout.strip(), "")
        self.assertEqual(helpers.git(self.root, "check-ignore", "-q", ".env").returncode, 0)
        self.assertIn(".env.example", helpers.git(self.root, "ls-files", ".env.example").stdout)

    def test_private_folder(self):
        tracked = helpers.git(self.root, "ls-files", "data/private").stdout.split()
        self.assertEqual(tracked, ["data/private/README.md"])
        for name in ("data/private/participants.csv", "data/private/sub/interviews.txt"):
            self.assertEqual(helpers.git(self.root, "check-ignore", "-q", name).returncode, 0, name)
        self.assertNotEqual(helpers.git(self.root, "check-ignore", "-q", "data/private/README.md").returncode, 0)

    def test_venv_created_and_not_committed(self):
        self.assertTrue(venv_python(self.root).exists())
        self.assertEqual(helpers.git(self.root, "ls-files", ".venv").stdout.strip(), "")

    def test_clean_working_tree(self):
        self.assertEqual(helpers.git(self.root, "status", "--porcelain").stdout.strip(), "")


class SecondRunTest(unittest.TestCase):

    def test_second_run_skips_what_is_done(self):
        root = helpers.copy_project(with_venv=True)
        head = helpers.git(root, "rev-parse", "HEAD").stdout.strip()
        result = helpers.run([sys.executable, root / "setup_project.py"], cwd=root, timeout=300)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for line in ("already a git repository of its own", "skills in .claude/skills/ match",
                     ".env already exists", ".venv already exists", "already committed"):
            self.assertIn(line, result.stdout)
        self.assertNotIn(".venv created", result.stdout)
        self.assertEqual(commit_count(root), 1)
        self.assertEqual(helpers.git(root, "rev-parse", "HEAD").stdout.strip(), head)
        self.assertEqual(helpers.git(root, "status", "--porcelain").stdout.strip(), "")


class SkillsOnlyTest(unittest.TestCase):

    def setUp(self):
        self.root = helpers.copy_project()

    def skills_only(self):
        result = helpers.run([sys.executable, self.root / "setup_project.py", "--skills-only"], cwd=self.root)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout

    def test_nothing_to_do(self):
        self.assertIn("skills in .claude/skills/ match .agents/skills/", self.skills_only())

    def test_evals_do_not_count_as_a_difference(self):
        evals = self.root / ".agents" / "skills" / "design-review" / "evals"
        self.assertTrue(evals.is_dir())
        (evals / "99-new-scenario.json").write_text("{}\n", encoding="utf-8")
        output = self.skills_only()
        self.assertIn("skills in .claude/skills/ match .agents/skills/", output)
        self.assertNotIn("skills copied", output)
        self.assertFalse((self.root / ".claude" / "skills" / "design-review" / "evals").exists())

    def test_old_evals_in_claude_skills_are_removed(self):
        # A copy made before evals/ was left out still holds one; it is replaced.
        old = self.root / ".claude" / "skills" / "design-review" / "evals"
        old.mkdir()
        (old / "01-old-scenario.json").write_text("{}\n", encoding="utf-8")
        output = self.skills_only()
        self.assertIn("skills copied to .claude/skills/ for Claude Code: design-review", output)
        self.assertFalse(old.exists())
        self.assertEqual(tree(self.root / ".agents" / "skills", skip=NOT_COPIED),
                         tree(self.root / ".claude" / "skills"))
        self.assertTrue((self.root / ".agents" / "skills" / "design-review" / "evals").is_dir())
        self.assertIn("skills in .claude/skills/ match .agents/skills/", self.skills_only())

    def test_refreshed_skill_is_copied_without_evals(self):
        skill = self.root / ".agents" / "skills" / "design-review" / "SKILL.md"
        skill.write_text(skill.read_text(encoding="utf-8") + "\nA line added in a test.\n", encoding="utf-8")
        output = self.skills_only()
        self.assertIn("skills copied to .claude/skills/ for Claude Code: design-review", output)
        copy = self.root / ".claude" / "skills" / "design-review"
        self.assertEqual(copy.joinpath("SKILL.md").read_bytes(), skill.read_bytes())
        self.assertFalse((copy / "evals").exists())
        self.assertEqual(tree(skill.parent, skip=NOT_COPIED), tree(copy))

    def test_changed_skill_is_refreshed(self):
        skill = self.root / ".agents" / "skills" / "explain" / "SKILL.md"
        skill.write_text(skill.read_text(encoding="utf-8") + "\nA line added in a test.\n", encoding="utf-8")
        (self.root / ".agents" / "skills" / "explain" / "notes.md").write_text("new file\n", encoding="utf-8")
        stale = self.root / ".claude" / "skills" / "figures" / "stale.md"
        stale.write_text("only in the copy\n", encoding="utf-8")
        output = self.skills_only()
        self.assertIn("skills copied to .claude/skills/ for Claude Code: explain, figures", output)
        self.assertEqual(tree(self.root / ".agents" / "skills", skip=NOT_COPIED),
                         tree(self.root / ".claude" / "skills"))
        self.assertFalse(stale.exists())

    def test_only_refreshes_skills(self):
        before = helpers.git(self.root, "rev-parse", "HEAD").stdout
        self.skills_only()
        self.assertFalse((self.root / ".venv").exists())  # the copy has none, and gets none
        self.assertEqual(helpers.git(self.root, "rev-parse", "HEAD").stdout, before)

    def test_skill_only_in_claude_folder_gives_note(self):
        extra = self.root / ".claude" / "skills" / "only-here"
        extra.mkdir()
        (extra / "SKILL.md").write_text("---\nname: only-here\n---\n", encoding="utf-8")
        output = self.skills_only()
        self.assertIn("NOTE  only in .claude/skills/, not in .agents/skills/: only-here", output)
        self.assertTrue(extra.exists())  # reported, not deleted


@unittest.skipUnless(helpers.is_template(), "a project, not the template: its AGENTS.md and TASKS.md are filled in")
class NoMethodQuestionsTest(unittest.TestCase):
    """--no-method-questions. One project is set up with the option; the other tests use copies of
    the shared project, or call turn_questions_off() on two files."""

    OPTION = "--no-method-questions"
    FILES = ("AGENTS.md", "TASKS.md")
    NOTE = "NOTE  AGENTS.md and TASKS.md have changes that are not committed"

    @classmethod
    def setUpClass(cls):
        cls.template = {name: (helpers.ROOT / name).read_text(encoding="utf-8") for name in cls.FILES}
        cls.t1, cls.t2 = (next(line for line in cls.template["TASKS.md"].splitlines()
                               if line.startswith(f"- [ ] {task} ")) for task in ("T1", "T2"))
        template_files = sorted(p.name for p in helpers.ROOT.iterdir())
        cls.root = helpers.make_tmpdir("setup-no-questions-") / "project"
        result = helpers.run([sys.executable, helpers.SETUP, cls.root, cls.OPTION, "--name", "Test Person",
                              "--email", "test.person@example.invalid"], cwd=cls.root.parent, timeout=300)
        if result.returncode != 0:
            raise RuntimeError(f"setup_project.py failed:\n{result.stdout}\n{result.stderr}")
        cls.output = result.stdout
        cls.template_unchanged = (template_files == sorted(p.name for p in helpers.ROOT.iterdir())
                                  and cls.read(helpers.ROOT) == cls.template)

    @classmethod
    def read(cls, root: Path) -> dict:
        return {name: (root / name).read_text(encoding="utf-8") for name in cls.FILES}

    def run_in(self, root: Path, *args):
        return helpers.run([sys.executable, root / "setup_project.py", *args], cwd=root, timeout=300)

    def off(self, text: str) -> str:
        """The template's AGENTS.md with the setting "off" and nothing else changed."""
        on = "| Questions about method | at each stage | at each stage / only when I ask / off |\n"
        self.assertEqual(text.count(on), 1)
        return text.replace(on, "| Questions about method | off | at each stage / only when I ask / off |\n")

    def short(self, text: str) -> str:
        """The template's TASKS.md with the short T1 and without T2, and nothing else changed."""
        return text.replace(self.t1, SETUP_MODULE.T1_WITHOUT_QUESTIONS).replace(self.t2 + "\n", "")

    def turn_off(self, tasks: str | None) -> tuple:
        """(TASKS.md afterwards, what was printed) for a folder with this TASKS.md, or without one."""
        root = helpers.make_tmpdir("setup-tasks-")
        (root / "AGENTS.md").write_text(self.template["AGENTS.md"], encoding="utf-8")
        if tasks is not None:
            (root / "TASKS.md").write_text(tasks, encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()) as output:
            SETUP_MODULE.turn_questions_off(root)
        self.assertEqual((root / "AGENTS.md").read_text(encoding="utf-8"), self.off(self.template["AGENTS.md"]))
        after = (root / "TASKS.md").read_text(encoding="utf-8") if (root / "TASKS.md").exists() else None
        return after, output.getvalue()

    def test_the_script_has_the_tasks_word_for_word(self):
        # A task that is reworded in TASKS.md, but not in setup_project.py, would stay as it is.
        self.assertEqual(SETUP_MODULE.T1_WITH_QUESTIONS, self.t1)
        self.assertEqual(SETUP_MODULE.T2_REVIEW, self.t2)
        self.assertEqual(len(SETUP_MODULE.QUESTIONS_ROW.findall(self.template["AGENTS.md"])), 1)
        self.assertEqual(SETUP_MODULE.questions_setting(helpers.ROOT), "at each stage")

    def test_only_the_setting_changes_in_agents_md(self):
        self.assertEqual(self.read(self.root)["AGENTS.md"], self.off(self.template["AGENTS.md"]))

    def test_t1_is_shorter_and_t2_is_gone(self):
        tasks = self.read(self.root)["TASKS.md"]
        self.assertEqual(tasks, self.short(self.template["TASKS.md"]))
        self.assertEqual(re.findall(r"(?m)^- \[.\] (T\d+)", tasks), ["T1", "T3", "T4", "T5", "T0"])
        self.assertIn('"Research question" (or the aim of the project) and "Data"', tasks)
        self.assertNotIn("design-review, conceptual steps", tasks)

    def test_the_template_itself_is_unchanged(self):
        self.assertTrue(self.template_unchanged)

    def test_the_first_commit_has_the_changes(self):
        self.assertEqual(commit_count(self.root), 1)
        for name, text in self.read(self.root).items():
            self.assertEqual(helpers.git(self.root, "show", f"HEAD:{name}").stdout, text, name)
        self.assertEqual(helpers.git(self.root, "status", "--porcelain").stdout.strip(), "")
        self.assertNotIn(self.NOTE, self.output)

    def test_without_the_option_nothing_changes(self):
        self.assertEqual(self.read(helpers.shared_project()), self.template)

    def test_what_the_script_says_is_next(self):
        self.assertIn('"Questions about method" set to "off" in AGENTS.md', self.output)
        self.assertIn("Questions about method: off.", self.output)
        self.assertIn("Next: do task T1 in TASKS.md yourself", self.output)
        with_questions = helpers.shared_project_output()
        self.assertNotIn("Questions about method", with_questions)
        self.assertIn("Next: fill in Project choices and the research design in AGENTS.md", with_questions)

    def test_second_run_changes_nothing(self):
        head = helpers.git(self.root, "rev-parse", "HEAD").stdout
        result = self.run_in(self.root, self.OPTION)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('"Questions about method" is already "off"', result.stdout)
        self.assertNotIn("TASKS.md: ", result.stdout)
        self.assertNotIn(self.NOTE, result.stdout)
        self.assertEqual(helpers.git(self.root, "rev-parse", "HEAD").stdout, head)
        self.assertEqual(helpers.git(self.root, "status", "--porcelain").stdout.strip(), "")

    def test_project_that_is_already_committed(self):
        # Somebody who cloned the template: the changes are made, and left for them to commit.
        root = helpers.copy_project(with_venv=True)
        head = helpers.git(root, "rev-parse", "HEAD").stdout
        result = self.run_in(root, self.OPTION)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.read(root), {"AGENTS.md": self.off(self.template["AGENTS.md"]),
                                           "TASKS.md": self.short(self.template["TASKS.md"])})
        self.assertEqual(helpers.git(root, "rev-parse", "HEAD").stdout, head)
        self.assertEqual(helpers.git(root, "status", "--porcelain").stdout.splitlines(),
                         [" M AGENTS.md", " M TASKS.md"])
        self.assertIn(self.NOTE, result.stdout)

    def test_changed_tasks_are_left_alone(self):
        tasks = self.template["TASKS.md"]
        done = tasks.replace(self.t1 + "\n" + self.t2 + "\n", "").replace(
            "## Done\n\n", f"## Done\n\n{self.t1}\n{self.t2}\n".replace("[ ]", "[x]"))
        reworded = tasks.replace(self.t1, "- [ ] T1 [design] [me] Write the design with Anna. Accept: she agrees.") \
                        .replace(self.t2, "- [ ] T2 [design] [agent] Ask me about the claim only.")
        for what, text in (("ticked off", done), ("reworded", reworded)):
            with self.subTest(what):
                self.assertNotEqual(text, tasks)
                after, output = self.turn_off(text)
                self.assertEqual(after, text)
                self.assertNotIn("TASKS.md", output)

    def test_one_changed_task_does_not_protect_the_other(self):
        ticked = self.template["TASKS.md"].replace(self.t1, self.t1.replace("[ ]", "[x]"))
        after, output = self.turn_off(ticked)
        self.assertEqual(after, ticked.replace(self.t2 + "\n", ""))
        self.assertNotIn("T1 no longer", output)
        self.assertIn("T2, the review of the research design, removed", output)

    def test_tasks_changed_after_their_first_words_are_left_alone(self):
        text = self.template["TASKS.md"].replace(self.t1, self.t1 + " Discuss with Anna on Friday.") \
                                        .replace(self.t2, self.t2 + " Start with the claim.")
        after, output = self.turn_off(text)
        self.assertEqual(after, text)
        self.assertNotIn("TASKS.md", output)

    def test_crlf_line_endings_survive(self):
        # As git on Windows may write the files: only the changed lines may differ, not every line.
        root = helpers.copy_project(with_venv=True)
        for name, text in self.template.items():
            (root / name).write_bytes(text.replace("\n", "\r\n").encode("utf-8"))
        result = self.run_in(root, self.OPTION)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for name, text in (("AGENTS.md", self.off(self.template["AGENTS.md"])),
                           ("TASKS.md", self.short(self.template["TASKS.md"]))):
            self.assertEqual((root / name).read_bytes(), text.replace("\n", "\r\n").encode("utf-8"), name)

    def test_folder_without_tasks_md(self):
        after, output = self.turn_off(None)
        self.assertIsNone(after)
        self.assertNotIn("TASKS.md", output)

    def test_missing_row_stops_before_anything_is_created(self):
        root = helpers.copy_project()  # without .venv: the script would have to make one
        agents = root / "AGENTS.md"
        agents.write_text("".join(line for line in agents.read_text(encoding="utf-8").splitlines(keepends=True)
                                  if not line.startswith("| Questions about method |")), encoding="utf-8")
        before = tree(root, skip=frozenset({".git"}))
        dest = root.parent / "new"
        for args in ((dest, "--name", "Test Person", "--email", "t@example.invalid"), ()):
            with self.subTest(destination=bool(args)):
                result = self.run_in(root, *args, self.OPTION)
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn('STOP: AGENTS.md has no row "Questions about method"', result.stdout)
                self.assertFalse(dest.exists())
                self.assertFalse((root / ".venv").exists())
                self.assertEqual(tree(root, skip=frozenset({".git"})), before)

    def test_with_skills_only_stops_and_changes_nothing(self):
        root = helpers.copy_project()
        # A skill whose copy is out of date, which --skills-only alone would refresh.
        skill = root / ".agents" / "skills" / "explain" / "SKILL.md"
        skill.write_text(skill.read_text(encoding="utf-8") + "\nA line added in a test.\n", encoding="utf-8")
        before = tree(root, skip=frozenset({".git"}))
        result = self.run_in(root, "--skills-only", self.OPTION)
        self.assertEqual(result.returncode, 1)
        self.assertIn("STOP: --skills-only", result.stdout)
        self.assertEqual(tree(root, skip=frozenset({".git"})), before)


class RefusalTest(unittest.TestCase):

    def setUp(self):
        self.base = helpers.make_tmpdir("setup-refusal-")

    def setup(self, *args, cwd=None):
        return helpers.run([sys.executable, helpers.SETUP, *args], cwd=cwd or self.base, timeout=300)

    def test_synced_folders_refused(self):
        for marker in ("Dropbox", "CloudStorage", "OneDrive", "Google Drive"):
            with self.subTest(marker=marker):
                (self.base / marker).mkdir()
                dest = self.base / marker / "project"
                result = self.setup(dest, "--name", "Test Person", "--email", "t@example.invalid")
                self.assertEqual(result.returncode, 1)
                self.assertIn("cloud-synced", result.stdout)
                self.assertIn("--allow-synced", result.stdout)
                self.assertFalse(dest.exists())

    def test_allow_synced(self):
        (self.base / "Dropbox").mkdir()
        dest = self.base / "Dropbox" / "project"
        result = self.setup(dest, "--name", "Test Person", "--email", "t@example.invalid", "--allow-synced")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(commit_count(dest), 1)

    def test_name_without_email_refused(self):
        dest = self.base / "project"
        result = self.setup(dest, "--name", "Test Person")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Give both --name and --email", result.stdout)
        self.assertFalse(dest.exists())

    def test_email_without_name_refused(self):
        dest = self.base / "project"
        result = self.setup(dest, "--email", "t@example.invalid")
        self.assertEqual(result.returncode, 1)
        self.assertFalse(dest.exists())

    def test_no_identity_refused(self):
        # git's own configuration is hidden from the subprocess (helpers.clean_env).
        dest = self.base / "project"
        result = self.setup(dest)
        self.assertEqual(result.returncode, 1)
        self.assertIn("git needs a name and an email", result.stdout)
        self.assertFalse(dest.exists())

    def test_existing_destination_refused(self):
        dest = self.base / "project"
        dest.mkdir()
        (dest / "keep.txt").write_text("mine", encoding="utf-8")
        result = self.setup(dest, "--name", "Test Person", "--email", "t@example.invalid")
        self.assertEqual(result.returncode, 1)
        self.assertIn("already exists", result.stdout)
        self.assertEqual([p.name for p in dest.iterdir()], ["keep.txt"])

    def test_missing_parent_refused(self):
        dest = self.base / "no" / "such" / "project"
        result = self.setup(dest, "--name", "Test Person", "--email", "t@example.invalid")
        self.assertEqual(result.returncode, 1)
        self.assertIn("does not exist", result.stdout)

    @unittest.skipUnless(any(m in str(helpers.ROOT) for m in SETUP_MODULE.SYNC_MARKERS)
                         and not (helpers.ROOT / ".git").exists(),
                         "the template is not in a synced folder here")
    def test_template_in_synced_folder_refused_in_place(self):
        # Safe to run: the sync check stops first, and without --name/--email and with git's
        # own configuration hidden, the identity check would stop it before any change too.
        result = self.setup(cwd=helpers.ROOT)
        self.assertEqual(result.returncode, 1)
        self.assertIn("cloud-synced", result.stdout)
        self.assertFalse((helpers.ROOT / ".git").exists())
        self.assertFalse((helpers.ROOT / ".venv").exists())


class SyncMarkerTest(unittest.TestCase):

    def test_markers_cover_the_common_services(self):
        for marker in ("CloudStorage", "Dropbox", "OneDrive", "iCloud", "Google Drive"):
            self.assertIn(marker, SETUP_MODULE.SYNC_MARKERS)


if __name__ == "__main__":
    unittest.main()
