# Board

One line per task: an ID, a stage, who does it ([me] or [agent]), what to do, and how I will check it ("Accept:"). A task for the agent needs a check I can do without the agent: a number, a file, a sample counted by hand. If I cannot check it yet, the task is [me] and I learn it first.

Stages: [design], [data], [annotation], [plan], [analysis], [report]. At the first task of each stage the agent asks its questions about method (design-review), unless Project choices in AGENTS.md says otherwise. A task waits until the lines of the research design that it needs are filled in (AGENTS.md, "The design comes first").

## To do

- [ ] T5 [annotation] [agent] Run the LLM annotation of data/raw/exit_survey/answers.jsonl with code/tools/llm_call.py (--dataset data/raw/exit_survey/) on the server in .env, an external API that is free for this project: my labels and prompt in annotation/, three runs per answer, in a new folder under results/runs/. No evaluation yet. Accept: the run folder has responses.jsonl, config.json and README.md; 36 responses.
- [ ] T6 [analysis] [me] Read the labels of the first batch next to the answers.

## Doing

## Done

- [x] T0 [me] Copy the template, put it under git.
- [x] T1 [design] [me] In AGENTS.md, fill in the title, the researchers, Project choices, Conventions and, under Research design, the lines "Research question" (or the aim of the project) and "Data"; the other lines are optional. List my datasets in data/README.md. Accept: no [choose] or [brackets] left in those places.
- [x] T3 [data] [me] Put the first batch of answers in data/raw/exit_survey/, with a row in data/README.md.
- [x] T4 [annotation] [me] Write annotation/labels.json and annotation/prompt.txt.

## Inbox (the agent may add ideas here but not start them)
