---
name: analysis-plan
description: Help the researcher write the analysis plan in notes/analysis-plan.md, or a preregistration, item by item, by asking questions; then freeze it and keep the record of deviations. Use when the researcher writes an analysis plan or a preregistration, when a task tagged [plan] starts, and whenever an analysis departs from a frozen plan.
---

# Analysis plan

The researcher writes the plan. You ask for each item in turn, point out what is missing, and keep the record. Never write the content of an item, and never suggest which analysis, model, threshold or sample size to choose. If the researcher asks what the options are, lay them out with their advantages and disadvantages, citing `.agents/skills/design-review/sources.md`, and leave the choice to them.

## Writing the plan

1. Read AGENTS.md (research design, Expected results, How I might be wrong), notes/decisions.md and notes/design-review.md.
2. Take the items of notes/analysis-plan.md in order. For each, ask the matching design-review questions that are still open, at most three at a time, in the form that design-review gives in its section 4 (the question, its explanation, what goes wrong if it stays open, the source and the four replies):

   | Item | Questions |
   |---|---|
   | 1 Data already collected or seen | P1 |
   | 2 Hypotheses or expected results | C6.1, C6.4 |
   | 3 Outcome measures | M1, M5 |
   | 4 Conditions or comparisons | C5.4, D4 |
   | 5 Analyses | P4, P5, P6 |
   | 6 Exclusions | P7 |
   | 7 Sample size and stopping rule | P3 |
   | 8 Forks in the pipeline | P2 |
   | 9 Models and prompts | M10, P9 |
   | 10 Metrics and validation | B2, P8 |

   If "Questions about method" in AGENTS.md is "off" or "only when I ask", do not use this table. Ask for each item in one plain sentence, based on the text in brackets under its heading in notes/analysis-plan.md, at most three items at a time.

   Otherwise, a question waits until those it depends on are answered (design-review, section 3), whatever the order of the table: C6.4 comes after C6.1, P8 after B2, P9 after M10, and P6, in item 5, after P2, in item 8.

3. The researcher writes the answer into the item, or tells you the words to write. If an item does not apply, it says "not applicable:" and the reason.
4. Check the items against each other, and report mismatches as questions: an outcome in 3 with no analysis in 5; a comparison in 4 that the model in 5 does not include; an exclusion rule in 6 that depends on the outcome; a sample size in 7 without a reason.

## Freezing it

When the researcher says that the plan is final, write the date and the commit on the line "Frozen on" in notes/analysis-plan.md (if Commits is "the agent does not commit", ask the researcher to commit first and give you the hash). If the plan is preregistered, the researcher submits it; record the link. From then on, do not edit the plan. Changes go into the table "Deviations from the plan" at the end of that file.

## After freezing

- Every analysis is labelled planned (it is in the plan) or exploratory (it is not), in the code comments and in notes/decisions.md.
- When a task would depart from the plan (another model, another exclusion rule, another metric), stop and tell the researcher before running it. If they go ahead, add a row to "Deviations from the plan": the date, what changed, why (in the researcher's words), and which result it affects.
- An exploratory analysis is logged in notes/decisions.md whether or not it found anything.

Sources: Experimentology ch. 11, 11.1 and 11.3 with Table 11.1; Baumann et al. 2025 on fixing models and prompts in advance. Full references in `.agents/skills/design-review/sources.md`.
