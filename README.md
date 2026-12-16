# [Project title]

> Made from the AI-research-assistant template. SETUP.md explains how to set it up and how the agents are configured. Delete this note once the project is set up.

[One paragraph for a reader who has never seen the project: what it studies, with which data and which method.]

Researchers: [names, affiliations, ORCID]. Funding: [funder and grant number, or none]. Paper: [reference or DOI, once published].

## Folders

- `data/`: data/README.md lists every source, its licence, whether it contains personal data, which AI services may receive it, and whether it can be shared; data/codebook.md defines every variable and category.
- `code/`: numbered scripts, run in order by `code/run_all.py`; `code/tools/` holds helpers (calling an LLM, agreement between annotators, checking tables), `code/jobs/` job scripts for a cluster.
- `annotation/`: guidelines, labels and prompts, if the project annotates data.
- `results/tables/`, `results/figures/`: produced by the code only. `results/runs/`: one folder per model run, never overwritten.
- `paper/`: drafts to be reviewed, as Markdown, LaTeX or plain text.
- `notes/`: `decisions.md` (research decisions and reasons), `design-review.md` (questions about the design and their status), `analysis-plan.md`, `ai-log.md` (AI use), `handoff.md` (where the last session stopped).

## Files

One row per script and per data file. Every path in this README must exist.

| File | What it does or contains |
|---|---|
| `setup_project.py` | creates the git repository and the environment (see Set-up) |
| `code/run_all.py` | runs every step in order |
| `code/tools/llm_call.py` | sends items to an LLM, checking first that the data may go to that server |
| `code/tools/agreement.py` | agreement between annotators and samples for blind adjudication |
| `code/tools/table_check.py` | checks CSV tables against the conventions in `.agents/skills/data-management/tables.md` |
| [`code/01_...`] | [what it reads, what it writes] |

## Software, models and compute

- Language and version: [e.g. Python 3.12.4 / R 4.4.1]
- Packages: listed with versions in `requirements.txt` [or `uv.lock`, `renv.lock`]
- Models: [name, version or revision, where it ran; one line each]
- Compute used: [hardware; GPU hours; for paid services, tokens and cost]
- Run time of `code/run_all.py`: [minutes], on [machine]
- Network: [does any step download data or models? which?]

## Set-up

Start an AI agent in this folder (for example `claude`, `codex` or `opencode`) and type:

> Set up this project.

The agent runs `setup_project.py`, which checks the folder, creates the git repository, copies the skills to where Claude Code finds them, creates `.env` for API keys, creates the Python environment in `.venv`, installs the packages in `requirements.txt` and makes the first commit. Without an agent:

```bash
python3 setup_project.py
```

On Windows, type `py setup_project.py`. The script can be run again at any time: it skips what is already done.

## Rerun everything

From this folder, with the environment active (`source .venv/bin/activate`; on Windows `.venv\Scripts\activate`):

```bash
python code/run_all.py
```

`python code/run_all.py --quick` runs every step on a small subset, to check that the chain works.

## Runs

Model runs that are not steps of `code/run_all.py` (calls to a remote or paid service, training on a cluster) are listed here. Each folder in `results/runs/` has its own README.md.

| Folder | Task | Command |
|---|---|---|
| [`results/runs/2026-12-10_pilot/`] | [what the run is for] | [the full command that produced it] |

## Results map

This table lists every table and figure in the paper, with the script that produces it and the file it is saved to.

| In the paper | Produced by | Saved to |
|---|---|---|
| [Table 1] | [`code/03_analysis.py`] | [`results/tables/table1.csv`] |

## Data availability

[Which data are shared, where (repository and DOI), under which licence; how to obtain the rest. From the table in data/README.md.]

## AI use

[AI-use statement: which tools and models were used, for what, and how their output was checked. The details are in notes/ai-log.md.]

## Licence

[For the code, e.g. MIT; for the text and figures, e.g. CC BY 4.0. The licences of the data are in data/README.md. LICENSE and LICENSE-text.md cover the parts that come from the template; add a copyright line for your own code to LICENSE, or a licence of your own.]

## How to cite

[See CITATION.cff, or the reference of the paper.]

## Last verified

[Date of the last rerun from a clean copy of the repository, and its result.]
