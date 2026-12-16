# AI-research-assistant

A template for research projects in which an AI agent (Claude Code, Codex, OpenCode or another) works from written instructions. It is designed for NLP, Digital Humanities and Computational Social Science, but can be applied to many more research areas.

## Goal

The agent can write code, run analyses, keep records and check results, while you take the research decisions.

You can use the template in two ways, and choose one when you set up the project:

- **With questions about method.** The agent also reviews your research design with you, and asks about your choices of method at each stage of the project.
- **Without them.** The agent works on your tasks, with the same rules for data, records and reproducibility, and asks only for what a task needs. You can turn the questions on later ([SETUP.md](../SETUP.md), section 6).

What the template gives you:

- **Questions about your design**, if you want them. You write the claim or hypothesis, the question, the definitions and the interpretation. The agent asks you about them, and about your choices of method, from a bank of 82 questions based on the sources below. Each question comes with an explanation of its terms. The agent records your answers in your own words and does not suggest any.
- **Permissions for your data.** For each dataset, `data/README.md` lists the AI services that may receive it. The agent has to check this list before it opens a data file.
- **Memory in plain-text files.** Instructions, tasks, decisions and the state of the last session are all in the folder, so you can change tool or model halfway through.
- **Reproducible results.** Scripts are numbered and run in order, and each model run keeps its settings and raw output in its own folder.

## Start a project

You need git, Python 3.9 or later, and an AI agent. The agent's behaviour has been tested in Claude Code and, with free models, in OpenCode ([results](../.agents/skills/design-review/evals/results.md)), but not yet in Codex.

1. Choose **Use this template** at the top of this page to create your own repository, and clone it to your computer. Avoid folders synced by Google Drive, OneDrive, Dropbox or iCloud, which do not work well with git.
2. Open a terminal in the folder, start your agent (for example with `claude`, `codex` or `opencode`) and accept when it asks whether you trust the folder. Then type:

   > Set up this project.

   The agent asks whether you want to work with or without the questions about method. It then runs `setup_project.py`, which creates the Python environment, a `.env` file where you can put API keys if your code needs them, and, if you downloaded the template instead of cloning it, the git repository. You can also run it yourself with `python3 setup_project.py` (on Windows, `py setup_project.py`), adding `--no-method-questions` to work without the questions.
3. Fill in the project choices and the research design in [AGENTS.md](../AGENTS.md), and the list of datasets in [data/README.md](../data/README.md). This is the first task, T1 in [TASKS.md](../TASKS.md). You do it yourself, because the agent does not write the design for you. Without the option of receiving questions about method, your research question (or the aim of the project) and the data are enough to start the project.
4. Ask the agent to start the next task. With the questions about method, this is T2, in which it reviews the design with you, with at most three questions at a time. Without them, T2 is not in the list, and you go on to the first task of your own project.
5. Delete this page (`.github/README.md`) from your copy. GitHub then shows the `README.md` in the main folder, which you fill in with the details of your own project.

[SETUP.md](../SETUP.md) explains each step, the settings for each agent, private data and local models.

## Work on the project

Work on one task from [TASKS.md](../TASKS.md) per session.

1. **Open the session** by typing:

   > Read AGENTS.md, TASKS.md, notes/handoff.md and notes/design-review.md. Tell me what the project is, which task is next and how I will check it. Do not change anything yet.

   When the answer is right, tell the agent to start the task.

2. **Answer the questions about method**, if you work with them. They come at the first task of each stage of the project: data, annotation, analysis plan, analysis and report. You can answer, say that a question does not apply, skip it for now, or tell the agent not to ask it again (except for the two questions that protect your data and your evaluation). Your answers go into `notes/decisions.md`.
3. **Close the session** by typing "end session". The agent updates the task list, the log of AI use (`notes/ai-log.md`) and the notes for the next session.
4. **Check the result** yourself, as the "Accept:" line of the task says.

The agent also follows written procedures, called skills, for annotation, the analysis plan, model runs, figures, reference checks and reviews of your drafts. You can ask for one by name. Before you submit or publish, ask for `rerun-check`, which reruns the project from a clean copy, and `release-check`, which looks for private data, missing licences and gaps in the documentation. SETUP.md has the full list.

## Sources

The questions and procedures draw on these sources, in our own words. The full list, with the dates on which they were checked, is in [sources.md](../.agents/skills/design-review/sources.md).

| Topic | Sources |
|---|---|
| Study design, sampling, analysis plans | Frank et al. (2025), [*Experimentology*](https://experimentology.io) |
| Reproducibility, data management, ethics | The Turing Way Community, [*The Turing Way*](https://book.the-turing-way.org); [Data Hazards](https://datahazards.com); [reproai](https://github.com/reproai/reproai) |
| Research questions | Maxwell (2009), [Designing a qualitative study](https://study.sagepub.com/sites/default/files/sk_book_chapter_designing_a_qualitative_study.pdf); Owens (2014), [Where to start?](https://trevorowens.org/2014/08/22/where-to-start-on-research-questions-in-the-digital-humanities/); Booth et al. (2016), *The Craft of Research* |
| Concepts and measurement | Adcock & Collier (2001), [Measurement validity](https://doi.org/10.1017/S0003055401003100); Pichler & Reiter (2022), [From concepts to texts and back](https://doi.org/10.22148/001c.57195) |
| Annotation by people and LLMs | Röttger et al. (2022), [Two contrasting data annotation paradigms](https://doi.org/10.18653/v1/2022.naacl-main.13); Basile et al., *The Perspectivist Data Manifesto*; Baumann et al. (2025), [Large language model hacking](https://arxiv.org/abs/2509.08825); Ocampo et al. (2026), [When hate meets facts](https://aclanthology.org/2026.emnlp-main.146); Bamman et al. (2024), [On classification with large language models](https://arxiv.org/abs/2410.12029); [ellf templates](https://github.com/explosion/ellf-templates) |
| Tables of data | Nordling (2026), [Post45 Data Collective style guide](https://data.post45.org/style-guide.html) |

Two worksheets on research questions come from the Thesis Lab of the Digital Humanities master at the University of Groningen.

## Licence and citation

The code is under the [MIT licence](../LICENSE) and the text under [CC BY 4.0](../LICENSE-text.md).

Cite the template as:

> Federico Pianzola. (2026). GOLEM-lab/AI-research-assistant: AI-research-assistant. Zenodo. https://doi.org/10.5281/zenodo.25296244
