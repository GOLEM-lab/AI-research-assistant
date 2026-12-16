---
name: release-check
description: Check the project before a submission or a release of code and data - secrets and private data in git, licence, citation file, environment, README paths, steps missing from run_all, data availability, open design questions - and report what to fix, ranked. Use before a paper is submitted, before a repository is made public or deposited, and when the researcher asks whether the package is ready.
---

# Release check

You check and report, and the researcher decides what to fix. Do not publish, push, deposit or change the visibility of anything.

1. Run `python .agents/skills/release-check/scripts/release_check.py` from the project root and keep its output. It reads only. Its findings come in three levels: BLOCK (do not release: secrets or private data in git, or no repository), FIX (a reviewer or a user of the package will run into it), POLISH.
2. If there is a BLOCK for a secret or for private data in git, tell the researcher at once. Removing it from the history needs a tool such as `git filter-repo` and, if the key was ever pushed, revoking the key; the researcher does both. Never print the value.
3. Then check by reading, and add findings at the right level:
   - rerun-check: has the project been rerun from a clean copy since the last change to code or data ("Last verified" in README.md)? If not, offer to run it.
   - data/README.md: for every dataset, "Can it be shared?" is answered, and the data availability statement in README.md agrees with it (design-review D10, R4).
   - Licences for code, text and data are chosen (R3), and CITATION.cff names the version to cite (R5).
   - The paper: every table and figure has a row in the Results map; planned and exploratory results are labelled (R1); the AI-use statement agrees with notes/ai-log.md; the methods section describes every run listed under "Runs".
   - Model outputs: each run folder in results/runs/ has its README.md and config, and every raw response is kept.
   - Tables to be released, from data/processed/ and results/tables/: run `python code/tools/table_check.py` on them, without `--show-values`; a PROBLEM is a FIX, a CHECK is a POLISH unless data/codebook.md records the choice.
   - The venue's checklist (for ACL venues, the responsible NLP checklist; for journals, their data and code policy): ask the researcher for the current version, since checklists change, and go through it item by item.
4. List the questions declined in design-review once, as points a reviewer might raise, without arguing for any of them.
5. Report: the counts per level, then each finding with where it is and what would fix it, BLOCK first. After the researcher has fixed things, run the script again and report the counts before and after.

reproai (https://github.com/reproai/reproai, MIT) checks replication packages against journal rules (`reproai check .`). It is not installed with the template; installing it needs the researcher's OK under Network and Project choices.

Sources: The Turing Way on sharing data (https://book.the-turing-way.org/reproducible-research/rdm/rdm-sharing), licensing (https://book.the-turing-way.org/reproducible-research/licensing/licensing-data), CITATION.cff (https://book.the-turing-way.org/communication/citable/citable-cff), versioning and DOIs (https://book.the-turing-way.org/communication/citable/citable-versioning) and research compendia (https://book.the-turing-way.org/reproducible-research/compendia); Experimentology ch. 13, 13.3 (https://experimentology.io/013-management.html#sharing-research-products) and Appendix B on what not to put on git (https://experimentology.io/101-github.html#what-not-to-put-on-git).
