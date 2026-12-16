"""Shared helpers for the tests of the template's own tools. Standard library only.

Not a test module (its name does not start with "test"), so unittest does not collect it.
"""

from __future__ import annotations

import atexit
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# Importing a tool must not leave __pycache__ folders inside the template.
sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parent.parent
LLM_CALL = ROOT / "code" / "tools" / "llm_call.py"
AGREEMENT = ROOT / "code" / "tools" / "agreement.py"
SETUP = ROOT / "setup_project.py"
RELEASE_CHECK = ROOT / ".agents" / "skills" / "release-check" / "scripts" / "release_check.py"

# Projects are created under /tmp: the template itself may sit in a cloud-synced folder,
# which setup_project.py refuses on purpose.
TMP_BASE = "/tmp" if os.path.isdir("/tmp") else None


def is_template() -> bool:
    """True in the template as it comes from GitHub, False in a project made from it. The tests
    that compare with the template's own AGENTS.md and TASKS.md make sense only there."""
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    return agents.startswith("# [Project title]") and "| Questions about method | at each stage |" in agents


def load_module(name: str, path: Path):
    """Import a tool from its path, without writing bytecode next to it."""
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def clean_env(**extra: str) -> dict:
    """The environment for a subprocess: no LLM_* variables from the person running the
    tests, git isolated from their own configuration, no proxies for 127.0.0.1."""
    env = {k: v for k, v in os.environ.items()
           if not k.startswith("LLM_") and k.lower() not in ("http_proxy", "https_proxy", "all_proxy")}
    env.update({
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
        "NO_PROXY": "*",
        "no_proxy": "*",
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONIOENCODING": "utf-8",
    })
    for key in ("GIT_AUTHOR_NAME", "GIT_AUTHOR_EMAIL", "GIT_COMMITTER_NAME", "GIT_COMMITTER_EMAIL"):
        env.pop(key, None)
    env.update(extra)
    return env


def run(cmd: list, cwd: Path | str | None = None, timeout: int = 120, **env_extra: str):
    """Run a command and return the CompletedProcess (text mode, output captured)."""
    return subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True,
                          timeout=timeout, env=clean_env(**env_extra), encoding="utf-8")


def git(cwd: Path, *args: str) -> subprocess.CompletedProcess:
    return run(["git", "-c", "commit.gpgsign=false", *args], cwd=cwd)


def make_tmpdir(prefix: str = "template-tests-") -> Path:
    """A new temporary folder under /tmp, removed when the test process ends."""
    path = Path(tempfile.mkdtemp(prefix=prefix, dir=TMP_BASE)).resolve()
    atexit.register(shutil.rmtree, path, ignore_errors=True)
    return path


_PROJECT: Path | None = None


def shared_project() -> Path:
    """A project set up once per test process by setup_project.py, in a temporary folder.
    Read it only; copy it with copy_project() before changing anything."""
    global _PROJECT
    if _PROJECT is None:
        dest = make_tmpdir("template-project-") / "project"
        result = run([sys.executable, SETUP, dest, "--name", "Test Person",
                      "--email", "test.person@example.invalid"], cwd=dest.parent, timeout=300)
        if result.returncode != 0:
            raise RuntimeError(f"setup_project.py failed:\n{result.stdout}\n{result.stderr}")
        _PROJECT = dest
        _PROJECT_OUTPUT[0] = result.stdout
    return _PROJECT


_PROJECT_OUTPUT = [""]


def shared_project_output() -> str:
    shared_project()
    return _PROJECT_OUTPUT[0]


def copy_project(with_venv: bool = False) -> Path:
    """A private copy of the shared project, git history included."""
    source = shared_project()
    dest = make_tmpdir("template-copy-") / "project"
    ignore = None if with_venv else shutil.ignore_patterns(".venv")
    shutil.copytree(source, dest, symlinks=True, ignore=ignore)
    return dest
