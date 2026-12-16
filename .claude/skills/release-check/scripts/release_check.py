"""Check a project before a submission or a release of code and data. Reads only; changes
nothing.

Usage, from the project root:

    python .agents/skills/release-check/scripts/release_check.py [--root PATH]

Findings come in three levels:
    BLOCK   do not release: secrets or private data in git, or no git repository
    FIX     a reviewer or a user of the package will run into it
    POLISH  worth doing, not blocking

The exit code is 1 if there is any BLOCK finding, otherwise 0. Only the Python standard
library is used.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

KEY_PATTERNS = [
    ("an OpenAI-style key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}")),
    ("a Hugging Face token", re.compile(r"\bhf_[A-Za-z0-9]{30,}")),
    ("an AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("a private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("a key assigned in code", re.compile(
        r"(?i)(?<![A-Za-z0-9])(api[_-]?key|secret|token|password)\b\s*[:=]\s*['\"][A-Za-z0-9_\-./+]{16,}['\"]")),
]
# .env.example lists names only; a value for a name such as LLM_API_KEY or HF_TOKEN is very
# likely a real key. A name counts if one of its parts, split at "_", is one of these words.
SECRET_PARTS = {"KEY", "APIKEY", "TOKEN", "SECRET", "PASSWORD", "PASSWD", "PAT", "CREDENTIALS"}


def example_has_secret(line: str) -> bool:
    line = re.sub(r"^\s*export\s+", "", line)
    if "=" not in line or line.lstrip().startswith("#"):
        return False
    name, value = line.split("=", 1)
    value = value.split(" #", 1)[0].strip().strip("'\"").strip()
    if not value or value.startswith("#"):
        return False
    return any(part in SECRET_PARTS for part in name.strip().upper().split("_"))
PLACEHOLDER = re.compile(r"\[(?!draft: agent\]|reason: researcher\])[^\]\n]{1,200}\](?!\()")
TEMPLATE_HOLDER = "AI-research-assistant template"  # in the copyright line of the template's LICENSE
LICENCE_NAMES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "LICENCE", "LICENCE.md", "COPYING")
CFF_KEYS = ("cff-version", "message", "title", "authors")
LARGE = 50 * 1024 * 1024
TEMPLATE_NOTE = "Made from the AI-research-assistant template"


class Report:
    def __init__(self) -> None:
        self.findings = {"BLOCK": [], "FIX": [], "POLISH": []}

    def add(self, level: str, message: str) -> None:
        self.findings[level].append(message)

    def show(self) -> int:
        for level in ("BLOCK", "FIX", "POLISH"):
            items = self.findings[level]
            print(f"{level} ({len(items)})")
            for message in items:
                print(f"  - {message}")
        counts = ", ".join(f"{len(v)} {k}" for k, v in self.findings.items())
        print(f"Summary: {counts}")
        return 1 if self.findings["BLOCK"] else 0


def git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)


def read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return ""


def section(text: str, heading: str) -> str:
    """The text under a level-2 heading, up to the next level-2 heading."""
    match = re.search(rf"^## {re.escape(heading)}\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    return match.group(1).strip() if match else ""


def check_git(root: Path, report: Report) -> list[str]:
    if git(root, "rev-parse", "--show-toplevel").returncode != 0:
        report.add("BLOCK", "not a git repository: the release cannot be tied to a commit")
        return []
    tracked = [line for line in git(root, "ls-files").stdout.splitlines() if line]
    status = git(root, "status", "--porcelain").stdout.strip()
    if status:
        report.add("FIX", f"{len(status.splitlines())} uncommitted change(s): release from a commit")
    for path in tracked:
        name = Path(path).name
        if name == ".env" or (path.startswith("data/private/") and path != "data/private/README.md"):
            report.add("BLOCK", f"{path} is tracked by git; remove it from the repository and its "
                                "history before releasing")
    for path in tracked:
        full = root / path
        if not full.is_file():
            continue
        size = full.stat().st_size
        if size > LARGE:
            report.add("FIX", f"{path} is {size // (1024 * 1024)} MB: keep large files outside git "
                              "and record where they are in data/README.md")
            continue
        if size > 2 * 1024 * 1024:
            continue
        text = read(full)
        for n, line in enumerate(text.splitlines(), 1):
            for what, pattern in KEY_PATTERNS:
                if pattern.search(line):
                    report.add("BLOCK", f"{path}, line {n}: looks like {what} (value not shown)")
                    break
            else:
                if path.endswith(".env.example") and example_has_secret(line):
                    report.add("BLOCK", f"{path}, line {n}: a value for a key or token; this file "
                                        "lists names only (value not shown)")
    return tracked


def check_files(root: Path, report: Report) -> None:
    licences = [root / name for name in LICENCE_NAMES if (root / name).exists()]
    if not licences:
        report.add("FIX", "no LICENSE file: without one, others may not reuse the code")
    else:
        holders = [line for path in licences for line in read(path).splitlines()
                   if line.strip().lower().startswith("copyright")]
        if holders and all(TEMPLATE_HOLDER in line for line in holders):
            report.add("FIX", f"{licences[0].name} names only the template's author: add a copyright "
                              "line for your own code, or a licence of your own, keeping the "
                              "template's notice for its code (see LICENSE-text.md)")
    cff = root / "CITATION.cff"
    if not cff.exists():
        report.add("FIX", "no CITATION.cff: say how to cite the code and data")
    else:
        text = read(cff)
        missing = [key for key in CFF_KEYS if not re.search(rf"^{key}\s*:", text, re.M)]
        if missing:
            report.add("FIX", f"CITATION.cff lacks the required key(s): {', '.join(missing)}")
    locks = [name for name in ("uv.lock", "renv.lock", "environment.yml", "poetry.lock")
             if (root / name).exists()]
    req = root / "requirements.txt"
    packages = []
    if req.exists():
        packages = [line.strip() for line in read(req).splitlines()
                    if line.strip() and not line.strip().startswith(("#", "-"))]
    if not packages and not locks:
        report.add("FIX", "no environment file with packages (requirements.txt, uv.lock, renv.lock)")
    unpinned = [p for p in packages if "==" not in p and " @ " not in p]
    if unpinned:
        report.add("FIX", f"{len(unpinned)} package(s) in requirements.txt without an exact version, "
                          f"e.g. {unpinned[0]}")


def check_readme(root: Path, report: Report) -> None:
    readme = root / "README.md"
    if not readme.exists():
        report.add("FIX", "no README.md")
        return
    text = read(readme)
    if TEMPLATE_NOTE in text:
        report.add("FIX", "README.md still has the template's note at the top")
    for name in ("README.md", "data/README.md", "CITATION.cff"):
        content = read(root / name)
        lines = [n for n, line in enumerate(content.splitlines(), 1) if PLACEHOLDER.search(line)]
        if lines:
            shown = ", ".join(map(str, lines[:8])) + (" ..." if len(lines) > 8 else "")
            report.add("FIX", f"{name}: {len(lines)} line(s) with [placeholders] (lines {shown})")
    for heading in ("Files", "Runs", "Results map"):
        body = re.sub(r"\[[^\]]*\]", "", section(text, heading))  # placeholders, reported above
        for path in re.findall(r"`([^`\s]+)`", body):
            if "..." in path or not re.match(r"[\w./-]+$", path):
                continue
            if "/" in path or "." in path:
                if not (root / path).exists():
                    report.add("FIX", f"README.md, {heading}: {path} does not exist")
    availability = section(text, "Data availability")
    if not availability or availability.startswith("["):
        report.add("FIX", "README.md: the data availability statement is missing")
    verified = section(text, "Last verified")
    if not verified or verified.startswith("["):
        report.add("POLISH", "README.md: 'Last verified' is empty; run the rerun-check skill")
    mapped = section(text, "Results map")
    for folder in ("results/tables", "results/figures"):
        for path in sorted((root / folder).glob("*")):
            if path.name.startswith("."):
                continue
            rel = path.relative_to(root).as_posix()
            if rel not in mapped:
                report.add("POLISH", f"{rel} is not in the Results map")


def check_steps(root: Path, report: Report) -> None:
    run_all = re.sub(r"#[^\n]*", "", read(root / "code" / "run_all.py"))  # comments do not count
    block = re.search(r"^STEPS\s*(?::[^=\n]*)?=\s*\[(.*?)\]", run_all, re.M | re.S)
    listed = set(re.findall(r"['\"](code/[^'\"]+)['\"]", block.group(1) if block else ""))
    for script in sorted((root / "code").glob("[0-9][0-9]_*")):
        if script.suffix.lower() in (".py", ".r"):
            rel = script.relative_to(root).as_posix()
            if rel not in listed:
                report.add("FIX", f"{rel} is not in STEPS in code/run_all.py")


def check_notes(root: Path, report: Report, tracked: list[str]) -> None:
    drafts = []
    for path in tracked:
        if path.startswith((".agents/", ".claude/", "tests/")) or path in ("AGENTS.md", "SETUP.md"):
            continue  # these explain the marker; they are not drafts
        if path.endswith((".md", ".txt", ".tex", ".cff")) and "[draft: agent]" in read(root / path):
            drafts.append(path)
    if drafts:
        report.add("POLISH", f"[draft: agent] still marked in: {', '.join(drafts[:6])}"
                             + (" ..." if len(drafts) > 6 else ""))
    table = read(root / "notes" / "design-review.md")
    declined, deferred = [], []
    for line in table.splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) >= 3 and re.match(r"^[A-Z]\d+(\.\d+)?$", cells[0]):
            if cells[2].lower() == "declined":
                declined.append(cells[0])
            elif cells[2].lower() == "deferred":
                deferred.append(cells[0])
    if declined:
        report.add("POLISH", f"questions declined in design-review, which a reviewer might raise: "
                             f"{', '.join(declined)}")
    if deferred:
        report.add("POLISH", f"questions still deferred in design-review: {', '.join(deferred)}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Check a project before a release.")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    root = args.root.resolve()
    if not (root / "AGENTS.md").exists() and not (root / "README.md").exists():
        print(f"STOP: {root} does not look like a project folder (no AGENTS.md or README.md).")
        sys.exit(2)
    report = Report()
    tracked = check_git(root, report)
    check_files(root, report)
    check_readme(root, report)
    check_steps(root, report)
    check_notes(root, report, tracked)
    sys.exit(report.show())


if __name__ == "__main__":
    main()
