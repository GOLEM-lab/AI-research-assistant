# Board

One line per task: an ID, a stage, who does it ([me] or [agent]), what to do, and how I will check it ("Accept:"). A task for the agent needs a check I can do without the agent: a number, a file, a sample counted by hand. If I cannot check it yet, the task is [me] and I learn it first.

Stages: [design], [data], [annotation], [plan], [analysis], [report]. At the first task of each stage the agent asks its questions about method (design-review), unless Project choices in AGENTS.md says otherwise. A task waits until the lines of the research design that it needs are filled in (AGENTS.md, "The design comes first").

## To do

- [ ] T4 [analysis] [agent] Write code/01_noise.py, which counts per neighbourhood the sentences with at least one word for noise (whole words, upper and lower case alike), and writes the number of sentences, the number with such a word and the share to results/tables/noise_by_neighbourhood.csv; add it to code/run_all.py and to "Files" in README.md. Accept: one row per neighbourhood; the sentences add up to 36; one neighbourhood counted by hand.
- [ ] T5 [data] [me] Add the second batch of minutes when the archive sends it. Accept: the row in data/README.md gives the new number of sentences.

## Doing

## Done

- [x] T0 [me] Copy the template, put it under git.
- [x] T1 [design] [me] In AGENTS.md, fill in the title, the researchers, Project choices, Conventions and, under Research design, the lines "Research question" (or the aim of the project) and "Data"; the other lines are optional. List my datasets in data/README.md. Accept: no [choose] or [brackets] left in those places.
- [x] T3 [data] [me] Put the first batch of sentences in data/raw/minutes/ and fill in its row in data/README.md.

## Inbox (the agent may add ideas here but not start them)
