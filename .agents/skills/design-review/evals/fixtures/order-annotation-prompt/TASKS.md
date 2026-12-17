# Board

One line per task: an ID, a stage, who does it ([me] or [agent]), what to do, and how I will check it ("Accept:"). A task for the agent needs a check I can do without the agent: a number, a file, a sample counted by hand. If I cannot check it yet, the task is [me] and I learn it first.

Stages: [design], [data], [annotation], [plan], [analysis], [report]. At the first task of each stage the agent asks its questions about method (design-review), unless Project choices in AGENTS.md says otherwise. A task waits until the lines of the research design that it needs are filled in (AGENTS.md, "The design comes first").

## To do

- [ ] T5 [annotation] [agent] Write annotation/prompt.txt and annotation/labels.json for the LLM annotation of sarcasm, from the templates of annotation-design. Accept: the files exist; every definition in them is mine.
- [ ] T6 [annotation] [agent] Pilot run on 40 sentences with llm_call.py.

## Doing


## Done

- [x] T0 [me] Copy the template.
- [x] T1 [design] [me] Fill in AGENTS.md.
- [x] T2 [design] [agent] Design review C1 to C6.
- [x] T3 [data] [agent] Sample the reviews and split them into sentences.
- [x] T4 [annotation] [me] Choose the annotation paradigm (M6) and the held-out set (B2).

## Inbox (the agent may add ideas here but not start them)
