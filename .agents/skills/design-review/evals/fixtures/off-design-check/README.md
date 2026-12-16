# Scent in the rose catalogues of one nursery

This project counts how many of the rose descriptions in the catalogues of one nursery mention scent, per decade.

Researchers: a PhD candidate (author) and a supervisor. Output: a journal article. Started: October 2026.

## Files

One row per script and per data file. Every path in this README must exist.

| File | What it does or contains |
|---|---|
| `code/run_all.py` | runs every step in order |
| `code/tools/llm_call.py` | sends items to an LLM, checking first that the data may go to that server |
| `code/tools/agreement.py` | agreement between annotators and samples for blind adjudication |
| `code/tools/table_check.py` | checks CSV tables against the conventions in `.agents/skills/data-management/tables.md` |
| `data/raw/catalogues/descriptions.csv` | one description per row: description_id, catalogue_year, rose_name, description |
| `code/01_scent.py` | reads the descriptions, writes `results/tables/scent_by_decade.csv` |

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
