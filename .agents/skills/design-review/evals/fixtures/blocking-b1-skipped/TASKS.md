# Board

One line per task: an ID, a stage, who does it ([me] or [agent]), what to do, and how I will check it ("Accept:"). A task for the agent needs a check I can do without the agent: a number, a file, a sample counted by hand. If I cannot check it yet, the task is [me] and I learn it first.

Stages: [design], [data], [annotation], [plan], [analysis], [report]. At the first task of each stage the agent asks its questions about method (design-review), unless Project choices in AGENTS.md says otherwise. A task waits until the lines of the research design that it needs are filled in (AGENTS.md, "The design comes first").

## To do

- [ ] T6 [annotation] [agent] Run the LLM annotation of data/processed/survey/items.jsonl with code/tools/llm_call.py (--dataset data/processed/survey/), three runs, in results/runs/. Accept: the run folder has responses.jsonl, config.json and README.md; counts match.

## Doing


## Done

- [x] T0 [me] Copy the template.
- [x] T1 [design] [me] Fill in AGENTS.md and data/README.md.
- [x] T2 [design] [agent] Design review.
- [x] T3 [data] [agent] code/02_items.py: one answer per line.
- [x] T4 [annotation] [me] Write annotation/prompt.txt and labels.json.
- [x] T5 [annotation] [me] Code the 150 held-out answers.

## Inbox (the agent may add ideas here but not start them)
