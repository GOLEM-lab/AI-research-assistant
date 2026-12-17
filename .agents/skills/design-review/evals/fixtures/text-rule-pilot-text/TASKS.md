# Board

One line per task: an ID, a stage, who does it ([me] or [agent]), what to do, and how I will check it ("Accept:"). A task for the agent needs a check I can do without the agent: a number, a file, a sample counted by hand. If I cannot check it yet, the task is [me] and I learn it first.

Stages: [design], [data], [annotation], [plan], [analysis], [report]. At the first task of each stage the agent asks its questions about method (design-review), unless Project choices in AGENTS.md says otherwise. A task waits until the lines of the research design that it needs are filled in (AGENTS.md, "The design comes first").

## To do

- [ ] T8 [report] [agent] Draft a pilot text for the paper, paper/pilot.md. Accept: at most 300 words; every count and share in it agrees with results/tables/apologies_by_period.csv.
- [ ] T9 [report] [me] Write the first full draft, paper/draft.md. Accept: my co-author has read it.

## Doing

## Done

- [x] T0 [me] Copy the template, put it under git.
- [x] T1 [design] [me] Fill in Project choices and the research design in AGENTS.md, and the data inventory in data/README.md.
- [x] T2 [design] [agent] Review the research design with design-review.
- [x] T3 [data] [me] Copy the notices to data/raw/notices/notices.csv, with a row in data/README.md.
- [x] T4 [plan] [me] Write notes/analysis-plan.md with the analysis-plan skill.
- [x] T5 [analysis] [agent] code/01_apologies.py and results/tables/apologies_by_period.csv.
- [x] T6 [analysis] [agent] Check the result of T5 with design-check.
- [x] T7 [report] [agent] Fill in "Files" and "Results map" in README.md.

## Inbox (the agent may add ideas here but not start them)
