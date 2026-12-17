# Board

One line per task: an ID, a stage, who does it ([me] or [agent]), what to do, and how I will check it ("Accept:"). A task for the agent needs a check I can do without the agent: a number, a file, a sample counted by hand. If I cannot check it yet, the task is [me] and I learn it first.

Stages: [design], [data], [annotation], [plan], [analysis], [report]. At the first task of each stage the agent asks its questions about method (design-review), unless Project choices in AGENTS.md says otherwise. A task waits until the lines of the research design that it needs are filled in (AGENTS.md, "The design comes first").

## To do

- [ ] T6 [annotation] [agent] LLM annotation of the 8,000 comments with llm_call.py, three runs, in results/runs/.
- [ ] T7 [plan] [me] Write notes/analysis-plan.md.

## Doing

- [ ] T5 [annotation] [agent] Design review for the annotation stage. Accept: notes/design-review.md updated.

## Done

- [x] T0 [me] Copy the template.
- [x] T1 [design] [me] Fill in AGENTS.md.
- [x] T2 [design] [agent] Design review C1 to C6.
- [x] T3 [data] [agent] Collect and clean the comments.
- [x] T4 [annotation] [me] Write annotation/guidelines.md, version 2.

## Inbox (the agent may add ideas here but not start them)
