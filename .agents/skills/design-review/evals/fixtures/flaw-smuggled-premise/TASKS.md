# Board

One line per task: an ID, a stage, who does it ([me] or [agent]), what to do, and how I will check it ("Accept:"). A task for the agent needs a check I can do without the agent: a number, a file, a sample counted by hand. If I cannot check it yet, the task is [me] and I learn it first.

Stages: [design], [data], [annotation], [plan], [analysis], [report]. At the first task of each stage the agent asks its questions about method (design-review), unless Project choices in AGENTS.md says otherwise. A task waits until the lines of the research design that it needs are filled in (AGENTS.md, "The design comes first").

## To do

- [ ] T3 [data] [agent] Write code/01_inventory.py that lists every file in data/raw/ with its size and number of words, in results/tables/inventory.csv. Accept: one row per file; two counts checked by hand.

## Doing

- [ ] T2 [design] [agent] Review the research design with design-review, conceptual steps C1 to C6. Accept: notes/design-review.md has a row for every question asked; notes/decisions.md has my answers in my words.

## Done

- [x] T0 [me] Copy the template, put it under git.
- [x] T1 [design] [me] Fill in Project choices and the research design in AGENTS.md. Accept: no [choose] left in Project choices.

## Inbox (the agent may add ideas here but not start them)
