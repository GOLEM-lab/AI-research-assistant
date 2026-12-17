# Object labels in two town museums

This project studies the labels that two town museums wrote for the objects on display.

Researchers: a master's student (author) and a supervisor. Output: a master's thesis. Started: November 2026.

## Files

One row per script and per data file. Every path in this README must exist.

| File | What it does or contains |
|---|---|
| `code/run_all.py` | runs every step in order |
| `code/tools/llm_call.py` | sends items to an LLM, checking first that the data may go to that server |
| `code/tools/agreement.py` | agreement between annotators and samples for blind adjudication |
| `code/tools/table_check.py` | checks CSV tables against the conventions in `.agents/skills/data-management/tables.md` |
| `data/raw/labels/labels.csv` | one label per row: label_id, museum, year_written, object, text |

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
