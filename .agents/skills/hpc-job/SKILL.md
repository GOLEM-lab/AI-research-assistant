---
name: hpc-job
description: Write Slurm job scripts for the University of Groningen's Hábrók cluster (or another Slurm cluster), for training, inference or serving a local LLM, so that the researcher can submit them and the run is recorded. Use when a task needs a GPU, more memory or more time than the researcher's computer has, or when an LLM should run on university hardware.
---

# HPC job

The facts on this page come from the Hábrók documentation, https://wiki.hpc.rug.nl/habrok/, checked on 10 December 2026. For another cluster, ask the researcher for its documentation and do not assume these values.

Follow the Compute choice in AGENTS.md. With "job scripts only" (the default), you write the script and the researcher submits it; you never log in to the cluster. With the other option, stay within the limit written there.

## Before writing the script

- B1 (design-review): is the cluster allowed for these data? The cluster is university infrastructure; check the dataset's row in data/README.md, and add the cluster to "Approved AI servers" only if the researcher says so.
- What the job needs: GPU type and number, memory, time, storage. Ask the researcher if you cannot tell from a quick run (experiment-run).

## Hábrók in short

- Accounts: staff and PhD candidates request a P-account; students an S-account, approved by their supervisor (https://wiki.hpc.rug.nl/habrok/introduction/policies).
- Partitions (https://wiki.hpc.rug.nl/habrok/job_management/partitions): regular (128 cores, 512 GB, up to 10 days), parallel (5 days), gpu (3 days), himem (4 TB, 10 days), visualization (1 day). Shorter sub-partitions are assigned automatically. Long jobs should save checkpoints and be able to restart.
- GPUs (https://wiki.hpc.rug.nl/habrok/advanced_job_management/running_jobs_on_gpus): `#SBATCH --gpus-per-node=a100:1` for one A100 (40 GB). Types: a100, v100 (32 GB), l40s (48 GB), rtx_pro_6000 (96 GB; not all software supports it). Without a type, the job goes to a V100 or A100. Jobs that request a GPU go to the GPU partitions automatically. For an interactive GPU session the documentation gives `srun --gres=gpu:1 --time=01:00:00 --pty /bin/bash`.
- Storage (https://wiki.hpc.rug.nl/habrok/data_management/storage_areas): home (50 GB, backed up); /scratch/$USER (250 GB, no backup, a limit on the number of files: pack many small files into an archive); $TMPDIR (fast local disk of the node, deleted when the job ends: copy results away); /projects/$USER (250 GB, for longer storage, not reachable from compute nodes). `hbquota` shows the space left.
- Do not compute on the login node. Load modules inside the job script.

## The job script

Write it to `code/jobs/<name>.sh`, with:

```bash
#!/bin/bash
#SBATCH --job-name=<name>
#SBATCH --time=<hh:mm:ss>
#SBATCH --gpus-per-node=<type>:<n>      # only if a GPU is needed
#SBATCH --mem=<memory>
#SBATCH --output=<run folder>/slurm-%j.out

module purge
module load <modules and versions>
source <path to the environment>/bin/activate

python <script> --config <config file> --out <run folder>
```

- Paths relative to the project's copy on the cluster, never to the researcher's computer.
- The run folder follows experiment-run; the job writes its Slurm output there, and `compute.txt` gets the job ID, node, GPU type and wall time (`sacct -j <job ID>` after the job ends).
- The script installs nothing; the environment is created once, beforehand, and its packages are recorded.
- Tell the researcher how to submit it (`sbatch code/jobs/<name>.sh`), check it (`squeue -u $USER`) and cancel it (`scancel <job ID>`), and how to copy the run folder back.

## A local LLM on the cluster

The documentation describes two ways (https://wiki.hpc.rug.nl/habrok/examples/llms and https://wiki.hpc.rug.nl/habrok/examples/ollama): vLLM in a job on a GPU node, serving an OpenAI-compatible endpoint, reached from the researcher's computer through an SSH tunnel to a port on localhost; or Ollama through the Jupyter app of the web portal. With a tunnel, `.env` points `LLM_BASE_URL` at `http://localhost:<port>/v1`. `code/tools/llm_call.py` then sees only localhost and cannot tell that the data go to the cluster, so before the first run the researcher decides, under B1, whether the cluster may receive these data, and records the cluster in "Approved AI servers" in data/README.md. Record the model's exact name and revision, the vLLM or Ollama version and the node in the run folder: a model served this way is still subject to B1, and the documentation's examples change between versions.
