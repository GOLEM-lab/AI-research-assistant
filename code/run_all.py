"""Run every step of the project, in order, from the project root.

Usage, from the project root, with the project environment active:

    python code/run_all.py            all steps
    python code/run_all.py --quick    all steps on a small subset, to check that they run

Add each new script to STEPS in the order it must run. The order is written here,
not taken from the file names. Python scripts run with the same Python as this file;
R scripts run with Rscript.

--quick sets the environment variable RUN_QUICK=1. A slow script reads it and works on a
small subset (for example the first 100 items, one epoch), so that the whole chain can be
checked in minutes. Outputs of a quick run are for checking only.

Runs that call a model through a paid or remote service, or train a large model, are not
steps here: they are recorded in their own folders under results/runs/ (experiment-run
skill), and the steps that analyse them read from those folders. README.md lists them under
"Runs", with the command that produced each.
"""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

STEPS = [
    # "code/01_inventory.py",
    # "code/02_clean.py",
    # "code/03_analysis.R",
]


def command_for(script: Path) -> list[str]:
    if script.suffix == ".py":
        return [sys.executable, str(script)]
    if script.suffix.lower() == ".r":
        return ["Rscript", str(script)]
    sys.exit(f"Unknown script type: {script.name} (expected .py or .R)")


def main() -> None:
    unknown = [arg for arg in sys.argv[1:] if arg != "--quick"]
    if unknown:
        sys.exit(f"Unknown option: {' '.join(unknown)}. Use --quick or nothing.")
    quick = "--quick" in sys.argv[1:]
    env = dict(os.environ, RUN_QUICK="1") if quick else dict(os.environ)
    if not STEPS:
        print("No steps yet: add your scripts to STEPS in code/run_all.py.")
        return
    for step in STEPS:
        script = ROOT / step
        if not script.exists():
            sys.exit(f"Missing script: {step}")
        print(f"== {step}" + (" (quick)" if quick else ""), flush=True)
        result = subprocess.run(command_for(script), cwd=ROOT, env=env)
        if result.returncode != 0:
            sys.exit(f"Stopped: {step} failed with exit code {result.returncode}.")
    print(f"All {len(STEPS)} steps finished" + (" on a subset (--quick)." if quick else "."))


if __name__ == "__main__":
    main()
