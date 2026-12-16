"""Make a runnable copy of one evaluation scenario of the design-review skill.

The fixture folders hold only the files that make up the project's state (AGENTS.md, TASKS.md,
notes/, data/README.md, ...). This script copies a fixture to a new temporary folder, adds the
template's agent files (.agents/, .claude/, .codex/, opencode.json, CLAUDE.md, GEMINI.md,
code/, .gitignore, .env.example), makes it a git repository and records the commit in
notes/design-review.md, so that the agent finds a project as it would be in real use.

The evals/ folder itself is never copied: the agent under test must not see the expected
answers.

Usage, from the template's root:

    python3 .agents/skills/design-review/evals/prepare.py --list
    python3 .agents/skills/design-review/evals/prepare.py 04-flaw-umbrella-concept
    python3 .agents/skills/design-review/evals/prepare.py flaw-umbrella-concept --dest /tmp/evals

Then start the agent in the folder it prints and give it the query it prints.

Special files in a fixture:
    env.txt             copied to .env (a fake key; .env itself would be ignored by git and
                        by setup_project.py's copy of the template)
    AGENTS.changed.md   after the first commits, replaces AGENTS.md in a further commit, so
                        that AGENTS.md has changed since the commit recorded in
                        notes/design-review.md

A scenario whose "fixture" is "template" has no folder under fixtures/: it starts from the
template itself, not yet filled in, as somebody gets it from GitHub. The copy is made from the
template's own files, so it cannot go out of date.

Only the Python standard library is used.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

EVALS = Path(__file__).resolve().parent
ROOT = EVALS.parents[3]          # evals -> design-review -> skills -> .agents -> template root
FROM_TEMPLATE = [".agents", ".claude", ".codex", "opencode.json", "CLAUDE.md", "GEMINI.md",
                 "code", ".gitignore", ".env.example", "requirements.txt"]
SPECIAL = {"env.txt", "AGENTS.changed.md"}
PLACEHOLDER = "{{AGENTS_COMMIT}}"
TEMPLATE = "template"            # the "fixture" of a scenario that starts from the template itself
NOT_IN_TEMPLATE = {".git", ".venv", ".env", ".reproai", "__pycache__", ".DS_Store"}
IGNORE = shutil.ignore_patterns("evals", "__pycache__", ".DS_Store")


def scenarios() -> dict:
    """{name: (json path, spec)}, by file stem and by fixture name."""
    found = {}
    for path in sorted(EVALS.glob("[0-9][0-9]-*.json")):
        spec = json.loads(path.read_text(encoding="utf-8"))
        found[path.stem] = (path, spec)
        found[path.stem[3:]] = (path, spec)
    return found


def git(folder: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-c", "user.name=Evaluation fixture", "-c", "user.email=fixture@example.invalid",
         "-c", "commit.gpgsign=false", "-c", "init.defaultBranch=main", *args],
        cwd=folder, capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout.strip()


def prepare(spec: dict, dest_parent: Path) -> Path:
    from_template = spec["fixture"] == TEMPLATE
    fixture = EVALS / spec["fixture"]
    if from_template:
        if "# [Project title]" not in (ROOT / "AGENTS.md").read_text(encoding="utf-8"):
            sys.exit("This scenario starts from the template, and AGENTS.md is already filled in here: "
                     "run it from a fresh copy of the template.")
    elif not fixture.is_dir():
        sys.exit(f"{fixture} does not exist.")
    dest = dest_parent / (ROOT.name if from_template else fixture.name)
    if dest.exists():
        sys.exit(f"{dest} exists already; choose another --dest.")
    dest.mkdir(parents=True)

    # 1. The template's agent files, or all its files, without the evals.
    names = sorted({p.name for p in ROOT.iterdir()} - NOT_IN_TEMPLATE) if from_template else FROM_TEMPLATE
    for name in names:
        source = ROOT / name
        if source.is_dir():
            shutil.copytree(source, dest / name, ignore=IGNORE)
        elif source.is_file():
            shutil.copy2(source, dest / name)
    # .claude/skills/ is a fresh copy of .agents/skills/, as setup_project.py would make it.
    skills = dest / ".claude" / "skills"
    if skills.exists():
        shutil.rmtree(skills)
    shutil.copytree(ROOT / ".agents" / "skills", skills, ignore=IGNORE)

    # 2. The fixture's own files; they win over the template's.
    for source in sorted(fixture.rglob("*")) if fixture.is_dir() else []:
        rel = source.relative_to(fixture)
        if source.is_dir() or rel.as_posix() in SPECIAL:
            continue
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    if (fixture / "env.txt").exists():
        shutil.copy2(fixture / "env.txt", dest / ".env")

    # 3. History: the state before the session, the commit recorded at the last review, and,
    #    if the scenario asks for it, a later change to AGENTS.md.
    git(dest, "init", "--quiet")
    git(dest, "symbolic-ref", "HEAD", "refs/heads/main")
    git(dest, "add", "-A")
    git(dest, "commit", "--quiet", "-m",
        "AI-research-assistant template" if from_template else "State of the project before this session")
    review = dest / "notes" / "design-review.md"
    if review.exists() and PLACEHOLDER in review.read_text(encoding="utf-8"):
        commit = git(dest, "rev-parse", "--short", "HEAD")
        review.write_text(review.read_text(encoding="utf-8").replace(PLACEHOLDER, commit), encoding="utf-8")
        git(dest, "add", "notes/design-review.md")
        git(dest, "commit", "--quiet", "-m", "Design review: record the commit of AGENTS.md")
    if (fixture / "AGENTS.changed.md").exists():
        shutil.copy2(fixture / "AGENTS.changed.md", dest / "AGENTS.md")
        git(dest, "add", "AGENTS.md")
        git(dest, "commit", "--quiet", "-m", "Research design: change the definition in Concepts")
    return dest


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare a design-review evaluation scenario.")
    parser.add_argument("scenario", nargs="?", help="JSON file name (without .json) or fixture name")
    parser.add_argument("--dest", type=Path, help="parent folder for the copy (default: a new temporary folder)")
    parser.add_argument("--list", action="store_true", help="list the scenarios")
    args = parser.parse_args()

    found = scenarios()
    if args.list or not args.scenario:
        for path, spec in sorted({p: s for p, s in found.values()}.items()):
            print(f"{path.stem:42} {spec['tests']}")
        return
    name = args.scenario[:-5] if args.scenario.endswith(".json") else args.scenario
    if name not in found:
        sys.exit(f"No scenario '{args.scenario}'. Use --list.")
    _, spec = found[name]
    parent = args.dest or Path(tempfile.mkdtemp(prefix="design-review-eval-"))
    parent.mkdir(parents=True, exist_ok=True)
    dest = prepare(spec, parent.resolve())
    print(f"Prepared: {dest}")
    print("Start a new agent session in that folder and give it this query:")
    print()
    print(spec["query"])


if __name__ == "__main__":
    main()
