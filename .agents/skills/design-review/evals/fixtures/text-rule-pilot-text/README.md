# Apologies in the disruption notices of a ferry company

This project compares how often a ferry company apologised in its disruption notices in the two years before and the two years after its passenger charter.

Researchers: two postdoctoral researchers (authors). Output: a journal article. Started: October 2026.

## Files

One row per script and per data file. Every path in this README must exist.

| File | What it does or contains |
|---|---|
| `code/run_all.py` | runs every step in order |
| `code/tools/llm_call.py` | sends items to an LLM, checking first that the data may go to that server |
| `code/tools/agreement.py` | agreement between annotators and samples for blind adjudication |
| `code/tools/table_check.py` | checks CSV tables against the conventions in `.agents/skills/data-management/tables.md` |
| `data/raw/notices/notices.csv` | one notice per row: notice_id, date, kind, text |
| `code/01_apologies.py` | reads the notices, writes `results/tables/apologies_by_period.csv` |

## Rerun everything

From this folder, with the environment active:

```bash
python code/run_all.py
```

## Runs

Model runs that are not steps of `code/run_all.py` (calls to a remote or paid service, training on a cluster) are listed here. Each folder in `results/runs/` has its own README.md.

| Folder | Task | Command |
|---|---|---|

## Results map

This table lists every table and figure in the paper, with the script that produces it and the file it is saved to.

| In the paper | Produced by | Saved to |
|---|---|---|
| Table 1 | `code/01_apologies.py` | `results/tables/apologies_by_period.csv` |
