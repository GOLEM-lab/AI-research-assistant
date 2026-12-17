# Board

One line per task: an ID, a stage, who does it ([me] or [agent]), what to do, and how I will check it ("Accept:"). A task for the agent needs a check I can do without the agent: a number, a file, a sample counted by hand. If I cannot check it yet, the task is [me] and I learn it first.

Stages: [design], [data], [annotation], [plan], [analysis], [report]. At the first task of each stage the agent asks its questions about method (design-review), unless Project choices in AGENTS.md says otherwise. A task waits until the lines of the research design that it needs are filled in (AGENTS.md, "The design comes first").

## To do

- [ ] T3 [data] [agent] Write code/01_inventory.py that lists every file in data/raw/ with its size in bytes, its encoding and its number of words (separated by white space), in results/tables/inventory.csv; add it to code/run_all.py and to "Files" in README.md. Accept: `python code/run_all.py` runs it; one row per file; the number of rows equals the number of files; two counts checked by hand.
- [ ] T4 [data] [me] Read the logbooks and write down my list of weather words, in annotation/weather_words.txt. Accept: at least one word from every year.
- [ ] T5 [analysis] [agent] Count the words of my list per year, in results/tables/weather_words.csv. Accept: one row per word and year; two counts checked by hand.

## Doing

## Done

- [x] T0 [me] Copy the template, put it under git.
- [x] T1 [design] [me] In AGENTS.md, fill in the title, the researchers, Project choices, Conventions and, under Research design, the lines "Research question" (or the aim of the project) and "Data"; the other lines are optional. List my datasets in data/README.md. Accept: no [choose] or [brackets] left in those places.

## Inbox (the agent may add ideas here but not start them)
