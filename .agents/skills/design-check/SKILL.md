---
name: design-check
description: Check an analysis or a results file against the research design in AGENTS.md before anyone interprets it, top-down - claim and question, concept and indicator, data and comparison, analysis, reproducibility - and stop at the highest level that fails. Use when a task produces results, when the researcher asks whether a result holds, and before any conclusion is written.
---

# Design check

Read the research design in AGENTS.md, notes/decisions.md, notes/design-review.md, notes/analysis-plan.md if it exists, and the results and code the researcher names. Do not fix anything, and do not interpret the results. IDs such as C2.2 and M5 refer to questions of design-review (see Skills in AGENTS.md); you do not need to open them for this check.

## Levels

Check from the top. A level fails when you have at least one finding for it (see Findings). When a level fails, report its findings and stop, because the findings below it would change once it is fixed. Report nothing from the levels below, not as a finding, a note or a question, even when it seems important: name the levels you did not reach, not what you noticed in them.

If "Questions about method" in AGENTS.md is "off" or "only when I ask", the research design may have empty lines (still in [brackets]). An empty line is not a finding, and you do not ask the researcher to fill it in. Check what the lines that are filled in allow, and go on to the next level; at the end of the report, say what you could not check because a line is empty. The same holds for a point that only an empty line could settle, for example whether a text that occurs twice counts once when "Unit of analysis" is empty: name it at the end, and make no finding or question of it. Only an empty line lets you go on: when a level fails, stop there as above, and leave out everything you noticed in the levels below.

1. **Claim and question.** Does the analysis answer the research question as worded, and the kind of question it is (design-review C2.2)? Does any summary go beyond it: causal verbs with descriptive data, "all", a whole genre, language or "LLMs" when the data cover one case or one model?
2. **Concept and indicator.** Does the indicator measure the concept as defined in AGENTS.md? Name one case the indicator counts that it should not, and one it leaves out, from the data if you can. Are the scoring rules, thresholds and labels those that notes/decisions.md or the analysis plan recorded before the results (M5, P9), or were they changed? If they were changed, is the change recorded as a deviation from the plan, with its reason?
3. **Data and comparison.** Are the groups comparable (length, period, genre, language, source, annotator, model)? What was dropped at each step, how much, and why? Is any held-out data used without the task saying so (B2)?
4. **Analysis.** Are the known sensitivities of the method checked, with the result of each check shown (a number, a table or a plot) and not only a warning? For texts, length, tokenisation, spelling variation, language and OCR errors; for samples, size and selection; for models used as instruments, prompt wording, model version and run-to-run variation (M10, A8); for any library, its defaults. Are effect sizes given with their uncertainty, and are the groups large enough for the comparison? Is the analysis done at the level that the claim is about, such as texts or authors (A5)? Is each analysis labelled planned or exploratory (P10)? Which rival explanation is not ruled out (C6.4)?
5. **Reproducibility.** Can the results be regenerated with the commands in README.md, or are they in a run folder with its configuration? Are data sources in data/README.md? Are model names, versions, prompts and dates recorded?

## Findings

Give at most five findings, the most serious first. Each says:

- where: file and line, table cell, or figure;
- what is wrong, in one or two sentences;
- what it costs: which conclusion it would change, or what a reviewer would say. If it costs nothing, leave the finding out. Before you write that the order of the groups or the direction of a difference changes, compare the numbers one by one;
- what would settle it: a check, a count, a question for the researcher.

Where the researcher's answers in notes/decisions.md bear on a finding, say so; if a declined or deferred design-review question bears on it, name its ID.

When a result calls the design into question, ask whether it calls for a change in the indicator or in the concept (worksheets.md, section 6, in design-review). If the researcher changes a definition, design-review marks the dependent questions "to revisit".

Before you answer, look at each finding again and delete it if its point is listed under a level below the one that failed. For example, small groups and missing uncertainty are points of level 4.

## The report

The researcher has to know that the report is not a full list of problems. Open it with a short notice, before the findings, that says:

- which level failed, and that the problems below are the ones to settle first;
- which levels you have left for later, by number and name only, and why: they have lower priority, and settling the first problems may change them;
- that those levels have not been passed, so there may be problems in them too, and that the researcher should run design-check again once the first problems are settled.

For example: "The check stops at level 2 (concept and indicator). This report has only the problems to settle first. I have left level 3 (data and comparison), level 4 (analysis) and level 5 (reproducibility) for later, because they have lower priority and may change once these problems are settled. They may have problems too, so run design-check again then."

Do not say in the notice, or anywhere else, what you noticed in those levels. If the level that failed has more than five findings, say how many you have left out. If no level fails, say that all five levels were checked and that nothing is left for later.

After the findings, add one line on what else you did not check: any file you did not open, and what you could not check because a line of the research design is empty. Then ask at most three questions; with "Questions about method" at "off" or "only when I ask", none of them is about an empty line. Do not propose conclusions.
