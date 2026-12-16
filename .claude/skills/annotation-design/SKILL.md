---
name: annotation-design
description: Set up annotation, by people or by LLMs - the paradigm (chosen by the researcher), guidelines and labels, a held-out evaluation set, a pilot, agreement, LLM runs, blind adjudication and the record of every label. Use when people or models will annotate, classify or code data, and before any prompt for classification is written.
---

# Annotation design

Annotation guidelines turn a concept into something that can be observed: they are the indicator, in the terms of section 6 of design-review's worksheets.md. The researcher therefore writes the label definitions, the rules and the hard cases. You set up the files and the tools, run what the researcher asks you to run, and report counts. Never write or suggest a definition, a label, a rule or the decision on a hard case.

Before you start, read "Questions about method" in AGENTS.md. If it is "at each stage", design-review's C3 (concepts) and C4 (indicators) should be answered or deferred; if C3.1 or C4.2 is open, ask it first, as a round of one. If it is "off" or "only when I ask", ask none of the questions that this skill names by ID, except B1 and B2, and work as follows:

- Leave out section 1, and delete the line about the paradigm from guidelines.md. Say nothing about this choice in your reply or in any file, not even that you left it out. Keep every annotator's label, and adjudicate (section 7) only if the researcher asks for one final label per item.
- If the label definitions are missing, ask the researcher for them in one plain sentence. Do not write or suggest any. The other [brackets] in guidelines.md and prompt.txt, including the sentence on the task, also stay for the researcher, unless notes/decisions.md has the text (section 2).
- Ask B2 (section 3) in the task that evaluates a model's labels. Until then, record the ids of the items used in a prompt, an example or the pilot in a file in data/processed/, and name that file in notes/decisions.md: these items cannot be used for the evaluation.
- Where the researcher has not chosen, use these defaults: a pilot of 50 items, as in the ellf evaluation template; the agreement measures that `agreement.py agree` reports; for an LLM, three runs per item and the majority label, as in Ocampo et al. Record each one when you use it or write it into a plan, as AGENTS.md says under "Working without questions about method".
- If no person has labelled any of the items that an LLM labels, say so when you report: its labels have not been compared with people's.

## 1. The paradigm

There are two kinds of annotation, and the researcher chooses one (design-review M6). There is no default. Record the choice and the reason in notes/decisions.md before any annotation starts. Set out what each option commits the project to:

- **Prescriptive.** The guidelines decide the correct label, and annotators apply them. Disagreement points to unclear guidelines or to errors; adjudication into one gold label is legitimate. The guidelines have to be detailed, and agreement measures how well they are applied. (Röttger et al. 2022, section 3.)
- **Descriptive.** The annotators' own perceptions are the data. Disagreement is part of the phenomenon. Who the annotators are matters, and should be recorded as far as consent allows; keep every annotator's label, report the distribution of labels, and do not evaluate only against a majority label. Agreement describes how subjective the task is, not the quality of the annotation. (Röttger et al. 2022, section 2; the Perspectivist Data Manifesto.)

Röttger et al. show the difference in their section 4: the same items, annotated under a descriptive and a prescriptive set-up, gave very different agreement. Ocampo et al. (2026) are an example of a prescriptive design for a task they call highly subjective, which also releases the labels of each annotator.

Set out the two options as above and recommend neither, not even conditionally. Do not point to anything in the project (the definition, the claim, the expected results, the guidelines, the agreement measure) as bearing on the choice: which features of the project matter is part of the researcher's decision.

In both cases, keep every annotator's label and every raw model response, so that the researcher can come back to the choice.

## 2. Files

Create `annotation/` in the project root from the templates in this folder: `guidelines.md`, `labels.json`, `prompt.txt` (only if an LLM will annotate), `judge-prompt.txt` (only if a model will judge disagreements). Fill in only what comes from AGENTS.md or notes/decisions.md (the concept, its source, the unit, the researcher's own definitions) and leave every [bracket] for the researcher. The label file uses the format of the templates of ellf, the annotation platform of the company Explosion, so that it also works there:

```json
{"LABEL": {"description": "...", "do_not_mark": ["..."], "examples": ["..."]}}
```

Items for annotation are JSONL, one per line: `{"id": "...", "text": "..."}` (or the ellf form, `{"text": ..., "meta": {"id": ...}}`). Write them with a numbered script in code/, from data/raw/ to data/processed/, with a seed for any sampling.

Each version of the guidelines and labels that is used for annotation is committed (or, if Commits is "the agent does not commit", the researcher commits it) before the annotation starts, and the commit is recorded with the labels it produced.

## 3. Evaluation set first (design-review B2)

Before any prompt is tried or tuned, the researcher decides which items are held out for evaluation, and they are labelled by people. Ask B2 if it is open. It is a blocking question, so run no evaluation until it is answered. Record the held-out ids in a file in data/processed/ and in notes/decisions.md. Never show held-out items, or their labels, in a prompt, an example or a pilot.

## 4. Pilot

Ask for the pilot size and the criterion for revising the guidelines (M12). The ellf evaluation template uses a pilot of 50 texts, labelled blind, before the main annotation.

1. `python code/tools/agreement.py sheet <pilot items> --out annotation/pilot_<name>.csv --shuffle` for each person who annotates. Each fills in `label`, and `note` where they hesitated.
2. The researcher puts the filled sheets in data/raw/annotations/ unchanged. Then `agreement.py collect` writes them to data/processed/annotations/ as JSONL.
3. Report: `agreement.py counts` and, with two or more annotators, `agreement.py agree`. List the notes grouped by label. Do not interpret them; the researcher revises the guidelines.
4. Pilot items are not used later to evaluate anything.

## 5. Agreement

Ask M4 (which coefficient) if it is open, and M7 once M4 is answered. `agreement.py agree` reports, per pair, the items in common, percent agreement and Cohen's kappa, and, for all annotators together, Krippendorff's alpha for nominal labels, which allows missing labels. For continuous scores, an intraclass correlation is needed instead (Experimentology 8.1.2); write a script for it in code/. Report the number of items behind every figure, and the labels used fewer than five times.

## 6. LLM annotation

Before anything is sent:

- design-review B1 must be answered for the dataset, and data-management run if the service is new. `code/tools/llm_call.py` reads "AI services allowed" in data/README.md and refuses a server that is not allowed.
- Ask M10 (runs, models, prompts) if it is open and, once it is answered, M11 (human labels to validate the model) and P9 (model and prompt fixed in advance, or reported across), before the main run. Do not recommend numbers. The sources report the following. Ocampo et al. used three runs per item with a majority vote, and only open-weight models, which can be rerun later. Baumann et al. found that conclusions often change with the model and the prompt, and that an analysis of a hundred human labels gave a false positive in about 10% of the cases, against 30 to 38% with LLM labels alone or mixed with human labels without a statistical correction.
- Run `llm_call.py` with `--estimate` first, which gives the number of requests and tokens. If the service costs money, check the budget in Project choices.
- Run it with `--dry-run`, which shows the first request, and show that to the researcher.
- Run a pilot with `--max-items`, then the full run. Each run goes to its own folder in results/runs/ (experiment-run).

Then `agreement.py from-run <run folder> --name <model>` gives the labels of each run and the majority, and prints how often the runs agree; report that as the run-to-run variation. Do not guess the label of a response that has no recognisable one; report how many such responses there are.

## 7. Disagreements and adjudication

Compare the LLM with people on the evaluation set: `agreement.py agree`, then, if the paradigm allows adjudication:

```
python code/tools/agreement.py sample <label files> --a <person> --b <model> --items <items> \
    --out annotation/judge_blind.jsonl --key data/processed/annotations/judge_key.jsonl \
    --disagreements 150 --random 50 --seed 0
```

The blind file shows each disagreement with the two labels in random order and without their source, plus a random sample without labels to estimate accuracy (the method of the ellf evaluation script; the blind judge follows Ocampo et al. 2026, section 3.2). The judge is a person (`agreement.py sheet annotation/judge_blind.jsonl`, which adds an options column) or a model (`llm_call.py` with `annotation/judge-prompt.txt`, which uses `{options}`, and `--labels annotation/labels.json`, so that items of the random sample are offered every label). Keep the key away from the judge.

Adjudicated labels are new files in data/processed/annotations/, with the judge and the reason; the original labels stay as they are. In a descriptive design, disagreements are reported, not adjudicated.

## 8. Tools for people

A spreadsheet from `agreement.py sheet` is enough for a pilot and for single labels. For spans, relations or many annotators, the researcher chooses a tool. From their documentation (checked 10 December 2026; not tested with this template):

- Potato: GPL-3.0, installed with pip, one file per annotator, agreement statistics, an adjudication role, and a setting to keep data on the local machine.
- INCEpTION: Apache-2.0, needs Java 21, agreement, curation with annotators anonymised.
- Label Studio: Apache-2.0; imports JSONL only from cloud storage.
- ellf (Explosion): a paid platform; its free Solo plan runs a local cluster on the user's machine, so check B1 for where the data and any model calls go.

With any tool, export every annotator's labels, keep the exports unchanged in data/raw/annotations/, and convert them by a numbered script to the long format of `agreement.py` (`{"id", "annotator", "label"}`).

## 9. Record

Record the following for data/README.md and the paper, and for a datasheet if the labels are released (design-review R7):

- the paradigm and the reason for it;
- the version of the guidelines (commit);
- who annotated (role and training, as far as consent allows), and how many items each;
- agreement, with the number of items behind it, and the label distribution;
- for models: the model and version, the server, the prompt files with their hashes, runs, settings and dates (llm_call.py writes these into the run folder);
- how disagreements were handled.

Draft the descriptions of what was done, marked [draft: agent]; the researcher writes the reasons.

## Sources

Röttger et al. 2022; the Perspectivist Data Manifesto; Ocampo et al. 2026; Baumann et al. 2025; Experimentology ch. 8; ellf templates. Full references in `.agents/skills/design-review/sources.md`, with three items on agreement and disagreement from the manifesto's reading list.
