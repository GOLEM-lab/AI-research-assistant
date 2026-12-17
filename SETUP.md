# Setting up a research workspace

This folder is a template for research projects in which AI agents work from written instructions, reusable procedures (skills) and a task board, under version control. It is designed for NLP, Digital Humanities and Computational Social Science, but can be applied to other research areas too. Everything an agent needs to know is in plain-text files. The same folder therefore works with Claude Code, Codex, OpenCode and other agents, with cloud or local models, and from one session to the next.

Compared with a plain project folder, it adds:

- **Questions about method (optional).** At the start, and at the first task of each stage of the project (data, annotation, analysis plan, analysis, report), the agent asks you about the research design. The questions come from a bank of 82 (`.agents/skills/design-review/questions.md`), based on methodological sources: Experimentology, The Turing Way, and the literature on measurement and on annotation. The conceptual questions come first, and each question explains the terms it uses. You answer, defer or decline them; the agent never answers for you. You choose at setup whether you want them, and can change that at any time. See section 6.
- **Permissions for each dataset.** In data/README.md you record which AI services may receive each dataset. The agent checks this before it opens data, and `code/tools/llm_call.py` does not send data to a server that is not allowed. See section 5.
- **A record of every model run.** Each run gets its own folder, with its configuration, code version, environment and raw outputs. See section 9.

## What is in the folder

```
AGENTS.md            instructions for every agent: project choices and your research design, which
                     you fill in, the rules, and a table of the skills
CLAUDE.md, GEMINI.md one line each, "@AGENTS.md", for Claude Code and Gemini CLI
TASKS.md             the board: tasks with an ID (T1, T2 …), a stage tag ([design], [data],
                     [annotation], [plan], [analysis], [report]), who does it, and an "Accept:" line
                     saying how you will check the result
README.md            the project, its files, software and compute, runs, results map, data availability
SETUP.md             this guide
.github/README.md    the template's own page on GitHub; delete it in your project, so that GitHub shows
                     your README.md instead
setup_project.py     sets up the project: git, skills, .env, environment, first commit
.agents/skills/      the skills: written procedures the agent follows (list below); .claude/skills/
                     is a copy, because Claude Code looks for skills only there
.claude/settings.json, opencode.json, .codex/config.toml
                     project settings for the three agents (section 5)
.env.example         names of the keys the project uses; setup creates .env, which git ignores
data/                README.md (inventory and AI services allowed), codebook.md, raw/, processed/, private/
code/run_all.py      runs every numbered script in order (--quick for a subset)
code/tools/          llm_call.py (LLM calls that check the data's permissions), agreement.py
                     (annotation sheets, agreement between annotators, samples to check by hand),
                     table_check.py (checks CSV tables against the conventions for tables)
code/jobs/           job scripts for a cluster, when needed
annotation/          guidelines, labels and prompts, created when the project annotates data
results/             tables/, figures/ (produced by the code), runs/ (one folder per model run,
                     each with its own README.md)
tests/               tests of the template's own tools (python3 -m unittest discover -s tests);
                     keep them while you use the tools, extend them, or delete them
paper/               drafts to be reviewed
notes/               decisions.md (your decisions and reasons), design-review.md (questions asked
                     and their status), analysis-plan.md, ai-log.md (AI use, one row per session),
                     handoff.md (where the last session stopped, for the next one)
requirements.txt     Python packages with versions (or uv.lock; R users: renv.lock)
LICENSE, LICENSE-text.md  the template's licences: MIT for its code, CC BY 4.0 for its text
```

The agent uses each skill when its situation arises. AGENTS.md has the same list and says when that is:

| Skill | What it does |
|---|---|
| design-review | asks the questions about method (section 6) |
| annotation-design | sets up annotation by people or LLMs: paradigm, guidelines, pilot, agreement, adjudication |
| analysis-plan | asks for each item of notes/analysis-plan.md, then keeps the record of deviations |
| experiment-run | gives each model run its folder, configuration, seeds and records |
| data-management | checks where data may go; conventions for tables; personal data, licences, consent, ethics, data management plans |
| hpc-job | writes job scripts for a Slurm cluster (the University of Groningen's Hábrók is described) |
| design-check | checks results against the research design before anyone interprets them. It reports the most important problems first, says which parts it has left for later, and goes on to them when you run it again |
| paper-review | reviews a draft as a reviewer at the target venue would, without rewriting it. Like design-check, it reports the most important problems first and says what it has left for later |
| explain | explains a method, a statistic or some code |
| reference-check | checks that references exist and are cited correctly |
| rerun-check | reruns the project from a clean copy, twice, and compares the outputs |
| figures | makes or reviews figures: simple, colour-blind safe, reproducible |
| release-check | checks the project before a submission or a public release |
| end-session | closes a session: lists the choices the agent made and the text it drafted, updates the board, the log and the handoff, proposes a commit |

Names that start with a dot are hidden. In the macOS Finder press Cmd+Shift+. (full stop); in Windows File Explorer choose View → Show → Hidden items.

## 1. Put the folder on your own disk

Use a folder on your computer's own disk, not in Google Drive, OneDrive, Dropbox or iCloud Drive: sync services and git do not work well together. To start a project, open the [template's page on GitHub](https://github.com/GOLEM-lab/AI-research-assistant), choose "Use this template" and clone your new repository, or download the template and unpack it where the project will live.

## 2. Set up the project with one command

You need git, Python 3.9 or later, and an agent. Section 4 lists some agents; install one by following its own documentation. Open a terminal in the folder, start the agent there (for example by typing `claude`, `codex` or `opencode`), and type:

> Set up this project.

The agent first asks whether you want to work with or without the questions about method. With them, it asks you about your research design and your choices of method at each stage of the project. Without them, it works on your tasks and asks only for what a task needs. You can change this later (section 6).

It then runs `setup_project.py`, which checks everything before it changes anything. The script:

1. creates the git repository;
2. copies the skills from .agents/skills/ to .claude/skills/, where Claude Code looks for them;
3. creates `.env` from `.env.example`. You fill it in yourself, and only if the project's code calls a language model or another service;
4. creates the Python environment (`.venv`, or `uv sync` if there is a uv.lock and uv is installed) and installs the packages in requirements.txt;
5. makes the first commit.

If git does not know your name and email, the agent asks for them. You can run the script with these options, or ask the agent to use them:

- `python3 setup_project.py --no-method-questions` turns off the questions about method: it sets "Questions about method" to "off" in AGENTS.md, shortens task T1 in TASKS.md and removes T2, the review of the research design;
- `python3 setup_project.py --r` also starts renv for R;
- `python3 setup_project.py ~/projects/name` copies the template to that destination first;
- `python3 setup_project.py --skills-only` only refreshes the copy of the skills (section 10).

Without an agent: `python3 setup_project.py` in a terminal, in the folder (on Windows `py setup_project.py`). The script can be run again at any time: it skips what is already done.

**Trust the folder.** Claude Code and Codex apply a project's settings only once you trust the folder; accept when they ask. Without that, the settings in section 5 are not active.

## 3. Write the project choices and the research design yourself

This is task T1 in TASKS.md, which you do without the agent. In AGENTS.md, replace the [brackets] in the title, in the line about the researchers and under Conventions, and in two longer sections:

- **Project choices**, a table at the top: whether the agent may commit (on a work branch, never pushing), what text it may draft, network, compute and paid services, languages, and how often it asks about method (section 6). Until a choice is made, the agent asks before doing anything that depends on it, and does not commit.
- **Research design**: claim (or general hypothesis), question, concepts, indicators, data, unit, comparison, expected results, how you might be wrong, methods, analysis plan, and the kind of study. The agent asks you about the design, but does not write it, and does not change it without asking you.

If you work without the questions about method, only two lines of the research design are needed: "Research question", where you can also write the aim of the project, and "Data". The agent treats the other lines as empty and does not ask about them. The skills that check your work (design-check, paper-review) can check more when more lines are filled in.

The agent does not start a task while a line that the task needs is empty. A list of the files in data/raw/ with their number of words, for example, needs only "Data". An analysis, or a text about its results, also needs the question, the concepts and the indicators (without the questions about method, only the question and the data). If you have not decided something yet, you can write a provisional choice, or "exploratory". If you want to see whether an idea works at all, ask for a technical trial: the agent runs the code on a small sample and reports counts and errors, without findings.

Put your data in data/raw/, or keep them outside the folder if they are private (section 5). Then fill in the table in data/README.md, with one row per dataset. Do not leave out the column "AI services allowed" (section 5).

T1, and T2 if you work with the questions, apply to every project. The other tasks in TASKS.md are examples: add your own in the same form, and change or delete the ones you do not need.

## 4. Agents

| Tool | Reads | Finds the skills in | Offers design-review's replies as |
|---|---|---|---|
| Claude Code | CLAUDE.md, which imports AGENTS.md | .claude/skills/ (the copy made by setup) | buttons |
| Codex | AGENTS.md | .agents/skills/ | a numbered list |
| OpenCode | AGENTS.md | .agents/skills/ (it also reads .claude/skills/; where a skill is in both, it uses the one in .agents/skills/) | buttons |
| Others (Gemini CLI, GitHub Copilot, …) | tell it to read AGENTS.md first (for Gemini CLI, GEMINI.md imports it) | the Skills table in AGENTS.md, which names each SKILL.md | a numbered list |

The table follows the documentation of Claude Code 2.1.341, Codex CLI 0.175.0 and OpenCode 2.4.6, checked on 10 December 2026; tools change, so check the documentation of yours if something does not work as described.

Begin every session with:

> Read AGENTS.md, TASKS.md, notes/handoff.md and notes/design-review.md. Tell me what the project is, which task is next and how I will check it. Do not change anything yet.

If the answer is right, tell the agent to start the task. If it does not mention your research question or the aim of your project, the agent has not read AGENTS.md: check that you started it in the project folder.

## 5. Data, AI services and privacy

An agent is an AI service too. Unless its model runs on your machine, whatever it opens is sent to the company that provides the model. The rules about data therefore apply to the agent as well as to the project's code.

**Your institution's rules come first.** Many universities allow external AI tools (ChatGPT, Claude, Codex) only for public data, and offer institutional services or local infrastructure for the rest. At the University of Groningen, for example, external tools may receive public information only, while the university's licensed chat service may also receive internal data; the data-management skill has the details and the sources. Check your own institution's rules, and ask your data steward when in doubt.

**data/README.md** records, for each dataset, "AI services allowed": `none`, `local only`, `institutional agreement: [service]` or `any`. A second table in the same file, "Approved AI servers", lists servers other than your own machine that may receive data (a model on your university's cluster, for example). The agent checks the column before opening a data file, and asks you if it does not know where its model runs. `code/tools/llm_call.py` checks it before sending anything and refuses a server that is not allowed. The data-management skill covers everything else (other tools, platforms, uploads). If the column is empty for a dataset, the agent asks you to fill it in (design-review question B1), and nothing from that dataset is sent anywhere until you have.

**Keep private data outside the folder** if you can. If it must be inside, put it in data/private/. Git ignores it, and the project settings tell the agents not to open it:

- Claude Code: `.claude/settings.json` denies reading data/private/ and .env, editing data/raw/, and `git push`. These deny rules stop Claude Code's own file tools and the shell commands it recognises (cat, head, tail and the like), but not every command. Claude Code's sandbox is stronger, because it also blocks other shell commands, but it has not been tested with this template. It runs on macOS, Linux and WSL2, not on native Windows. To use it, add these lines to `.claude/settings.json`, inside the outer braces, after the `"permissions"` block and a comma:

  ```json
  "sandbox": {
    "enabled": true,
    "allowUnsandboxedCommands": false,
    "filesystem": { "denyRead": ["./data/private", "./.env"] }
  }
  ```

  The sandbox covers shell commands only; the deny rules above still cover the file tools. Documentation: https://code.claude.com/docs/en/sandboxing
- OpenCode: `opencode.json` has policies that block reading data/private/ and .env, editing data/raw/, and `git push`, even if you have answered "allow always" when OpenCode asked about a similar action. Searching file contents (grep) cannot be limited by folder, so a search could still show a line from data/private/.
- Codex: `.codex/config.toml` lets commands write inside the folder only, without network access, and asks before anything else. It does not stop Codex from reading data/private/, so with Codex keep private data outside the folder. The file also contains, switched off, a newer kind of setting (a permission profile, in beta, untested) that would block reading data/private/ and .env; the comments in the file say how to switch it on.

These settings lower the risk, but none of them is complete. Private data are safest in a place that the agent cannot reach.

## 6. Questions about method (design-review)

In task T2, the agent asks about the conceptual steps, C1 to C6 (claim or hypothesis, question, concepts, indicators, data and comparison, expected results). Then, at the first task of each stage of TASKS.md, it asks about the choices of that stage: data and sampling (the questions whose ID starts with D), measurement and annotation (M), the analysis plan (P), the analysis (A), reporting and release (R). With each question you see an explanation of its terms, what goes wrong if it stays open, and its source. Many explanations use the same invented project as an example, about where scenes are set in novels about Amsterdam. The agent asks at most three questions at a time. If a question depends on another one, the agent asks it only after you have answered the other.

You can reply in four ways:

- **answer**, in your own words;
- **not applicable**, with a reason;
- **skip for now, ask me later**: the question comes back at the next task that depends on it, at most once per stage. If a task needs the choice before you have answered, the agent asks you for a provisional one. Without it, that step waits: the agent does not choose for you;
- **don't ask me again**: the question does not come back. release-check lists it once, as a point that a reviewer might raise.

Two questions are blocking and have no "don't ask me again". B1 asks whether the data may go to an AI service. B2 asks which data you keep apart, unseen, for the final evaluation, so that you do not adjust your choices to them. If you skip one of these, the step that needs the answer waits.

The state is kept in notes/design-review.md and the answers in notes/decisions.md, so the agent does not ask everything again when you change tool or model. If you change a definition in AGENTS.md, the questions that depend on it are marked "to revisit".

### Working without the questions

"Questions about method", in the Project choices table of AGENTS.md, has three settings:

- **at each stage**: the agent asks as described above;
- **only when I ask**: the agent asks these questions only when you ask for a review of the design;
- **off**: the agent does not ask them. If you ask for a review of the design, it tells you that the setting is off and asks whether to change it.

The setup chooses "at each stage" or "off". To use "only when I ask", write it in the table yourself. With "only when I ask" and "off", the other skills (annotation, analysis plan, data management and so on) also leave the questions out. The agent still asks for what it cannot work without:

- which AI services may receive a dataset (B1), because that is about privacy, and which data you keep apart before a model is evaluated (B2);
- a definition, a label or a word list that a task needs and you have not given. It asks in one sentence and does not write it for you.

For a technical choice that you have not made, such as the number of runs or the measure of how far annotators agree, the agent uses a common default. It tells you which one and writes it in notes/decisions.md, marked "[agent's default]", so that you can check it. All other rules in AGENTS.md stay the same. For example, the agent does not interpret results or write conclusions, whatever the setting.

To turn the questions on later, for example before you write an analysis plan:

1. change the setting to "at each stage" in AGENTS.md;
2. fill in the rest of the research design there, as far as you can;
3. add a task to TASKS.md, for example "T6 [design] [agent] Review the research design with design-review, conceptual steps C1 to C6", and ask the agent to start it. After that review, the agent asks its questions at the first task of each stage. For a stage that has already begun, ask for a review of that stage.

To turn them off in a project that is already set up, change the setting to "off" and delete any design-review task from TASKS.md.

## 7. Local models

**As an instrument** (annotation, classification, generation by the project's code): set `LLM_BASE_URL` and `LLM_MODEL` in `.env`. Any OpenAI-compatible server works: Ollama (`http://localhost:11434/v1`), LM Studio, vLLM, llama.cpp's server, or a model served on a cluster and reached through an SSH tunnel (hpc-job skill). To move from a cloud model to a local one, you change `.env`; the code stays the same.

**As the agent**: OpenCode can use local models (https://opencode.ai/docs/providers). Codex runs with a local model with `codex --oss`, using `oss_provider` (`ollama` or `lmstudio`) in `~/.codex/config.toml`; Codex ignores model provider settings in the project's own config file. Small local models follow long instructions less reliably: check that the agent's first answer mentions your research question. Neither route has been tested with this template yet.

## 8. Every session

1. One task from TASKS.md per session; start a new session for the next task, with the opening message given in section 4.
2. Read what the agent wants to do before you allow it.
3. At the end, say "end session". The agent follows the end-session skill: it lists the choices it made and the text it drafted, so that you can check them, updates TASKS.md, notes/ai-log.md and notes/handoff.md, shows what changed and, depending on Commits in Project choices, proposes a commit message or commits on a work branch. It never pushes: to send the commits to GitHub, run `git push` yourself.
4. Check the work as the task's "Accept:" line in TASKS.md says, and write what you checked in the last column of notes/ai-log.md.

### If you ask for something that a rule excludes

The agent tells you which rule it is and what it can do within it, and waits. Suppose you ask for a pilot text with a discussion of the results: it can describe what was done, but the interpretation is yours to write. If you want the agent to do it all the same, change the rule in AGENTS.md yourself, in this case under "Text and interpretation". The agent records the change in notes/decisions.md, so that you can account for it in the AI-use statement (section 11). Some rules cannot be lifted by asking: those on data and AI services, and the one on held-out data.

### If the agent broke a rule

Agents do not always follow their instructions, so this can happen in any project. The same steps help if work started before the research design was ready. Do not delete anything: the record of what happened is what you need later.

1. **Set the text aside.** Move what the agent wrote to a file of its own, for example notes/set-aside/pilot-text.md, with a first line that says who wrote it, when and why you are not using it. Write your own version without it.
2. **List the choices.** Ask the agent: "List every choice you made in this work that I did not make, with the file and line. Do not defend them." Compare the list with notes/decisions.md and with the changes in git, because the agent may forget some.
3. **Write the research design** in AGENTS.md (T1), before you look at the results again. If you work with the questions about method, do the review too (T2).
4. **Go through the list.** For each choice, decide whether to keep it or change it, and write your reason in notes/decisions.md. "The agent had already done it" is not a reason.
5. **Run the analysis again** with your choices, in a new run folder. Label the earlier results exploratory. You have seen them, so say so in the analysis plan, under "Data already collected or seen".
6. **Complete the log.** Check that the row in notes/ai-log.md says what the agent wrote and chose.

Whether this is a problem for your institution, funder or journal depends on their policies. The agent cannot judge that, so if you are in doubt, ask your supervisor or the person responsible for research integrity.

## 9. Keeping the project reproducible

The rules are in AGENTS.md under "Reproducibility rules", so agents follow them too. In short:

- the scripts are numbered and listed in code/run_all.py, use relative paths, set a seed for every random step and check for impossible values;
- package versions are recorded;
- outputs are saved by the code, and the Results map in README.md says which script makes each table and figure;
- every variable has an entry in the codebook.

Some practical points:

- `python code/run_all.py --quick` runs every step on a subset. It sets the environment variable RUN_QUICK to 1, and a slow script reads that variable to know that it should use less data.
- Model runs that call a remote or paid service, or train on a cluster, are not steps of run_all: each has its own folder in results/runs/ (experiment-run skill), listed under "Runs" in README.md, and the analysis reads from it.
- Before a submission: rerun-check (two clean reruns, outputs compared), then release-check (secrets and private data in git, licence, CITATION.cff, environment, paths, data availability). reproai (https://github.com/reproai/reproai) checks replication packages against journal rules, if you want a stricter check.

## 10. Changing a rule or adding a skill

Rules are in AGENTS.md; edit them there. Skills live in .agents/skills/: one folder per skill with a SKILL.md (a `name` the same as the folder, a `description` that says when to use it, and the steps). After adding or changing a skill, run `python3 setup_project.py --skills-only` to refresh the copy for Claude Code, and add a row to the Skills table in AGENTS.md, so that agents which do not load skills by themselves can find it. To add a question to the bank, copy the form of an existing entry in `questions.md` (ID, tags, "Depends on", "Ask", "Explain", "Enough when", "If left open", source) and add the source to `sources.md`. Write "Ask" and "Explain" for somebody who does not know the theory behind the question.

After changing design-review, its question bank or the rules in AGENTS.md, check the agent's behaviour with the test scenarios in `.agents/skills/design-review/evals/`; their README says how to run them. They are not copied to .claude/skills/, and a project that does not change the skill can delete them.

## 11. The AI-use statement

notes/ai-log.md records every session: tool and version, model, task, what the AI did, the commit, and what you checked. Venues and funders ask for different statements (the Association for Computational Linguistics, journals and funders each have their own policy). Check the policy that applies to you, and write the statement from the log.

## Sources and licence

The methodological sources are listed, with the dates they were checked, in `.agents/skills/design-review/sources.md`. The questions are paraphrased, not copied. The sampling in `code/tools/agreement.py` follows the method of the ellf templates, Explosion's annotation workflows (MIT licence). The template's code is under the MIT licence (LICENSE) and its text under CC BY 4.0 (LICENSE-text.md). A project made from the template keeps both notices for the parts that come from it, and names the licences of its own code, text and data in the Licence section of its README.md; release-check reminds you.
