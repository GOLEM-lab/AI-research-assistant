---
name: rerun-check
description: Check that the project reruns from scratch - a clean copy of the last commit, a fresh environment, the master script run twice, outputs compared - and list what stands in the way. Use when the researcher asks whether the results can be reproduced, before a submission or a release, and after a large change to code or data.
---

# Rerun check

Do not change any file in the project folder: everything below happens in a copy. You report, and the researcher decides what to fix.

1. Run `git status`. If there are uncommitted changes, stop and say so: the copy is made from the last commit, so those changes would not be tested.
2. Make the copy outside the project folder, in the system's temporary folder: `git clone <project folder> <temporary folder>/rerun-check`. List the data files that the scripts need but that are not in the copy because git does not track them (large files, data that cannot be shared). Ask the researcher whether to copy them in. Never copy data/private/ or .env.
3. Build a fresh environment in the copy: for Python `python3 -m venv .venv` and `.venv/bin/pip install -r requirements.txt` (on Windows `.venv\Scripts\pip`), or `uv sync` if there is a uv.lock; for R, `renv::restore()`. List every package without a pinned version. Installing packages in the copy needs the researcher's OK if Network in Project choices says "ask first".
4. Smoke test: `.venv/bin/python code/run_all.py --quick`. If a step fails, stop and report the step, the error and its likely cause.
5. Full run: `.venv/bin/python code/run_all.py`, and note the run time. If it would take long or needs a GPU, ask first; the researcher may prefer to run it on a cluster (hpc-job) or to accept the smoke test.
6. Record a SHA-256 checksum of every file in results/tables/, results/figures/ and data/processed/ (for example with Python's hashlib). Run the master script a second time and record them again. results/runs/ is left out: run folders are records, not outputs of run_all.
7. Compare the two runs and list: files identical in both; files that differ (say what differs: a date, a random value, the order of rows, the last digits of a float); files listed in "Results map" in README.md that were not produced. Results computed on a GPU can differ in the last digits between runs or machines; report the size of the difference rather than calling it a failure.
8. Read the code and list, with file and line:
   - absolute paths, and cd, setwd() or os.chdir();
   - package installs inside scripts;
   - random steps without a seed;
   - text files opened or written without a stated encoding;
   - reads from the internet or from outside the project folder, and calls to a model service inside a run_all step;
   - outputs written without a check for impossible values (negative counts, probabilities outside 0 to 1, empty tables);
   - dates, times, user names or absolute paths written into outputs outside results/runs/;
   - scripts in code/ that are missing from code/run_all.py;
   - paths in README.md that do not exist;
   - tables or figures in results/ without a row in "Results map";
   - variables or categories used in the code that are missing from data/codebook.md.
9. Report in this order: did it run (quick and full); identical, different and missing outputs; the findings from step 8; anything you could not check. Do not fix anything. Ask before you delete the copy.

If the researcher agrees with the result, they write the date and the outcome under "Last verified" in README.md.

Sources: The Turing Way on smoke tests (https://book.the-turing-way.org/reproducible-research/testing/testing-smoketest), regression tests (https://book.the-turing-way.org/reproducible-research/testing/testing-acceptance-regression) and reproducible environments (https://book.the-turing-way.org/reproducible-research/renv); Experimentology ch. 3, 3.1 (https://experimentology.io/003-replication.html#reproducibility).
