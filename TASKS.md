# Board

One line per task: an ID, a stage, who does it ([me] or [agent]), what to do, and how I will check it ("Accept:"). A task for the agent needs a check I can do without the agent: a number, a file, a sample counted by hand. If I cannot check it yet, the task is [me] and I learn it first.

Stages: [design], [data], [annotation], [plan], [analysis], [report]. At the first task of each stage the agent asks its questions about method (design-review), unless Project choices in AGENTS.md says otherwise. A task waits until the lines of the research design that it needs are filled in (AGENTS.md, "The design comes first").

## To do

- [ ] T1 [design] [me] Fill in Project choices and the research design in AGENTS.md, and the data inventory in data/README.md. Accept: no [brackets] or [choose] left in either file.
- [ ] T2 [design] [agent] Review the research design with design-review, conceptual steps C1 to C6. Accept: notes/design-review.md has a row for every question asked; notes/decisions.md has my answers in my words.
- [ ] T3 [data] [agent] Write code/01_inventory.py (or .R) that lists every file in data/raw/ with its size, encoding and number of words or rows, in results/tables/inventory.csv; add it to code/run_all.py and to "Files" in README.md. Accept: `python code/run_all.py` runs it; one row per file; the number of rows equals the number of files; two counts checked by hand.
- [ ] T4 [plan] [me] Write notes/analysis-plan.md with the analysis-plan skill, before looking at the outcome data. Accept: every heading in the file has an answer or "not applicable: reason".
- [ ] T5 [analysis] [agent] A first run of the main analysis on a sample of 100 items, in its own folder under results/runs/. Accept: the run folder has the configuration, the seed, the commit and the counts; the counts match the sample.

## Doing

## Done

- [x] T0 [me] Copy the template, put it under git.

## Inbox (the agent may add ideas here but not start them)
