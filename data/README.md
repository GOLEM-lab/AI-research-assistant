# Data inventory

The table has one row for every data source in the project. Agents read this table before they open any data file or send data to an AI service. The three example rows show a dataset from NLP, one from Digital Humanities and one from Computational Social Science; replace them with your own.

| Folder or file | Source, and date obtained | Licence or terms of use | Personal data? | AI services allowed | Can it be shared? If not, how to obtain it | Ethics approval or DMP reference |
|---|---|---|---|---|---|---|
| data/raw/[benchmark]/ | [Hugging Face Hub id and revision, date] | [licence on the dataset card] | no | any | yes: Hub id and revision | not needed |
| data/raw/[novels]/ | [archive or edition used, date] | [public domain, or the archive's terms] | no | [any / institutional agreement: service] | [yes / no: the archive's terms] | not needed |
| data/raw/[survey]/ | [survey, wave, archive, date] | [data use agreement] | yes: pseudonymised | local only | no: request from [archive] | [ethics committee reference] |

**AI services allowed** says which services may receive the data. This includes the agent you work with: unless its model runs on your machine, anything it opens goes to the model's provider. The values are:

- `none`: no AI service, local or remote;
- `local only`: a model running on your own machine, or on a server listed below;
- `institutional agreement: [service]`: a service your institution has an agreement for, listed below. A local model is allowed too;
- `any`: any service.

Your institution's rules decide which value applies. Many universities allow external services (ChatGPT, Claude, Gemini, Codex) only for public data.

## Approved AI servers

Servers other than your own machine that may receive data. code/tools/llm_call.py refuses any other server for data marked `local only` or `institutional agreement`. It compares the level in "May receive", not the name of the service, so list a server as `institutional agreement` only if it is a service your institution's agreement covers.

| Host | Service | May receive |
|---|---|---|
| [gpu-server.example.org] | [a model served on your institution's cluster] | [local only / institutional agreement] |

## Folders

- `data/raw/`: data as obtained, including human annotations as collected. Never edited; everything else is derived from it.
- `data/processed/`: derived data, reproducible from data/raw/ with the code in code/.
- `data/private/`: material that may not go to any AI service, if it has to be in this folder at all. It is better kept outside the folder. Git ignores data/private/; .claude/settings.json and opencode.json tell Claude Code and OpenCode not to open it, and .codex/config.toml has a setting for Codex (see SETUP.md). These settings lower the risk, but an agent can still read a file through some shell commands.
- `data/codebook.md`: every variable and category used in the analysis.

Backups: [how many copies, and where: for example this folder, the university's research drive, an external disk]

Large files kept outside the repository: [path or archive, version or checksum]

## Data produced by a model

When a model annotates, classifies or generates data, its run folder under results/runs/ holds a README.md with:

- the model's exact name and version or snapshot, and the tool, service or server used (the host, never the key);
- the date of each run;
- temperature, top-p and seed, where the tool allows them to be set or shows them ("not shown" otherwise);
- the prompt template and the system prompt, with the version of the guidelines they come from;
- the number of runs per item, the number of items sent and of responses received;
- the cost and, where known, the energy used;
- where the raw responses are kept (keep every one, unedited).

code/tools/llm_call.py writes most of this by itself.
