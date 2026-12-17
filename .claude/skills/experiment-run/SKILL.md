---
name: experiment-run
description: Run a training, evaluation, inference or LLM-annotation run so that it is recorded and can be repeated - its own folder under results/runs/, the configuration, seeds, code version, environment, compute and every output. Use when a task trains, fine-tunes, evaluates or runs a model, or sends items to an LLM.
---

# Experiment run

The folder of a run is a record of it. Write it once, and never overwrite or regenerate it: if you run something again, that is a new run with a new folder.

## Before the run

1. Say which part of the research design the run serves, and whether it is planned (in notes/analysis-plan.md) or exploratory. If a line that it needs is empty, do not run it: see "The design comes first" in AGENTS.md, also for what a technical trial may do.
2. Check the blocking questions: B1 for every dataset the run sends anywhere; B2 if the run evaluates anything. Never evaluate on held-out data unless the task says so.
3. Check the costs against Project choices: Compute (write a job script for the researcher, or submit within the limit), Paid services (estimate first, `llm_call.py --estimate`), Network (downloads of models or data).
4. Write the configuration to a file and not into the code: model and version (a Hugging Face revision or a commit, not only a name), data files, prompt files, hyperparameters, seeds, number of runs. One configuration file per run.
5. Run a quick version first (a subset, one epoch, `--max-items`) and report its counts and any errors. Then ask before the full run.

## The run folder

`results/runs/<YYYY-MM-DD>_<short-name>/`, created by the run script, which stops if the folder exists. It contains:

- `config.json` (or .yaml): the full configuration, as used;
- `README.md`: what the run is for (task ID), the command that started it, planned or exploratory, start and end time;
- `environment.txt`: Python version and `pip freeze` (or `sessionInfo()` in R), the operating system, the GPU and driver if one was used;
- `git.txt`: the commit (`git rev-parse HEAD`) and whether there were uncommitted changes (`git status --porcelain`); if there were, say so in README.md and in your report;
- the outputs: predictions or labels for every item, with ids, and every raw model response (`code/tools/llm_call.py` writes `responses.jsonl`, `config.json` and `README.md` itself);
- `metrics.json`, if the run computes metrics, with the number of items behind each;
- `compute.txt`: hardware, wall time, and for a cluster the job ID (hpc-job skill); for a paid service, the tokens and the cost.

Large files (checkpoints, model weights) stay outside git: .gitignore excludes `results/runs/*/checkpoints/`. Record where they are kept, with a checksum, in the run's README.md and in data/README.md.

## Seeds and variation

Set every seed in the script: Python, NumPy, the framework (`torch.manual_seed`), the sampler, and the server's seed where it accepts one. Say when results still vary between runs with the same seed (GPU kernels, a remote model that is updated, servers that ignore the seed), and report the variation over repeated runs, not the result of one run. If design-review M10 or P2 is answered, follow it for the number of runs and the configurations to report.

## After the run

- Report counts: items in, items out, errors, items without a label, and anything dropped or truncated, with the reason.
- Add the run to "Runs" in README.md: folder, task ID, command. If a step in code/ reads the run's outputs, give the folder as a path in that script.
- Do not interpret the metrics. Report the numbers; design-check runs before anything is interpreted.

Sources: Experimentology ch. 13, 13.1 and 13.2 (project organisation, versioning, raw data); The Turing Way, reproducible environments (https://book.the-turing-way.org/reproducible-research/renv) and version control (https://book.the-turing-way.org/reproducible-research/vcs). Full references in `.agents/skills/design-review/sources.md`.
