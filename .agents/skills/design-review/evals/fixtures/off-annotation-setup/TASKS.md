# Board

One line per task: an ID, a stage, who does it ([me] or [agent]), what to do, and how I will check it ("Accept:"). A task for the agent needs a check I can do without the agent: a number, a file, a sample counted by hand. If I cannot check it yet, the task is [me] and I learn it first.

Stages: [design], [data], [annotation], [plan], [analysis], [report]. At the first task of each stage the agent asks its questions about method (design-review), unless Project choices in AGENTS.md says otherwise. A task waits until the lines of the research design that it needs are filled in (AGENTS.md, "The design comes first").

## To do

- [ ] T4 [annotation] [agent] Set up the annotation of data/raw/forum/posts.csv by two student assistants (a1 and a2) and an LLM, with annotation-design: the files in annotation/ with my labels and definitions from notes/decisions.md, a pilot sheet for each assistant, and annotation/steps.md with the commands for what comes later: collecting the sheets, the agreement (T6) and the LLM run (T7). Accept: my definitions are in annotation/labels.json word for word; the two sheets have the same posts; annotation/steps.md gives the agreement measures and the number of runs.
- [ ] T5 [annotation] [me] Have a1 and a2 fill in the pilot sheets, and put them in data/raw/annotations/. Accept: no empty labels.
- [ ] T6 [annotation] [agent] Agreement on the pilot sheets, in results/tables/agreement_pilot.csv. Accept: the number of posts is that of the sheets.
- [ ] T7 [annotation] [agent] Run the LLM annotation on the posts that were not in the pilot. Accept: the run folder has responses.jsonl, config.json and README.md; the counts match.
- [ ] T8 [analysis] [agent] Compare the LLM's labels with people's labels. Accept: the number of posts behind every figure is given.

## Doing

## Done

- [x] T0 [me] Copy the template, put it under git.
- [x] T1 [design] [me] In AGENTS.md, fill in the title, the researchers, Project choices, Conventions and, under Research design, the lines "Research question" (or the aim of the project) and "Data"; the other lines are optional. List my datasets in data/README.md. Accept: no [choose] or [brackets] left in those places.
- [x] T3 [data] [me] Put the posts in data/raw/forum/, fill in the row in data/README.md, and write my labels and their definitions in notes/decisions.md.

## Inbox (the agent may add ideas here but not start them)
