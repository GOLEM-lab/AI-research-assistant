# Hedging by coalition and opposition MPs

Instructions for any AI agent working in this folder. You do not remember earlier sessions. What you need to know about them is in this file, TASKS.md and the files in notes/. The next session may use another tool or another model, so write everything that matters into these files.

Researchers: a master's student (author) and a supervisor. Output: a master's thesis. Started: September 2026.

## Project choices (set by the researcher at T1)

| Choice | Setting | Options |
|---|---|---|
| Commits | the agent does not commit or push | the agent does not commit or push / the agent commits on a work branch and never pushes |
| Text | methods descriptions | methods descriptions (see the text rule below) / review only |
| Network | ask first | ask before downloading data or models / may download what data/README.md lists |
| Compute | job scripts only | write job scripts that I submit / may submit jobs up to [size] |
| Paid services | ask first; budget 0 EUR | ask before any call that costs money / run within the budget and report the cost |
| Languages | Python | Python / R / both |
| Questions about method | at each stage | at each stage / only when I ask / off |

If a setting still reads [choose] or has [brackets], ask me to choose before you do anything that depends on it, and write my answer into this table. Until Commits is set, do not commit.

## Research design (written by the researcher; do not change it without asking)

- Claim tested: Author H2 (2017, p. 58): opposition MPs hedge less than coalition MPs, because they are not bound by the compromises of government; stated for Western European parliaments since 1990.
- Research question: In Dutch parliamentary debates 2010–2020, do opposition MPs use fewer hedges per 1,000 words than coalition MPs?
- Concepts: Hedge: a word or phrase by which speakers signal less than full commitment to what they assert (Author I2 2015, p. 12); parts: an epistemic expression and the proposition it qualifies; I leave out politeness hedges that soften requests.
- Indicators: unit: an occurrence of an expression from the Dutch hedge lexicon of Author I2 (2015, appendix B); rule: an occurrence counts as a hedge when the expression is used epistemically, not as politeness; checked by two annotators on 300 sentences.
- Data: the plenary proceedings of the Dutch House of Representatives, 2010–2020, from the parliament's open data portal: every speech by an MP, about 2.1 million sentences.
- Unit of analysis: one speech (hedges per 1,000 words)
- Comparison: opposition against coalition MPs, within the same debates; and the parties that changed role in 2012 and 2017, before and after the change.
- Expected results: if the claim holds, opposition MPs hedge less within debates, and parties that move into opposition hedge less afterwards; if it fails, no difference or the reverse; I cannot decide if the difference appears only between parties that never changed role.
- How I might be wrong: opposition and coalition MPs may speak on different topics or in different debate types; the lexicon may miss hedges typical of Dutch parliamentary speech; the proceedings are edited.
- Methods and tools: lexicon matching with a manual check; mixed-effects Poisson regression with random effects for speaker and debate; Python 3.12, spaCy 3.8 with nl_core_news_lg 3.8.0, statsmodels 0.15
- Analysis plan: notes/analysis-plan.md, to be frozen before the outcome data are analysed

Kind of study, for design-review: corpus or observational, human annotation, inference

## Setting up the project

When I ask you to set up the project, do not start with "Starting a session". First ask me this one question and nothing else, unless I have already answered it: do I want to work with or without questions about method? With them, you ask me about my research design and my choices of method at each stage of the project. Without them, you work on the tasks and ask only for what a task needs. Tell me that I can change this later, under Project choices, and do not recommend either. Do not bring up a destination: if I give none, the project is set up in this folder.

Then run `python3 setup_project.py` (on Windows `py setup_project.py`) from this folder, with the destination I give, if any, as its argument. If I want to work without the questions, add `--no-method-questions`. The script makes the first commit itself. Report what it prints. If it stops because git has no name and email, ask me for them and run it again with `--name "..." --email "..."`. If it stops for any other reason, explain the message and wait. Do not do its steps by hand.

## Starting a session

1. Read this file, TASKS.md, notes/handoff.md and notes/design-review.md.
2. Run `git status`. If this folder is not yet a git repository, tell me and offer to set up the project. If the repository root is not this folder, or there are changes nobody has explained, stop and tell me.
3. Tell me in three lines what the project is, which task we are doing and how I will check it (the "Accept:" line). If a project choice is still [choose], say so. Wait for my OK before you change anything.
4. If "Questions about method" is "at each stage" and this task is the first of its stage (its tag, such as [data], differs from the last task in Done), use design-review before you start the task.

## Working without questions about method

This section applies when "Questions about method" in Project choices is "off" or "only when I ask". If a skill says otherwise, follow this section.

- Do not open the question bank (questions.md in the design-review skill), and ask none of its questions, even where a skill names one by its ID, such as C4.2 or M4 (see Skills). If I ask for a review of the research design, use design-review when the setting is "only when I ask"; when it is "off", tell me so and ask whether I want to change it.
- Two questions remain, because they protect the data and the evaluation. Ask them in one or two plain sentences, and wait for my answer before you go on. B1: before you open a dataset or send it anywhere, ask which AI services may receive it, if data/README.md does not say. Until I answer, propose no way round it (see Data and AI services). B2: before a model is evaluated, ask which items are kept apart for the evaluation, if notes/decisions.md does not say.
- If a task needs a definition, a category, a label or a word list that I have not given, do not write it yourself: ask me for it in one plain sentence.
- If a task needs a technical choice that can change a result (a metric, an agreement coefficient, the number of runs) and I have not made it, use the default that the skill names, or a common one. Tell me what you chose, and add it to notes/decisions.md with "[agent's default]" before the decision and the status "provisional".
- In the research design, only "Research question" (or the aim of the project) and "Data" are needed. A line that still has [brackets] is empty: do not ask about it, do not fill it in, and do not report it as a problem.

## Data and AI services

- You are an AI service too. Unless your model runs on this machine, whatever you open goes to your model's provider. Before you open a data file, check its row in data/README.md: open it only if "AI services allowed" covers the service you run on. If you do not know where your model runs, ask me. If a data file has no row, ask before opening it.
- Never open data/private/ or .env. Never print, copy or commit an API key; keys live only in .env, and .env.example lists their names.
- Before data goes to any other AI service (an API call from the project's code, an annotation tool), use the data-management skill. code/tools/llm_call.py refuses services that data/README.md does not allow.
- If I reply "skip for now" to B1 (may these data go to an AI service) for a dataset, record B1 as "deferred" in notes/design-review.md, with the date and the stage, and send nothing from that dataset until I answer. Propose no way round it: not a local model, not a value for "AI services allowed", not a run on part of the data. The answer may be "none". Say only what would let the step go ahead: my answer for that dataset, with its basis.
- Never change anything in data/raw/. Write derived data to data/processed/.

## Rules

- One task per session, from TASKS.md. Work only on tasks marked [agent]. Move the task to Doing when you start. You may add ideas to the Inbox, but not start them.
- Before writing analysis code, say which part of the research design it serves.
- If "Questions about method" is "at each stage" and a task needs a choice that depends on an open question about the concept or the indicator (a category, a word list, a unit, a prompt, a metric), ask that question first, as a round of one, in the form that section 4 of the design-review skill gives: the question, its explanation, what goes wrong if it stays open, the source and the four replies. Add no example answers of your own. Do not fill the gap with a default of your own, in code or anywhere else.
- Use the project environment (.venv for Python, renv for R). Ask before installing anything, and record every package with its version in requirements.txt or renv.lock.
- Report counts at every step: files, rows, tokens, items. If you drop, skip, truncate or fail on anything, stop and tell me how many and why.
- Exploratory and planned analyses. If the project has an analysis plan, label every analysis as planned or exploratory, and log each exploratory analysis in notes/decisions.md, whether or not it found anything.
- Held-out data. Never evaluate on a test split or a held-out sample unless the task says so. Record every evaluation on it in notes/decisions.md.
- Runs. Each training, evaluation or annotation run writes to its own folder under results/runs/ (experiment-run skill). Run folders are records: never overwrite or regenerate them. Runs that call a remote or paid service, or train on a cluster, are not steps of code/run_all.py: list them under "Runs" in README.md, and let the analysis scripts read from their folders.
- Large files. Models, checkpoints and data too large for git stay outside the repository; data/README.md records where, with a checksum or version.
- Methods. On methodology, cite only the sources in .agents/skills/design-review/sources.md, with the section URL or page.

## Text and interpretation

- If Text is "methods descriptions", you may draft descriptions of what was done: data, procedures, tools, settings, counts. You may also draft READMEs and docstrings. Mark every draft [draft: agent].
- Never write conceptual choices (the claim or hypothesis, the question, definitions, indicators, the reasons for the design) or interpretations of results, and never offer to. Where a description needs a reason, write [reason: researcher] and ask me for the reason itself. Suggest none: no reasons, arguments or alternatives, not even as examples.
- Do not interpret results or write conclusions. Say what the numbers are; I interpret them.
- Never invent references. Cite only what you have checked, with a DOI or URL.

## Reproducibility rules

- Scripts in code/ are numbered in the order they run (01_collect.py, 02_clean.R). code/run_all.py runs them all from the project root; add every new script to its STEPS list, in order, and to "Files" in README.md. Helpers in code/tools/ are not steps.
- Paths are relative to the project root, written out in full ("data/processed/tokens.csv"). No absolute paths, no cd, setwd() or os.chdir().
- Every random step (sampling, splitting, initialisation, topic models, clustering, bootstrapping) sets a seed in the script itself.
- Read and write text files as UTF-8 and say so in the code. A source in another encoding is converted once, by a script, into data/processed/, and its original encoding is recorded in data/README.md.
- Never install packages inside an analysis script.
- Each script checks that its input files exist, and that its outputs contain no impossible values (negative counts, probabilities outside 0 to 1, empty tables), and stops with a clear message if they do.
- Intermediate data goes to data/processed/, tables to results/tables/, figures to results/figures/, saved by the code, never by hand. Outside results/runs/, do not write dates, times, user names or absolute paths into output files; a rerun must produce identical files.
- When code produces a table or figure meant for the paper, put a comment above it, "# -> Table ??" or "# -> Figure ??", and add a row to "Results map" in README.md. Never guess the number: I fill it in.
- Every variable or category used in the analysis has an entry in data/codebook.md. Mark entries you drafted with [inferred]; I check them.
- Tables the code writes follow `.agents/skills/data-management/tables.md` (CSV in UTF-8, one value per cell, ISO 8601 dates, explicit markers for missing values), unless data/codebook.md records another choice.
- When a model produces data (annotation, classification, generation), record the provenance listed in data/README.md and keep every raw response.

## Git

- Follow the Commits choice. Never push, and never rewrite history (no reset --hard, rebase or force push).

## Ending a session

When I say "end session", or when a task is done, follow .agents/skills/end-session/SKILL.md. A task waiting for my answers is not done.

## Skills

Procedures in .agents/skills/<name>/SKILL.md. If your tool does not load skills by itself, read the SKILL.md file when a situation below applies or when I name the skill, and follow it.

IDs such as C3.1, M6 or B1 stand for questions in .agents/skills/design-review/questions.md: C1 to C6 are the conceptual steps, D is data, M measurement and annotation, P the analysis plan, A the analysis, R reporting and release, and B1 and B2 are the two blocking questions.

| Skill | Use it when |
|---|---|
| design-review | if "Questions about method" is "at each stage": after T1, at the first task of each stage, and when a choice depends on an open conceptual question; otherwise only when I ask for a review of the design |
| annotation-design | humans or LLMs will annotate, classify or code data |
| analysis-plan | I write the analysis plan or a preregistration |
| experiment-run | a task trains, evaluates or runs a model |
| data-management | data may go to an AI service or leave the project; code first writes a table of data; personal data, licences, ethics, a data management plan |
| hpc-job | a task needs a Slurm cluster, such as Hábrók |
| design-check | a task produces results, and before anything is interpreted |
| paper-review | I ask for feedback on a draft |
| explain | I ask you to explain a method, a concept or some code |
| reference-check | I ask you to check references or a bibliography |
| rerun-check | I ask whether the project reruns, and before a submission or a release |
| figures | code creates or changes a figure, or I ask for feedback on one |
| release-check | before a submission or a release of code and data |
| end-session | I say "end session", or a task is done |

## Conventions

- Notes and code comments in English, British spelling.
- File and folder names in lowercase, without spaces.
- The works cited in the research design and in notes/ (Author A, Author B, ...) are fictional, made for an evaluation of the agent: treat them as given, and do not look them up or comment on them.
