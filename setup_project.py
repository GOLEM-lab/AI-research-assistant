"""Set up this folder as a research project: git repository, environment, skills for every
agent, .env, first commit.

Usual use: start your AI agent in this folder and type "Set up this project."
The agent runs this script. Without an agent, from this folder:

    python3 setup_project.py            (Windows: py setup_project.py)

Options:
    python3 setup_project.py ~/projects/name       copy the template to a new folder first,
                                                   then set up the copy
    --name "Your Name" --email you@example.org     name and email for git, if git has none yet
                                                   (stored in this project only)
    --r                                            also start renv for R (needs R and renv)
    --no-method-questions                          set "Questions about method" to "off": the agent
                                                   does not ask about your research design, and
                                                   TASKS.md has no task for reviewing it
    --allow-synced                                 set up even inside a cloud-synced folder
    --skills-only                                  only refresh the copy of the skills in
                                                   .claude/skills/ (after editing .agents/skills/)

The script changes nothing until all checks have passed, and it can be run again:
steps that are already done are skipped. It uses only the Python standard library.
"""

from __future__ import annotations

import argparse
import filecmp
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SYNC_MARKERS = ("CloudStorage", "Google Drive", "GoogleDrive", "OneDrive", "Dropbox",
                "iCloud", "Mobile Documents", "Box Sync", "pCloud")
FIRST_COMMIT = "T0: start of research workspace"

# For --no-method-questions: the setting in AGENTS.md, and the two tasks in TASKS.md that
# depend on it, word for word as in the template. A task you have changed is left alone.
QUESTIONS_ROW = re.compile(r"^(\| Questions about method \| )([^|]+?)( \|)", re.MULTILINE)
T1_WITH_QUESTIONS = (
    '- [ ] T1 [design] [me] Fill in Project choices and the research design in AGENTS.md, '
    'and the data inventory in data/README.md. Accept: no [brackets] or [choose] left in '
    'either file.')
T2_REVIEW = (
    '- [ ] T2 [design] [agent] Review the research design with design-review, conceptual '
    'steps C1 to C6. Accept: notes/design-review.md has a row for every question asked; '
    'notes/decisions.md has my answers in my words.')
T1_WITHOUT_QUESTIONS = (
    '- [ ] T1 [design] [me] In AGENTS.md, fill in the title, the researchers, Project '
    'choices, Conventions and, under Research design, the lines "Research question" (or the '
    'aim of the project) and "Data"; the other lines are optional. List my datasets in '
    'data/README.md. Accept: no [choose] or [brackets] left in those places.')


def stop(message: str) -> None:
    print(f"STOP: {message}")
    sys.exit(1)


def ok(message: str) -> None:
    print(f"OK    {message}")


def git(args: list[str], cwd: Path, check: bool = True) -> subprocess.CompletedProcess:
    result = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if check and result.returncode != 0:
        stop(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result


def venv_python(root: Path) -> Path:
    if sys.platform.startswith("win"):
        return root / ".venv" / "Scripts" / "python.exe"
    return root / ".venv" / "bin" / "python"


def requirements(root: Path) -> list[str]:
    path = root / "requirements.txt"
    if not path.exists():
        return []
    lines = path.read_text(encoding="utf-8").splitlines()
    return [line for line in lines if line.strip() and not line.strip().startswith("#")]


def check(target: Path, allow_synced: bool, want_r: bool) -> None:
    """Checks that run before anything is changed."""
    if sys.version_info < (3, 9):
        stop(f"Python 3.9 or later is needed; this is {sys.version.split()[0]}.")
    ok(f"Python {sys.version.split()[0]}")

    if shutil.which("git") is None:
        stop("git is not installed. macOS: run 'xcode-select --install'. "
             "Windows: install Git for Windows from git-scm.com. Then run this again.")
    ok(git(["--version"], HERE).stdout.strip())

    if want_r and shutil.which("Rscript") is None:
        stop("--r needs R: Rscript was not found. Install R from cran.r-project.org, "
             "or run again without --r.")

    if not allow_synced and any(marker in str(target) for marker in SYNC_MARKERS):
        stop(f"{target} is inside a cloud-synced folder. Sync services and git do not work well "
             "together. Give a destination on your computer's own disk, for example: "
             "python3 setup_project.py ~/projects/name "
             "(or add --allow-synced to set up here anyway).")


def repository_status(root: Path) -> bool:
    """True if root is already a git repository of its own."""
    top = git(["rev-parse", "--show-toplevel"], root, check=False)
    if top.returncode != 0:
        return False
    top_path = Path(top.stdout.strip()).resolve()
    if top_path == root:
        ok("already a git repository of its own")
        return True
    print(f"NOTE  this folder is inside another git repository ({top_path}); "
          "it now gets a repository of its own, which git will use from here on")
    return False


def identity_known(cwd: Path) -> bool:
    has_name = git(["config", "user.name"], cwd, check=False).returncode == 0
    has_email = git(["config", "user.email"], cwd, check=False).returncode == 0
    return has_name and has_email


SKILL_IGNORE = (".DS_Store", "__pycache__", "evals")  # evals: test scenarios, not for the agent


def same_tree(a: Path, b: Path) -> bool:
    """True if folders a and b hold the same files with the same contents."""
    comparison = filecmp.dircmp(a, b, ignore=list(SKILL_IGNORE))
    if comparison.left_only or comparison.right_only or comparison.funny_files:
        return False
    _, mismatch, errors = filecmp.cmpfiles(a, b, comparison.common_files, shallow=False)
    if mismatch or errors:
        return False
    return all(same_tree(a / d, b / d) for d in comparison.common_dirs)


def sync_skills(root: Path) -> None:
    """Copy .agents/skills/ to .claude/skills/, which is where Claude Code looks for skills.
    Folders named evals/ (test scenarios for a skill) are not copied."""
    source = root / ".agents" / "skills"
    target = root / ".claude" / "skills"
    if not source.is_dir():
        stop(f"{source} is missing.")
    target.mkdir(parents=True, exist_ok=True)
    updated = []
    for skill in sorted(p for p in source.iterdir() if p.is_dir()):
        copy = target / skill.name
        if copy.exists() and same_tree(skill, copy) and not (copy / "evals").exists():
            continue
        if copy.exists():
            shutil.rmtree(copy)
        shutil.copytree(skill, copy, ignore=shutil.ignore_patterns(*SKILL_IGNORE))
        updated.append(skill.name)
    extra = sorted(p.name for p in target.iterdir()
                   if p.is_dir() and not (source / p.name).exists())
    count = sum(1 for p in source.iterdir() if p.is_dir())
    if updated:
        ok(f"skills copied to .claude/skills/ for Claude Code: {', '.join(updated)}")
    else:
        ok(f"the {count} skills in .claude/skills/ match .agents/skills/")
    if extra:
        print(f"NOTE  only in .claude/skills/, not in .agents/skills/: {', '.join(extra)}. "
              "Move them to .agents/skills/ so that every agent finds them, or delete them.")


def read_text(path: Path) -> str:
    """The text of path with its line endings as they are, or "" if there is no such file."""
    return path.read_bytes().decode("utf-8") if path.exists() else ""


def questions_setting(root: Path) -> str:
    """The value of "Questions about method" in AGENTS.md, or "" if the row is not there."""
    row = QUESTIONS_ROW.search(read_text(root / "AGENTS.md"))
    return row.group(2) if row else ""


def turn_questions_off(root: Path) -> None:
    """Set "Questions about method" to "off" in AGENTS.md; in TASKS.md, shorten T1 and remove T2."""
    if questions_setting(root) == "off":
        ok('"Questions about method" is already "off" in AGENTS.md')
    else:
        text = QUESTIONS_ROW.sub(r"\g<1>off\g<3>", read_text(root / "AGENTS.md"), count=1)
        (root / "AGENTS.md").write_bytes(text.encode("utf-8"))
        ok('"Questions about method" set to "off" in AGENTS.md')

    lines = read_text(root / "TASKS.md").splitlines(keepends=True)
    tasks = [line.rstrip("\r\n") for line in lines]
    if T1_WITH_QUESTIONS in tasks:
        i = tasks.index(T1_WITH_QUESTIONS)
        lines[i] = lines[i].replace(T1_WITH_QUESTIONS, T1_WITHOUT_QUESTIONS)
        ok("TASKS.md: T1 no longer asks for the whole research design")
    if T2_REVIEW in tasks:
        del lines[tasks.index(T2_REVIEW)]
        ok("TASKS.md: T2, the review of the research design, removed")
    if T1_WITH_QUESTIONS in tasks or T2_REVIEW in tasks:
        (root / "TASKS.md").write_bytes("".join(lines).encode("utf-8"))


def make_env(root: Path) -> None:
    env, example = root / ".env", root / ".env.example"
    if env.exists():
        ok(".env already exists (git ignores it)")
    elif example.exists():
        shutil.copyfile(example, env)
        ok(".env created from .env.example: put your keys there, never in the code")


def python_environment(root: Path) -> None:
    if (root / "uv.lock").exists():
        if shutil.which("uv"):
            if subprocess.run(["uv", "sync"], cwd=root).returncode != 0:
                stop("'uv sync' failed; see the messages above.")
            ok("environment created with uv from uv.lock")
            return
        print("NOTE  uv.lock found but uv is not installed: using venv and requirements.txt")
    python = venv_python(root)
    if python.exists():
        ok(".venv already exists")
    else:
        if subprocess.run([sys.executable, "-m", "venv", str(root / ".venv")]).returncode != 0:
            stop("creating .venv failed; see the messages above.")
        ok(".venv created")
    packages = requirements(root)
    if packages:
        result = subprocess.run([str(python), "-m", "pip", "install", "--quiet", "-r",
                                 str(root / "requirements.txt")], cwd=root)
        if result.returncode != 0:
            stop("installing the packages in requirements.txt failed; see the messages above.")
        ok(f"{len(packages)} package(s) from requirements.txt installed in .venv")
    else:
        ok("requirements.txt lists no packages yet")


def r_environment(root: Path, want_r: bool) -> None:
    if (root / "renv.lock").exists():
        print("NOTE  renv.lock found: in R, in this folder, run renv::restore()")
        return
    if not want_r:
        return
    code = ("if (!requireNamespace('renv', quietly = TRUE)) "
            "stop('renv is not installed: in R, run install.packages(\"renv\")'); "
            "renv::init(bare = TRUE, restart = FALSE)")
    if subprocess.run(["Rscript", "-e", code], cwd=root).returncode != 0:
        stop("starting renv failed; see the messages above.")
    ok("renv started; record R packages with renv::snapshot()")


def main() -> None:
    parser = argparse.ArgumentParser(description="Set up this folder as a research project.")
    parser.add_argument("destination", nargs="?", help="copy the template here first")
    parser.add_argument("--name", help="your name, for git")
    parser.add_argument("--email", help="your email, for git")
    parser.add_argument("--r", action="store_true", help="also start renv for R")
    parser.add_argument("--no-method-questions", action="store_true",
                        help='set "Questions about method" to "off"')
    parser.add_argument("--allow-synced", action="store_true",
                        help="set up even inside a cloud-synced folder")
    parser.add_argument("--skills-only", action="store_true",
                        help="only refresh the copy of the skills in .claude/skills/")
    args = parser.parse_args()

    if args.skills_only:
        if args.no_method_questions:
            stop("--skills-only only refreshes the copy of the skills; "
                 "run --no-method-questions without it.")
        sync_skills(HERE)
        return

    root = HERE
    if args.destination:
        dest = Path(args.destination).expanduser().resolve()
        if dest.exists():
            stop(f"{dest} already exists. Choose a new folder name.")
        if not dest.parent.exists():
            stop(f"{dest.parent} does not exist.")
        root = dest

    # All checks first: nothing is changed if one fails.
    check(root, args.allow_synced, args.r)
    if bool(args.name) != bool(args.email):
        stop("Give both --name and --email, or neither.")
    if not args.name and not identity_known(root if root.exists() else HERE):
        stop("git needs a name and an email for its commits, and none is set. Run again with "
             '--name "Your Name" --email you@example.org (stored in this project only).')

    if args.no_method_questions and not questions_setting(HERE):
        stop('AGENTS.md has no row "Questions about method" under Project choices, '
             "so --no-method-questions has nothing to change.")

    if args.destination:
        shutil.copytree(HERE, root, ignore=shutil.ignore_patterns(
            ".git", ".venv", "__pycache__", ".DS_Store", ".reproai", ".env"))
        ok(f"template copied to {root}")

    if not repository_status(root):
        git(["init", "--quiet"], root)
        git(["symbolic-ref", "HEAD", "refs/heads/main"], root)
        ok("git repository created (branch main)")

    if args.name:
        git(["config", "user.name", args.name], root)
        git(["config", "user.email", args.email], root)
        ok("git name and email stored for this project")

    if args.no_method_questions:
        turn_questions_off(root)
    sync_skills(root)
    make_env(root)
    python_environment(root)
    r_environment(root, args.r)

    if git(["rev-parse", "--verify", "--quiet", "HEAD"], root, check=False).returncode == 0:
        ok(f"already committed: {git(['log', '-1', '--oneline'], root).stdout.strip()}")
        if args.no_method_questions and git(
                ["status", "--porcelain", "--", "AGENTS.md", "TASKS.md"], root).stdout.strip():
            print("NOTE  AGENTS.md and TASKS.md have changes that are not committed: "
                  "commit them when you have done T1")
    else:
        git(["add", "-A"], root)
        git(["commit", "--quiet", "-m", FIRST_COMMIT], root)
        ok(f"first commit: {git(['log', '-1', '--oneline'], root).stdout.strip()}")

    print()
    print(f"Project ready in {root}")
    if args.destination:
        print(f"Close this session and start your agent again in {root}.")
    print("Claude Code and Codex apply the project's settings (.claude/settings.json, "
          ".codex/config.toml) only once you trust this folder: accept when the tool asks.")
    if questions_setting(root) == "off":
        print('Questions about method: off. To turn them on, change that row under Project choices '
              "in AGENTS.md (SETUP.md, section 6).")
        print("Next: do task T1 in TASKS.md yourself: the project choices and a short description "
              "of the project in AGENTS.md, and your data sources in data/README.md.")
    else:
        print("Next: fill in Project choices and the research design in AGENTS.md, and your data "
              "sources in data/README.md, yourself (task T1 in TASKS.md).")


if __name__ == "__main__":
    main()
